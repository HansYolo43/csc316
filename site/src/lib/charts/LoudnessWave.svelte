<script>
  // Novel view: "The Loudness War" as an audio waveform.
  // Each bar is mirrored around a centre line, so louder periods look like a "fatter" signal.
  // Inner bar = median loudness; faint outer envelope = 75th percentile (the loudest quarter of tracks).
  import { scaleLinear, scaleBand, scaleSequential, interpolateRgb, axisLeft, axisBottom, max } from "d3";
  import Toggle from "../Toggle.svelte";
  import { axis } from "../axis.js";
  import { growY } from "../transitions.js";
  import { tooltip } from "../tooltip.svelte.js";
  import { fmtInt } from "../format.js";
  import HowToRead from "../HowToRead.svelte";

  let { data } = $props();
  let mode = $state("decades");

  let cw = $state(0);
  let W = $derived(Math.max(360, cw || 960));
  const H = 380, m = { top: 46, right: 20, bottom: 34, left: 52 };
  let w = $derived(W - m.left - m.right);
  const h = H - m.top - m.bottom;
  const mid = h / 2;

  // dB is a relative scale with no natural zero; -16 dB is used as the "silence" reference
  // so the centre line = -16 dB and the edges = -4 dB (close to 0 dBFS, the digital ceiling).
  const floor = -16, ceil = -4;
  const amp = scaleLinear().domain([floor, ceil]).range([0, h / 2]).clamp(true);
  const color = scaleSequential().domain([-13.5, -6.5]).interpolator(interpolateRgb("#5b616e", "#f5b942")).clamp(true);
  const yTop = scaleLinear().domain([floor, ceil]).range([mid, 0]); // dB axis on the top half

  let isDec = $derived(mode === "decades");
  let rows = $derived(isDec ? data.decades : data.years);
  let key = $derived(isDec ? "decade" : "year");
  let x = $derived(scaleBand().domain(rows.map(d => d[key])).range([0, w]).padding(isDec ? 0.28 : 0.25));
  let xAxis = $derived(axisBottom(x)
    .tickFormat(d => (isDec ? `${d}s` : d))
    .tickValues(isDec ? null : x.domain().filter(yr => yr % 10 === 0)));

  // annotations
  let first = $derived(rows[0]);
  let peak = $derived(max(rows, d => d.median));
  let px = $derived(x(isDec ? 2000 : 2005));
  const label = (d, dec) => (dec ? `${d.decade}s` : `${d.year}`);
</script>

<div class="controls">
  <span>Show:</span>
  <Toggle bind:value={mode} options={[{ value: "decades", label: "Decades" }, { value: "years", label: "Every year" }]} />
</div>

<div class="legend" aria-hidden="true">
  <span>Colour repeats the height:</span>
  <span class="ramp"></span>
  <span>quieter → louder</span>
</div>
<div bind:clientWidth={cw}>
<svg viewBox="0 0 {W} {H}" role="img" aria-label="Median loudness by period drawn as an audio waveform: louder until the 2000s, flat since">
  <g transform="translate({m.left},{m.top})">
    <g class="axis" use:axis={{ axis: axisLeft(yTop).ticks(4).tickFormat(d => `${d} dB`) }} />
    <g class="grid" use:axis={{ axis: axisLeft(yTop).ticks(4).tickSize(-w).tickFormat(() => "") }} />
    <line x1={0} x2={w} y1={mid} y2={mid} stroke="#5b616e" />
    <g class="axis" transform="translate(0,{h})" use:axis={{ axis: xAxis, duration: 600 }} />

    <!-- outer envelope (75th percentile), decades only -->
    {#each isDec ? rows : [] as d (d.decade)}
      <rect
        x={x(d.decade) - x.bandwidth() * 0.12} width={x.bandwidth() * 1.24}
        y={mid - amp(d.q75)} height={2 * amp(d.q75)}
        rx={6} fill="#f5b942" opacity={0.12}
        transition:growY|global={{ origin: "center", duration: 700 }}
      />
    {/each}

    <!-- main waveform bars (median); keyed by mode so switching redraws every bar -->
    {#each rows as d (`${mode}-${d[key]}`)}
      <rect
        x={x(d[key])} width={x.bandwidth()}
        y={mid - amp(d.median)} height={2 * amp(d.median)}
        rx={isDec ? 5 : 1.5} fill={color(d.median)}
        transition:growY|global={{ origin: "center", duration: 700 }}
        use:tooltip={{
          title: label(d, isDec),
          lines: isDec
            ? [`Median loudness: ${d.median.toFixed(1)} dB`, `Loudest quarter: ${d.q75.toFixed(1)} dB or louder`, `${fmtInt(d.n)} tracks`]
            : [`Median loudness: ${d.median.toFixed(1)} dB`]
        }}
      />
    {/each}

    <!-- dB labels (decades only) -->
    {#each isDec ? rows : [] as d (d.decade)}
      <text class="value-label" x={x(d.decade) + x.bandwidth() / 2} y={mid - amp(d.q75) - 7}>{x.bandwidth() > 44 ? `${d.median.toFixed(1)} dB` : d.median.toFixed(1)}</text>
    {/each}

    <!-- annotation: plateau -->
    {#if px !== undefined}
      <line class="annot-line" x1={px - 4} x2={w} y1={-18} y2={-18} />
      <text class="annot" x={w} y={-24} text-anchor="end">plateau: no louder since the 2000s</text>
    {/if}
    <text class="annot" x={0} y={h - 8}>
      {label(first, isDec)}: {first.median.toFixed(1)} dB → peak {peak.toFixed(1)} dB (+{(peak - first.median).toFixed(1)} dB)
    </text>
  </g>
</svg>
</div>
<p class="hint">Hover or tap a bar for its exact loudness.</p>
<HowToRead>
  <ul>
    <li>Each bar is drawn like the waveform in your DAW: it is mirrored around the centre line, and a <strong>fatter</strong> wave means a <strong>louder</strong> median master.</li>
    <li>Decibels are negative here; closer to 0 dB is louder. The centre line is −16 dB and the top edge −4 dB, near the digital ceiling.</li>
    <li>In the decades view, the faint outer band shows the loudest quarter of tracks from that decade.</li>
  </ul>
</HowToRead>

<style>
  .ramp { display: inline-block; width: 90px; height: 10px; border-radius: 3px; background: linear-gradient(90deg, #5b616e, #f5b942); }
</style>
