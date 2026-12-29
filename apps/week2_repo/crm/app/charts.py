"""Charts drawn as SVG on the server. Each one comes with the same numbers as a table."""
from datetime import date
from math import ceil, log10

from markupsafe import Markup, escape

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
W, H, LEFT, BASE = 540, 230, 50, 206


def dollars(cents):
    return f"${cents / 100:,.0f}"


def short_dollars(cents):
    return f"${cents / 100_000:,.0f}k" if cents else "$0"


def step(top, lines=4):
    """A round gap between grid lines: 1, 2, 2.5 or 5 times a power of ten."""
    raw = max(top, 1) / lines
    power = 10 ** int(log10(raw)) if raw >= 1 else 1
    return next(m * power for m in (1, 2, 2.5, 5, 10) if m * power >= raw)


def _mark(text):
    text = escape(text)
    return f'class="mk" tabindex="0" role="img" aria-label="{text}" data-tip="{text}"'


def _axis(top, gap, fmt):
    out = []
    for i in range(round(top / gap) + 1):
        y = BASE - i * gap / top * (BASE - 16)
        out.append(f'<line class="gl" x1="{LEFT}" x2="{W}" y1="{y:.1f}" y2="{y:.1f}"/>'
                   f'<text x="{LEFT - 8}" y="{y + 4:.1f}" text-anchor="end">{fmt(i * gap)}</text>')
    return "".join(out)


def _table(heads, rows):
    head = "".join(f"<th{' class=n' if i else ''}>{escape(h)}</th>" for i, h in enumerate(heads))
    body = "".join("<tr>" + "".join(f"<td{' class=n' if i else ''}>{escape(v)}</td>" for i, v in enumerate(r)) + "</tr>"
                   for r in rows)
    return f'<details><summary>Show as a table</summary><div class="scroll"><table><tr>{head}</tr>{body}</table></div></details>'


def _legend(series):
    if len(series) < 2:
        return ""
    return '<div class="legend">' + "".join(f'<span><i class="key s{i}"></i>{escape(n)}</span>'
                                            for i, (n, _) in enumerate(series)) + "</div>"


def _svg(body, label, width=W, height=H):
    return f'<svg viewBox="0 0 {width} {height}" role="group" aria-label="{escape(label)}">{body}</svg>'


def _monthly(series, label, fmt, axis_fmt, draw):
    """series: [(name, values from January)]. None means there is no figure for that month."""
    biggest = max(v or 0 for _, values in series for v in values)
    gap = step(biggest)
    top = max(ceil(biggest / gap), 1) * gap
    slot = (W - LEFT) / 12
    x = lambda m: LEFT + slot * (m + .5)
    y = lambda v: BASE - v / top * (BASE - 16)
    names = "".join(f'<text x="{x(m):.1f}" y="{H - 6}" text-anchor="middle">{MONTHS[m]}</text>' for m in range(12))
    rows = [[MONTHS[m], *("–" if v[m] is None else fmt(v[m]) for _, v in series)] for m in range(12)
            if any(v[m] is not None for _, v in series)]
    return Markup(_legend(series) + _svg(_axis(top, gap, axis_fmt) + draw(x, y) + names, label)
                  + _table(["Month", *(n for n, _ in series)], rows))


def columns(series, label, fmt=dollars, axis_fmt=short_dollars):
    def draw(x, y):
        out, wide = [], 14 if len(series) > 1 else 22
        for i, (name, values) in enumerate(series):
            for m, v in enumerate(values):
                if not v:
                    continue
                h = BASE - y(v)
                r = min(4, h)
                left = x(m) - (wide * len(series) + 2 * (len(series) - 1)) / 2 + i * (wide + 2)
                out.append(f'<path {_mark(f"{MONTHS[m]} {name}: {fmt(v)}")} data-s="{i if len(series) > 1 else 1}" d="M{left:.1f} {BASE}v{r - h:.1f}'
                           f'q0 {-r} {r} {-r}h{wide - 2 * r}q{r} 0 {r} {r}V{BASE}z"/>')
        return "".join(out)
    return _monthly(series, label, fmt, axis_fmt, draw)


def lines(series, label, unit):
    def draw(x, y):
        out = []
        for i, (name, values) in enumerate(series):
            points = [(m, v) for m, v in enumerate(values) if v is not None]
            out.append(f'<polyline data-s="{i}" points="{" ".join(f"{x(m):.1f},{y(v):.1f}" for m, v in points)}"/>')
            out += [f'<circle {_mark(f"{MONTHS[m]} {name}: {v} {unit}")} data-s="{i}" cx="{x(m):.1f}" cy="{y(v):.1f}" r="4.5"/>'
                    for m, v in points]
        return "".join(out)
    return _monthly(series, label, str, lambda v: f"{v:g}", draw)


def bars(rows, label, fmt=str):
    """rows: [(name, value)], drawn across the page with the value beside each bar."""
    top = max((v for _, v in rows), default=0) or 1
    out = []
    for i, (name, v) in enumerate(rows):
        w, y = v / top * 200, i * 32
        out.append(f'<text class="name" x="0" y="{y + 20}">{escape(name)}</text><text x="{138 + w:.1f}" y="{y + 20}">{fmt(v)}</text>')
        if v:
            r = min(4, w)
            out.append(f'<path {_mark(f"{name}: {fmt(v)}")} data-s="1" d="M130 {y + 7}h{w - r:.1f}q{r} 0 {r} {r}v{18 - 2 * r}'
                       f'q0 {r} {-r} {r}h{r - w:.1f}z"/>')
    return Markup(_svg("".join(out), label, 420, len(rows) * 32))


def timeline(gifts, contacts, start=date(2024, 12, 1), end=date(2026, 12, 1)):
    """gifts and contacts: [(iso date, description)]."""
    wide, left = 900, 104
    x = lambda d: left + (d - start).days / (end - start).days * (wide - left - 14)
    out = [f'<text x="0" y="42">Gifts received</text><text x="0" y="90">Contacts</text>']
    for i in range(0, 25, 3):
        d = date(start.year + (start.month - 1 + i) // 12, (start.month - 1 + i) % 12 + 1, 1)
        out.append(f'<line class="gl" x1="{x(d):.1f}" x2="{x(d):.1f}" y1="8" y2="112"/><text x="{x(d):.1f}" y="134" '
                   f'text-anchor="{"end" if i == 24 else "middle"}">{d:%b %y}</text>')
    for rows, y, s in ((gifts, 38, 1), (contacts, 86, 2)):
        out += [f'<circle {_mark(text)} data-s="{s}" cx="{x(date.fromisoformat(d)):.1f}" cy="{y}" r="6"/>'
                for d, text in reversed(rows) if start.isoformat() <= d < end.isoformat()]
    return Markup('<div class="scroll wide">' + _svg("".join(out), "Gifts received and contacts, last two years", wide, 142) + "</div>")
