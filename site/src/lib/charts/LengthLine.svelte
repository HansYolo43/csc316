<script>
  // ④a Songs are shrinking: median song length by release year.
  import { scaleLinear, extent, line, curveMonotoneX, axisBottom, axisLeft, format, bisector, pointer } from "d3";
  import { draw } from "svelte/transition";
  import { axis } from "../axis.js";
  import { showTip, hideTip } from "../tooltip.svelte.js";
  import { fmtMinSec, fmtInt } from "../format.js";

  let { data } = $props();

  let cw = $state(0);
  let W = $derived(Math.max(340, cw || 480));
  const H = 320, m = { top: 24, right: 18, bottom: 30, left: 46 };
  let w = $derived(W - m.left - m.right);
  const h = H - m.top - m.bottom;
  const y = scaleLinear().domain([2.5, 4.25]).range([h, 0]);
  let x = $derived(scaleLinear().domain(extent(data, d => d.year)).range([0, w]));
  let path = $derived(line().x(d => x(d.year)).y(d => y(d.median)).curve(curveMonotoneX)(data));

  // annotate peak and latest year
  let marks = $derived.by(() => {
    const peak = data.reduce((a, b) => (b.median > a.median ? b : a));
    const last = data[data.length - 1];
    return [
      { d: peak, text: `peak ${peak.year}: ${fmtMinSec(peak.median)}`, dy: -10, anchor: "middle" },
      { d: last, text: `${last.year}: ${fmtMinSec(last.median)}`, dy: 18, anchor: "end" }
    ];
  });

  // hover: vertical rule + dot + tooltip on the nearest year
  const bisect = bisector(d => d.year).center;
  let hover = $state(null);
  function onmove(e) {
    hover = data[bisect(data, x.invert(pointer(e)[0]))];
    showTip(e, { title: `${hover.year}`, lines: [`Median length ${fmtMinSec(hover.median)}`, `${fmtInt(hover.n)} tracks`] });
  }
  function onleave() { hover = null; hideTip(); }
</script>

<div bind:clientWidth={cw}>
<svg viewBox="0 0 {W} {H}" role="img" aria-label="Median song length by year: peaked around 2000, falling since">
  <g transform="translate({m.left},{m.top})">
    <g class="grid" use:axis={{ axis: axisLeft(y).ticks(5).tickSize(-w).tickFormat(() => "") }} />
    <g class="axis" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(6).tickFormat(format("d")) }} />
    <g class="axis" use:axis={{ axis: axisLeft(y).ticks(5).tickFormat(fmtMinSec) }} />

    <path d={path} fill="none" stroke="var(--ink)" stroke-width="2" in:draw|global={{ duration: 1400 }} />

    {#each marks as { d, text, dy, anchor } (text)}
      <circle cx={x(d.year)} cy={y(d.median)} r="4" fill="var(--accent-2)" />
      <text class="annot" x={x(d.year)} y={y(d.median) + dy} text-anchor={anchor}>{text}</text>
    {/each}

    {#if hover}
      <line x1={x(hover.year)} x2={x(hover.year)} y1={0} y2={h} stroke="#5b616e" />
      <circle cx={x(hover.year)} cy={y(hover.median)} r="4" fill="var(--accent)" />
    {/if}
    <!-- svelte-ignore a11y_no_static_element_interactions -->
    <rect width={w} height={h} fill="transparent" onmousemove={onmove} onmouseleave={onleave} />
  </g>
</svg>
</div>
