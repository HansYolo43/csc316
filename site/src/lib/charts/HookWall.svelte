<script>
  // Hook: "wall of dots" - each dot is a real track, hits light up.
  // Reconfigure interaction: the same 1,500 dots regroup by popularity, length, vocals or release
  // day. Within a group, hits come first, so the size of the green block is that group's hit share.
  // This previews the story's traits before the reader meets them one by one.
  // Object constancy: every dot slides from its old slot to its new one.
  import { shuffle, groups as d3groups } from "d3";
  import { fade } from "svelte/transition";
  import Toggle from "../Toggle.svelte";
  import Legend from "../Legend.svelte";
  import { tooltip } from "../tooltip.svelte.js";
  import { fmtMinSec, fmtPct0 } from "../format.js";

  let { sample } = $props();

  const DAY = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  // group definitions: [label, test] in display order (same cutoffs as the hit profile)
  const GROUPINGS = {
    length: [["under 2:30", d => d.duration_min < 2.5], ["2:30–3:29", d => d.duration_min < 3.5], ["3:30 or longer", () => true]],
    vocals: [["vocal-led", d => d.instr < 0.1], ["more instrumental", () => true]],
    day: [["Friday", d => d.weekday === 4], ["another day", d => d.weekday !== null], ["no exact date", () => true]]
  };

  let order = $state("shuffled");
  let cw = $state(0);

  const labelH = 50, groupGap = 2; // groupGap in columns
  // phones: smaller dots so the wall fits about one screen (think-aloud: 2.5 screens of dots)
  let gap = $derived(cw && cw < 600 ? 10 : 15);
  let r = $derived(gap * 0.28);
  let shuffled = $derived(shuffle(sample.slice()));
  let cols = $derived(Math.max(20, Math.min(60, Math.floor((cw || 900) / gap))));
  let W = $derived(cols * gap);

  // layout: dot -> {x, y}, plus group labels; recomputed when the arrangement or width changes
  let layout = $derived.by(() => {
    const pos = new Map();
    if (order === "shuffled" || order === "sorted") {
      const list = order === "sorted" ? shuffled.slice().sort((a, b) => b.popularity - a.popularity) : shuffled;
      list.forEach((d, i) => pos.set(d, { x: (i % cols) * gap + gap / 2, y: Math.floor(i / cols) * gap + gap / 2 }));
      return { pos, labels: [], H: Math.ceil(list.length / cols) * gap };
    }
    const defs = GROUPINGS[order];
    const groups = defs.map(([label]) => ({ label, items: [] }));
    for (const d of shuffled) groups[defs.findIndex(([, test]) => test(d))].items.push(d);
    const shown = groups.filter(g => g.items.length);
    // columns proportional to group size, so groups come out about the same height
    const avail = cols - groupGap * (shown.length - 1);
    const N = shuffled.length;
    // every group gets at least 4 columns; the rest is shared in proportion to size (so the total always fits)
    const minC = 4, spare = avail - minC * shown.length;
    const widths = shown.map(g => minC + Math.floor((spare * g.items.length) / N));
    let x0 = 0, maxRows = 0;
    const labels = shown.map((g, gi) => {
      const c = widths[gi];
      g.items.sort((a, b) => b.hit - a.hit || b.popularity - a.popularity); // hits first
      g.items.forEach((d, i) => pos.set(d, { x: (x0 + (i % c)) * gap + gap / 2, y: labelH + Math.floor(i / c) * gap + gap / 2 }));
      maxRows = Math.max(maxRows, Math.ceil(g.items.length / c));
      const hits = g.items.filter(d => d.hit).length;
      // the last group's label is right-aligned so a narrow group's label can't run off the edge
      const last = gi === shown.length - 1 && shown.length > 1;
      const lab = { x: last ? (x0 + c) * gap : x0 * gap, anchor: last ? "end" : "start", label: g.label, n: g.items.length, share: hits / g.items.length };
      x0 += c + groupGap;
      return lab;
    });
    return { pos, labels, H: labelH + maxRows * gap };
  });
</script>

<div class="controls">
  <span>Arrange the same 1,500 tracks:</span>
  <Toggle bind:value={order} options={[
    { value: "shuffled", label: "Mixed" }, { value: "sorted", label: "By popularity" },
    { value: "length", label: "By length" }, { value: "vocals", label: "By vocals" }, { value: "day", label: "By release day" }
  ]} />
</div>
<Legend items={[{ kind: "dot", color: "var(--accent)", label: "hit (popularity ≥ 70)" }, { kind: "dot", color: "#5b616e", label: "every other track" }]} />

<div bind:clientWidth={cw}>
  <svg viewBox="0 0 {W} {layout.H}" role="img" aria-label="Wall of 1,500 recent tracks; only a small share are hits">
    {#each layout.labels as l (l.label)}
      <g class="glabel" transform="translate({l.x},0)" in:fade={{ duration: 400, delay: 300 }}>
        <text y="13" class="gname" text-anchor={l.anchor}>{l.label}</text>
        <text y="28" class="pct" text-anchor={l.anchor}>{fmtPct0(l.share)} hits</text>
        <text y="42" class="gshare" text-anchor={l.anchor}>{l.n} tracks</text>
      </g>
    {/each}
    {#each shuffled as d, i (d)}
      {@const p = layout.pos.get(d)}
      <circle
        class="dot"
        {r}
        style:transform="translate({p.x}px, {p.y}px)"
        fill={d.hit ? "var(--accent)" : "#5b616e"}
        in:fade|global={{ delay: i * 0.8, duration: 300 }}
        use:tooltip={{ title: d.name, lines: [
          `${d.year} · ${fmtMinSec(d.duration_min)} · popularity ${d.popularity}`,
          `${d.instr < 0.1 ? "vocal-led" : "more instrumental"} · ${d.weekday === null ? "no exact release date" : `released on a ${DAY[d.weekday]}`}`
        ] }}
      />
    {/each}
  </svg>
</div>

<style>
  .dot { transition: transform 1.1s cubic-bezier(0.65, 0, 0.35, 1); }
  .gname { fill: var(--ink); font-size: 12px; font-weight: 600; }
  .gshare { fill: var(--muted); font-size: 11px; }
  .pct { fill: var(--accent); font-size: 12px; font-weight: 700; }
</style>
