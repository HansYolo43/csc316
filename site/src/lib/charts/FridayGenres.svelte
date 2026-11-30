<script>
  // ⑥c Friday share by genre, 2016-2021 (storyboard Figure M1). Lollipop per genre against the
  // 14% chance line. Linked to the page-wide genre selection.
  import { scaleLinear, scaleBand, axisTop, format } from "d3";
  import { axis } from "../axis.js";
  import { tooltip } from "../tooltip.svelte.js";
  import { sel, setGenre } from "../selection.svelte.js";
  import { fmtPct0 } from "../format.js";
  import Legend from "../Legend.svelte";

  let { data } = $props(); // [{ genre, share, n }] sorted by share, descending

  let cw = $state(0);
  let W = $derived(Math.max(300, cw || 480));
  const rowH = 17, m = { top: 34, right: 40, bottom: 8, left: 112 };
  let w = $derived(W - m.left - m.right);
  let h = $derived(data.length * rowH);
  let x = $derived(scaleLinear().domain([0, 1]).range([0, w]));
  let focusHere = $derived(data.some(d => d.genre === sel.genre));
  let y = $derived(scaleBand().domain(data.map(d => d.genre)).range([0, h]).padding(0.3));
</script>

<Legend items={[{ kind: "dot", color: "var(--accent)", label: "half or more on Fridays" }, { kind: "dot", color: "var(--neg)", label: "mostly other days" }]} />
<div bind:clientWidth={cw}>
  <svg viewBox="0 0 {W} {h + m.top + m.bottom}" role="img" aria-label="Share of each genre's releases that came out on a Friday">
    <g transform="translate({m.left},{m.top})">
      <g class="grid" use:axis={{ axis: axisTop(x).ticks(4).tickSize(-h).tickFormat(() => "") }} />
      <g class="axis" use:axis={{ axis: axisTop(x).ticks(4).tickFormat(format(".0%")) }} />
      <line class="annot-line" x1={x(1 / 7)} x2={x(1 / 7)} y1={0} y2={h} />
      <text class="annot" x={x(1 / 7) + 4} y={h - 4}>14% = chance</text>

      {#each data as d (d.genre)}
        {@const c = d.share >= 0.5 ? "var(--accent)" : "var(--neg)"}
        <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
        <g class="frow" style:opacity={!focusHere || d.genre === sel.genre ? 1 : 0.4} transform="translate(0,{y(d.genre) + y.bandwidth() / 2})"
           onclick={() => setGenre(d.genre === sel.genre ? null : d.genre)}
           use:tooltip={{ title: d.genre, lines: [`${fmtPct0(d.share)} released on a Friday`, `${d.n} tracks with an exact date`] }}>
          <rect x={-m.left} y={-rowH / 2} width={W} height={rowH} fill="transparent" />
          <text class="dlabel" x={-8} y={4} text-anchor="end" font-weight={d.genre === sel.genre ? 700 : 400}>{d.genre}</text>
          <line x1={0} x2={x(d.share)} stroke={c} stroke-opacity="0.5" stroke-width="2" />
          <circle cx={x(d.share)} r="4.5" fill={c} />
          {#if d.genre === sel.genre}
            <text class="value-label" x={x(d.share) + 10} y={4} text-anchor="start">{fmtPct0(d.share)}</text>
          {/if}
        </g>
      {/each}
    </g>
  </svg>
</div>

<style>
  .frow { cursor: pointer; transition: opacity 0.3s; }
</style>
