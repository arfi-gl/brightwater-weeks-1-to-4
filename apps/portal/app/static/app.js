// Small helpers for every page, and the zip maker. The zip is made here, in the learner's browser: their files are never sent anywhere.
const $ = (s, from = document) => from.querySelector(s);

document.addEventListener('submit', e => {
  const f = e.target;
  if (f.dataset.confirm && !confirm(f.dataset.confirm)) return e.preventDefault();
  if ('ask' in f.dataset) { const b = $('button', f); b.disabled = true; b.textContent = 'Luke is answering...'; }
});
document.addEventListener('keydown', e => {
  if (e.target.id === 'q' && e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); e.target.form.requestSubmit(); }
});
document.querySelectorAll('[data-words]').forEach(box => {
  const count = () => { const n = (box.value.match(/\S+/g) || []).length; $('[data-count]').textContent = `${n} word${n === 1 ? '' : 's'}. Aim for 100 to ${box.dataset.words}`; };
  box.addEventListener('input', count); count();
});
document.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', async () => {
  const box = document.getElementById(b.dataset.copy); box.select();
  try { await navigator.clipboard.writeText(box.value); b.textContent = 'Copied'; } catch { b.textContent = 'Press Ctrl+C to copy'; }
}));

// ---------- the zip ----------
const TABLE = Uint32Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
const crc32 = bytes => { let c = ~0; for (const b of bytes) c = TABLE[(c ^ b) & 255] ^ (c >>> 8); return ~c >>> 0; };

function zip(files) { // [[path, bytes]], stored without compression
  const parts = [], index = [], now = new Date(); let at = 0;
  const time = now.getHours() << 11 | now.getMinutes() << 5 | now.getSeconds() >> 1, day = now.getFullYear() - 1980 << 9 | now.getMonth() + 1 << 5 | now.getDate();
  const block = fields => { const v = new DataView(new ArrayBuffer(fields.reduce((n, [size]) => n + size, 0))); let p = 0; for (const [size, x] of fields) { size === 2 ? v.setUint16(p, x, true) : v.setUint32(p, x, true); p += size; } return new Uint8Array(v.buffer); };
  for (const [path, bytes] of files) {
    const name = new TextEncoder().encode(path), same = [[2, 20], [2, 0x800], [2, 0], [2, time], [2, day], [4, crc32(bytes)], [4, bytes.length], [4, bytes.length], [2, name.length], [2, 0]];
    const head = block([[4, 0x04034b50], ...same]);
    parts.push(head, name, bytes);
    index.push(block([[4, 0x02014b50], [2, 20], ...same, [2, 0], [2, 0], [2, 0], [4, 0], [4, at]]), name);
    at += head.length + name.length + bytes.length;
  }
  const size = index.reduce((n, p) => n + p.length, 0);
  return new Blob([...parts, ...index, block([[4, 0x06054b50], [2, 0], [2, 0], [2, files.length], [2, files.length], [4, size], [4, at], [2, 0]])], { type: 'application/zip' });
}

const maker = $('#maker'), folder = $('#folder'), make = $('#make');
if (maker && folder) {
  const wanted = JSON.parse(maker.dataset.wanted), week = maker.dataset.week, secret = new RegExp(maker.dataset.secret);
  const SKIP = /(^|\/)(\.git|\.venv|venv|node_modules|__pycache__|\.env[^/]*|[^/]+\.(sqlite[^/]*|db|pyc))(\/|$)/, BIG = 5e6;
  let chosen = {};
  const trouble = text => { $('#trouble').textContent = text; $('#trouble').hidden = !text; };
  const label = f => document.querySelector(`label[for="${f}"]`);

  folder.addEventListener('change', async () => {
    const all = [...folder.files].map(f => [f.webkitRelativePath.replace(/\\/g, '/'), f]);
    const mark = all.map(([p]) => p).filter(p => p.endsWith('checks/check_week01.py')).sort((a, b) => a.length - b.length)[0];
    chosen = {}; make.disabled = true; trouble('');
    if (!mark) return trouble("That doesn't look like the top folder of your repo. Choose the folder that has checks, week01 and vendor_tool inside it.");
    const root = mark.slice(0, -'checks/check_week01.py'.length), problems = [];
    for (const row of document.querySelectorAll('[data-path]')) {
      const path = row.dataset.path, found = [];
      for (const [p, f] of all) {
        if (!p.startsWith(root)) continue;
        const inside = p.slice(root.length);
        if (SKIP.test(inside) || !(path.endsWith('/') ? inside.startsWith(path) : inside === path)) continue;
        if (f.size > BIG) { problems.push(`${inside} is too big to hand in.`); continue; }
        const bytes = new Uint8Array(await f.arrayBuffer());
        if (secret.test(new TextDecoder().decode(bytes))) { problems.push(`There's a key or a database password in ${inside}. Take it out, tell your mentor so it can be replaced, then choose your folder again.`); continue; }
        if (bytes.length) found.push([inside, bytes]);
      }
      if (found.length) chosen[path] = found;
      const tag = $('.tag', row); tag.className = 'tag ' + (found.length ? 'ok' : 'warn'); tag.textContent = found.length ? 'Found' : 'Missing';
    }
    label('folder').textContent = 'Choose again';
    trouble(problems.join(' '));
    make.disabled = problems.length > 0;
    folder.value = '';
  });

  make.addEventListener('click', async () => {
    const r = await fetch(`/hand-in/${week}/pack`);
    if (!r.ok || r.redirected) return trouble("We couldn't make your zip. Reload this page, sign in again if asked, and try once more.");
    const pack = await r.json(), missing = [...pack.missing, ...Object.keys(wanted).filter(p => !chosen[p]).map(p => `${wanted[p]} (${p})`)];
    if (missing.length && !confirm(`Still missing:\n\n${missing.join('\n')}\n\nMake the zip without ${missing.length === 1 ? 'it' : 'them'}?`)) return;
    const files = new Map(Object.values(chosen).flat()), text = t => new TextEncoder().encode(t);
    const list = (title, rows) => rows.length ? `\n## ${title}\n\n${rows.map(x => `- ${x}`).join('\n')}\n` : '';
    const inside = [...Object.keys(pack.files), ...files.keys()];
    const all = [['START_HERE.md', text(pack.start + list("What's inside", inside) + list('Missing', missing))], ...Object.entries(pack.files).map(([n, t]) => [n, text(t)]), ...files];
    const link = Object.assign(document.createElement('a'), { href: URL.createObjectURL(zip(all.map(([n, b]) => [`${pack.name}/${n}`, b]))), download: `${pack.name}.zip` });
    document.body.append(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(link.href), 60000);
    $('#name').textContent = `${pack.name}.zip is in your downloads.`; $('#done').hidden = false;
    fetch(`/hand-in/${week}/made`, { method: 'POST' });
  });
}
