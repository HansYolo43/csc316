// One shared tooltip for every chart (rendered once by Tooltip.svelte).
// Content is structured text rather than an HTML string, so track/genre names can't inject markup.
export const tip = $state({ visible: false, title: "", lines: [], note: "", x: 0, y: 0 });

/** @param {{ title: string, lines?: string[], note?: string }} content */
export function showTip(event, content) {
  tip.title = content.title;
  tip.lines = content.lines ?? [];
  tip.note = content.note ?? "";
  tip.visible = true;
  moveTip(event);
}

export function moveTip(event) {
  tip.x = event.clientX;
  tip.y = event.clientY;
}

export function hideTip() {
  tip.visible = false;
}

/**
 * Action: `<rect use:tooltip={{ title, lines }} />` wires mouseover / mousemove / mouseout.
 * The content object can change between renders (e.g. a chart's mode); the latest one is shown.
 */
export function tooltip(node, content) {
  let current = content;
  const over = e => showTip(e, current);
  node.addEventListener("mouseover", over);
  node.addEventListener("mousemove", moveTip);
  node.addEventListener("mouseout", hideTip);
  return {
    update(next) { current = next; },
    destroy() {
      node.removeEventListener("mouseover", over);
      node.removeEventListener("mousemove", moveTip);
      node.removeEventListener("mouseout", hideTip);
    }
  };
}
