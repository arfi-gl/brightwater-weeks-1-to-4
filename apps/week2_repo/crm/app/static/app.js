// Shows the figure behind a chart mark on hover or keyboard focus.
const tip = document.getElementById("tip");
function show(event) {
  const mark = event.target.closest?.(".mk");
  tip.hidden = !mark;
  if (!mark) return;
  tip.textContent = mark.dataset.tip;
  const box = mark.getBoundingClientRect();
  const left = box.x + box.width / 2 - tip.offsetWidth / 2;
  tip.style.left = Math.max(6, Math.min(innerWidth - tip.offsetWidth - 6, left)) + "px";
  tip.style.top = Math.max(4, box.y - tip.offsetHeight - 6) + "px";
}
if (tip) ["mouseover", "focusin"].forEach((name) => document.addEventListener(name, show));
