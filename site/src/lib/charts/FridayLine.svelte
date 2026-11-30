<script>
  // ⑥ Friday is release day: share of tracks released on a Friday, 2005-2021,
  // against the 1-in-7 (14%) you'd expect if release days were random.
  import { scaleLinear, extent, area, line, curveMonotoneX, axisBottom, axisLeft, format } from "d3";
  import { draw } from "svelte/transition";
  import { axis } from "../axis.js";
  import { tooltip } from "../tooltip.svelte.js";
  import { fmtInt, fmtPct0 } from "../format.js";

  let { data } = $props();

  let cw = $state(0);
  let W = $derived(Math.max(340, cw || 960));
  const H = 340, m = { top: 30, right: 30, bottom: 34, left: 50 };
  let w = $derived(W - m.left - m.right);
  const h = H - m.top - m.bottom;
  const y = scaleLinear().domain([0, 0.65]).range([h, 0]);
  let x = $derived(scaleLinear().domain(extent(data, d => d.year)).range([0, w]));

  let areaPath = $derived(area().x(d => x(d.year)).y0(h).y1(d => y(d.share)).curve(curveMonotoneX)(data));
  let linePath = $derived(line().x(d => x(d.year)).y(d => y(d.share)).curve(curveMonotoneX)(data));
  let last = $derived(data[data.length - 1]);
</script>

<div bind:clientWidth={cw}>
<svg viewBox="0 0 {W} {H}" role="img" aria-label="Share of tracks released on a Friday, 2005 to 2021: about one in five before 2015, about half since 2016">
  <g transform="translate({m.left},{m.top})">
    <g class="grid" use:axis={{ axis: axisLeft(y).ticks(6).tickSize(-w).tickFormat(() => "") }} />
    <g class="axis" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(9).tickFormat(format("d")) }} />
    <g class="axis" use:axis={{ axis: axisLeft(y).ticks(6).tickFormat(format(".0%")) }} />

    <text class="axis-title" x={-40} y={-14}>share of tracks released on a Friday</text>
    <!-- chance line -->
    <line class="annot-line" x1={0} x2={w} y1={y(1 / 7)} y2={y(1 / 7)} />
    <text class="annot" x={w} y={y(1 / 7) - 6} text-anchor="end">{W < 600 ? "14% = chance" : "14%: what you'd expect if every day were equal"}</text>

    <!-- July 2015: the music industry moved to a global Friday release day -->
    <line x1={x(2015)} x2={x(2015)} y1={0} y2={h} stroke="#5b616e" stroke-dasharray="2 4" />
    <text class="annot" x={x(2015) + 6} y={12}>2015: global "New Music Friday"</text>

    <path d={areaPath} fill="var(--accent)" opacity="0.08" />
    <path d={linePath} fill="none" stroke="var(--accent)" stroke-width="2.5" in:draw|global={{ duration: 1400 }} />

    {#each data as d (d.year)}
      <circle
        cx={x(d.year)} cy={y(d.share)} r="4"
        fill="var(--bg)" stroke="var(--accent)" stroke-width="2"
        use:tooltip={{ title: `${d.year}`, lines: [`${fmtPct0(d.share)} released on a Friday`, `${fmtInt(d.n)} dated tracks`] }}
      />
    {/each}

    <text class="value-label" x={x(last.year)} y={y(last.share) - 12}>{fmtPct0(last.share)}</text>
  </g>
</svg>
</div>
