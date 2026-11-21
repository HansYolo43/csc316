// Shared helpers
const Tooltip = {
  el: null,
  show(html, event) {
    this.el = this.el || document.getElementById("tooltip");
    this.el.innerHTML = html;
    this.el.style.opacity = 1;
    this.move(event);
  },
  move(event) {
    if (!this.el) return;
    const pad = 14, w = this.el.offsetWidth;
    const x = event.clientX + pad + w > window.innerWidth ? event.clientX - w - pad : event.clientX + pad;
    this.el.style.left = x + "px";
    this.el.style.top = (event.clientY + pad) + "px";
  },
  hide() { if (this.el) this.el.style.opacity = 0; }
};

// 3.2 (minutes) -> "3:12"
function fmtMinSec(min) {
  const s = Math.round(min * 60);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}
