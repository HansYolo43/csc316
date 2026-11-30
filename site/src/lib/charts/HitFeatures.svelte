<script>
  // ② What hits sound like: diverging bars of (hit mean - low mean) per audio feature.
  // A toggle switches between the raw difference and the genre-adjusted difference, so the
  // reader watches most gaps shrink once genre is taken into account (object constancy:
  // the same bars resize in place).
  import { scaleLinear, scaleBand, axisBottom, axisLeft, format } from "d3";
  import { untrack } from "svelte";
  import { Tween } from "svelte/motion";
  import { cubicInOut } from "svelte/easing";
  import Toggle from "../Toggle.svelte";
  import Legend from "../Legend.svelte";
  import HowToRead from "../HowToRead.svelte";
  import { axis } from "../axis.js";
  import { tooltip } from "../tooltip.svelte.js";
  import { fmtSigned3, fmtInt } from "../format.js";

  let { data: raw } = $props();

  let data = $derived(raw.features.slice().sort((a, b) => a.raw - b.raw));
  let mode = $state("raw");

  let cw = $state(0);
  let W = $derived(Math.max(360, cw || 960));
  const H = 340;
  let m = $derived({ top: 26, right: W < 600 ? 44 : 60, bottom: 40, left: W < 600 ? 104 : 130 });
  let w = $derived(W - m.left - m.right);
  let h = $derived(H - m.top - m.bottom);
  let x = $derived(scaleLinear().domain([-0.24, 0.1]).range([0, w]));
  let y = $derived(scaleBand().domain(data.map(d => d.feature)).range([0, h]).padding(0.3));

  // one tweened number per feature: bars and their labels animate together (starts at 0 on load)
  const vals = new Tween(untrack(() => raw.features.map(() => 0)), { duration: 700, easing: cubicInOut });
  $effect(() => { vals.target = data.map(d => d[mode]); });
</script>

<div class="controls">
  <span>Compare:</span>
  <Toggle bind:value={mode} options={[{ value: "raw", label: "All hits vs all low-popularity tracks" }, { value: "adjusted", label: "Within the same genre" }]} />
</div>
<Legend items={[{ kind: "bar", color: "var(--accent)", label: "higher in hits" }, { kind: "bar", color: "var(--neg)", label: "lower in hits" }]} />

<div bind:clientWidth={cw}>
  <svg viewBox="0 0 {W} {H}" role="img" aria-label="Difference in audio features between hits and low-popularity tracks">
    <g transform="translate({m.left},{m.top})">
      <g class="grid" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(6).tickSize(-h).tickFormat(() => "") }} />
      <g class="axis" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(6).tickFormat(format("+.2f")) }} />
      <g class="axis" use:axis={{ axis: axisLeft(y).tickSize(0), domain: false }} />
      <line x1={x(0)} x2={x(0)} y1={0} y2={h} stroke="#9a9ca3" />
      <text class="annot" x={x(0) - 6} y={-10} text-anchor="end">← lower in hits</text>
      <text class="annot" x={x(0) + 6} y={-10}>higher in hits →</text>
      <text class="axis-title" x={w / 2} y={h + 34} text-anchor="middle">{W < 700 ? "hits minus low-popularity tracks (scores 0–1)" : "average score of hits (popularity ≥ 70) minus average of low-popularity tracks (1–29); scores run 0–1"}</text>

      {#each data as d, i (d.feature)}
        {@const v = vals.current[i]}
        <rect
          class="fbar"
          x={x(Math.min(0, v))}
          y={y(d.feature)}
          width={Math.abs(x(v) - x(0))}
          height={y.bandwidth()}
          style:fill={d[mode] >= 0 ? "var(--accent)" : "var(--neg)"}
          use:tooltip={{
            title: d.feature,
            lines: [`Average for hits: ${d.hit_mean.toFixed(2)}`, `Average for low-popularity tracks: ${d.low_mean.toFixed(2)}`,
                    `Difference: ${fmtSigned3(d.raw)}`, `Within the same genre: ${fmtSigned3(d.adjusted)}`]
          }}
        />
        {@const inside = v < 0 && x(v) < 48}
        <!-- no room left of a long negative bar (narrow screens): put the label inside it -->
        <text class="value-label" x={v >= 0 ? x(v) + 22 : inside ? x(v) + 24 : x(v) - 22} y={y(d.feature) + y.bandwidth() / 2 + 4}
              style:fill={inside ? "#0b0d10" : null}>{fmtSigned3(v)}</text>
      {/each}
    </g>
  </svg>
</div>
<p class="hint">Switch the comparison and watch the bars shrink. Hover or tap a bar for the actual averages ({fmtInt(raw.n_hit)} hits, {fmtInt(raw.n_low)} low-popularity tracks).</p>
<HowToRead>
  <ul>
    <li>Spotify scores every track from 0 to 1 on each feature. A bar shows how much higher (bar to the right of zero, green) or lower (to the left, blue) the average hit scores than the average low-popularity track.</li>
    <li><strong>Within the same genre</strong> first subtracts each genre's own average, so a hip-hop hit is only compared with hip-hop. If a bar nearly vanishes, the raw gap was mostly about <em>which genres</em> are popular, not about the songs.</li>
  </ul>
</HowToRead>

<style>
  .fbar { transition: fill 0.7s; }
</style>
