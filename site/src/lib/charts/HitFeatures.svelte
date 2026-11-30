<script>
  // ② What hits sound like: diverging bars of (hit mean - low mean) per audio feature.
  // A toggle switches between the raw difference and the genre-adjusted difference, so the
  // reader watches most gaps shrink once genre is taken into account.
  import { scaleLinear, scaleBand, axisBottom, axisLeft, format } from "d3";
  import { untrack } from "svelte";
  import { Tween } from "svelte/motion";
  import { cubicInOut } from "svelte/easing";
  import Toggle from "../Toggle.svelte";
  import { axis } from "../axis.js";
  import { tooltip } from "../tooltip.svelte.js";
  import { fmtSigned3 } from "../format.js";

  let { data: raw } = $props();

  let data = $derived(raw.slice().sort((a, b) => a.raw - b.raw));
  let mode = $state("raw");

  const W = 960, H = 340, m = { top: 26, right: 60, bottom: 40, left: 130 };
  const w = W - m.left - m.right, h = H - m.top - m.bottom;
  const x = scaleLinear().domain([-0.22, 0.09]).range([0, w]);
  let y = $derived(scaleBand().domain(data.map(d => d.feature)).range([0, h]).padding(0.3));

  // one tweened number per feature: bars and their labels animate together (starts at 0 on load)
  const vals = new Tween(untrack(() => raw.map(() => 0)), { duration: 700, easing: cubicInOut });
  $effect(() => { vals.target = data.map(d => d[mode]); });
</script>

<div class="controls">
  <span>Show:</span>
  <Toggle bind:value={mode} options={[{ value: "raw", label: "Raw difference" }, { value: "adjusted", label: "Genre-adjusted" }]} />
</div>

<svg viewBox="0 0 {W} {H}">
  <g transform="translate({m.left},{m.top})">
    <g class="grid" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(6).tickSize(-h).tickFormat(() => "") }} />
    <g class="axis" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(6).tickFormat(format("+.2f")) }} />
    <g class="axis" use:axis={{ axis: axisLeft(y).tickSize(0), domain: false }} />
    <line x1={x(0)} x2={x(0)} y1={0} y2={h} stroke="#9a9ca3" />
    <text class="annot" x={x(0) - 6} y={-10} text-anchor="end">← lower in hits</text>
    <text class="annot" x={x(0) + 6} y={-10}>higher in hits →</text>
    <text class="axis-title" x={w / 2} y={h + 34} text-anchor="middle">average for hits (popularity ≥ 70) minus average for low-popularity tracks (1–29)</text>

    {#each data as d, i (d.feature)}
      {@const v = vals.current[i]}
      <rect
        class="fbar"
        x={x(Math.min(0, v))}
        y={y(d.feature)}
        width={Math.abs(x(v) - x(0))}
        height={y.bandwidth()}
        style:fill={d[mode] >= 0 ? "var(--accent)" : "#f5b942"}
        use:tooltip={{ title: d.feature, lines: [`Raw difference: ${fmtSigned3(d.raw)}`, `After adjusting for genre: ${fmtSigned3(d.adjusted)}`] }}
      />
      <text class="value-label" x={v >= 0 ? x(v) + 22 : x(v) - 22} y={y(d.feature) + y.bandwidth() / 2 + 4}>{fmtSigned3(v)}</text>
    {/each}
  </g>
</svg>

<style>
  .fbar { transition: fill 0.7s; }
</style>
