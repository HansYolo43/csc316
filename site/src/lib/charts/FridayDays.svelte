<script>
  // ⑥b Median popularity by release weekday, 2016-2021 (Amina A1). Friday is highlighted.
  // `mark` (optional) outlines one day, used by "Check your track".
  import { scaleBand, scaleLinear, axisBottom, axisLeft } from "d3";
  import { axis } from "../axis.js";
  import { growY } from "../transitions.js";
  import { tooltip } from "../tooltip.svelte.js";
  import { fmtInt } from "../format.js";

  let { data } = $props();

  let cw = $state(0);
  let W = $derived(Math.max(300, cw || 440));
  const H = 260, m = { top: 26, right: 8, bottom: 28, left: 34 };
  let w = $derived(W - m.left - m.right);
  const h = H - m.top - m.bottom;
  let x = $derived(scaleBand().domain(data.map(d => d.day)).range([0, w]).padding(0.25));
  const y = scaleLinear().domain([0, 60]).range([h, 0]);
</script>

<div bind:clientWidth={cw}>
  <svg viewBox="0 0 {W} {H}" role="img" aria-label="Median popularity by weekday of release; Friday releases are highest">
    <g transform="translate({m.left},{m.top})">
      <g class="grid" use:axis={{ axis: axisLeft(y).ticks(3).tickSize(-w).tickFormat(() => "") }} />
      <g class="axis" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x) }} />
      <g class="axis" use:axis={{ axis: axisLeft(y).ticks(3) }} />
      <text class="axis-title" x={-26} y={-12}>median popularity</text>
      {#each data as d, i (d.day)}
        <rect x={x(d.day)} width={x.bandwidth()} y={y(d.median)} height={h - y(d.median)}
              fill={d.day === "Fri" ? "var(--accent)" : "var(--context)"}
              in:growY|global={{ delay: i * 60, duration: 700 }}
              use:tooltip={{ title: d.day, lines: [`Median popularity ${d.median}`, `${fmtInt(d.n)} tracks released`] }} />
        <text class="value-label" x={x(d.day) + x.bandwidth() / 2} y={y(d.median) - 5}>{d.median}</text>
      {/each}
    </g>
  </svg>
</div>
