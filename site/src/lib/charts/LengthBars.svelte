<script>
  // ④b Songs are shrinking: median popularity by song length, 2015-2021, with the 2.5-3.5 min sweet spot.
  import { scaleBand, scaleLinear, axisBottom, axisLeft } from "d3";
  import { axis } from "../axis.js";
  import { growY } from "../transitions.js";
  import { tooltip } from "../tooltip.svelte.js";
  import { fmtInt } from "../format.js";
  import Legend from "../Legend.svelte";

  let { data } = $props();

  let cw = $state(0);
  let W = $derived(Math.max(340, cw || 480));
  const H = 320, m = { top: 24, right: 10, bottom: 44, left: 40 };
  let w = $derived(W - m.left - m.right);
  const h = H - m.top - m.bottom;
  const y = scaleLinear().domain([0, 60]).range([h, 0]);
  const sweet = new Set(["2.5–3", "3–3.5"]);
  let x = $derived(scaleBand().domain(data.map(d => d.bin)).range([0, w]).padding(0.22));
  let x0 = $derived(x("2.5–3") - (x.step() * x.paddingInner()) / 2); // left edge of the sweet-spot band
</script>

<Legend items={[{ kind: "bar", color: "var(--accent)", label: "sweet spot, 2.5–3.5 min" }, { kind: "bar", color: "var(--context)", label: "other lengths" }]} />
<div bind:clientWidth={cw}>
<svg viewBox="0 0 {W} {H}" role="img" aria-label="Median popularity by song length; 2.5 to 3.5 minutes is highest">
  <g transform="translate({m.left},{m.top})">
    <g class="grid" use:axis={{ axis: axisLeft(y).ticks(6).tickSize(-w).tickFormat(() => "") }} />
    <g class="axis" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x) }} />
    <text class="axis-title" x={w / 2} y={h + 36} text-anchor="middle">song length (minutes)</text>
    <g class="axis" use:axis={{ axis: axisLeft(y).ticks(6) }} />

    <rect x={x0} y={0} width={x.step() * 2} height={h} fill="var(--accent)" opacity="0.07" />
    <text class="annot" x={x0 + x.step()} y={-8} text-anchor="middle" fill="var(--accent)">sweet spot</text>

    {#each data as d, i (d.bin)}
      <rect
        x={x(d.bin)} width={x.bandwidth()} y={y(d.median)} height={h - y(d.median)}
        fill={sweet.has(d.bin) ? "var(--accent)" : "var(--context)"}
        in:growY|global={{ delay: i * 60, duration: 800 }}
        use:tooltip={{ title: `${d.bin} min`, lines: [`Median popularity ${d.median}`, `${fmtInt(d.n)} tracks`] }}
      />
      <text class="value-label" x={x(d.bin) + x.bandwidth() / 2} y={y(d.median) - 5}>{d.median}</text>
    {/each}
  </g>
</svg>
</div>
