import { cubicInOut } from "svelte/easing";

// Svelte versions of the D3 enter/exit animations. Both scale around the mark's own box
// (transform-box: fill-box), so they work on SVG rects/circles without knowing coordinates.
// cubicInOut matches D3's default transition easing.

/** Bars growing out of their base. `origin`: "bottom" (bar charts) or "center" (waveform). */
export function growY(node, { delay = 0, duration = 800, origin = "bottom" } = {}) {
  node.style.transformBox = "fill-box";
  node.style.transformOrigin = origin === "center" ? "50% 50%" : "50% 100%";
  return { delay, duration, easing: cubicInOut, css: t => `transform: scaleY(${t})` };
}

/** Circles growing from radius 0. */
export function pop(node, { delay = 0, duration = 800 } = {}) {
  node.style.transformBox = "fill-box";
  node.style.transformOrigin = "50% 50%";
  return { delay, duration, easing: cubicInOut, css: t => `transform: scale(${t})` };
}
