<script>
  // "Magic values" check: do the hit-profile results depend on our cutoffs? The reader moves one
  // cutoff at a time (that is what the pipeline precomputes) and sees the staircase redrawn,
  // with our default as a ghost outline for comparison.
  import { scaleBand, scaleLinear, max } from "d3";
  import Toggle from "../Toggle.svelte";

  let { data } = $props(); // hitProfile.robustness

  const keyOf = v => (Array.isArray(v) ? v.join("-") : String(v));
  const ROWS = [
    { param: "hit", label: "A hit means popularity of at least", fmt: v => String(v) },
    { param: "length", label: "The length window is", fmt: v => `${fmtM(v[0])}–${fmtM(v[1] - 1 / 60)}` },
    { param: "vocal", label: "Vocal-led means instrumentalness below", fmt: v => String(v) }
  ];
  function fmtM(m) { const s = Math.round(m * 60); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; }

  let active = $state({ param: "hit", key: "70" });
  const defaultKey = param => keyOf(data.find(r => r.param === param && r.default).value);
  let row = $derived(data.find(r => r.param === active.param && keyOf(r.value) === active.key));
  let base = $derived(data.find(r => r.param === "hit" && r.default));
  let allRise = $derived(data.every(r => r.rises));

  const W = 420, H = 210, m = { top: 22, right: 8, bottom: 34, left: 8 };
  const x = scaleBand().domain([0, 1, 2, 3]).range([m.left, W - m.right]).padding(0.3);
  let y = $derived(scaleLinear().domain([0, max([...row.rates, ...base.rates]) * 1.15]).range([H - m.bottom, m.top]));
  const pct = r => (r < 0.1 ? `${(r * 100).toFixed(1)}%` : `${Math.round(r * 100)}%`);
  const traitLabel = ["none", "1 trait", "2 traits", "all 3"];
</script>

<div class="robust">
  <div class="knobs">
    <p class="once">Move one cutoff at a time; the other two go back to ours.</p>
    {#each ROWS as R (R.param)}
      <div class="knob">
        <span>{R.label}</span>
        <div class="opts">
          <Toggle
            bind:value={() => (active.param === R.param ? active.key : defaultKey(R.param)), v => (active = { param: R.param, key: v })}
            options={data.filter(r => r.param === R.param).map(r => ({ value: keyOf(r.value), label: R.fmt(r.value) + (r.default ? " (ours)" : "") }))} />
        </div>
      </div>
    {/each}
    <p class="verdict">
      {#if row.rises}<strong>Still rises at every step.</strong>{:else}<strong>Does not rise at every step.</strong>{/if}
      With these cutoffs, {pct(row.rates[0])} of tracks with none of the traits are hits, against {pct(row.rates[3])} with all three.
      {#if allRise}The staircase rises in all {data.length} versions we tested, so the pattern is not an artefact of our chosen numbers.{/if}
    </p>
  </div>

  <svg viewBox="0 0 {W} {H}" role="img" aria-label="Share of hits by number of hit-profile traits, with the chosen cutoffs">
    {#each [0, 1, 2, 3] as k (k)}
      <rect class="bar" x={x(k)} width={x.bandwidth()} y={y(row.rates[k])} height={y(0) - y(row.rates[k])} fill={k === 3 ? "var(--accent)" : "var(--context)"} />
      {#if !row.default && active.param !== "hit"}
        <rect x={x(k)} width={x.bandwidth()} y={y(base.rates[k])} height={y(0) - y(base.rates[k])} fill="none"
              stroke="var(--ink)" stroke-dasharray="3 3" opacity="0.7" />
      {/if}
      <text class="v" x={x(k) + x.bandwidth() / 2} y={y(row.rates[k]) - 6}>{pct(row.rates[k])}</text>
      <text class="t" x={x(k) + x.bandwidth() / 2} y={H - 18}>{traitLabel[k]}</text>
    {/each}
    <text class="t" x={W / 2} y={H - 3}>traits a track has (Friday · length · vocal-led)</text>
  </svg>
</div>
<p class="hint">When you change the length or vocal cutoff, a dashed outline shows our version for comparison.</p>

<style>
  .robust { display: grid; grid-template-columns: 1fr minmax(260px, 420px); gap: 1.5rem; align-items: center; margin-top: 1rem; }
  @media (max-width: 760px) { .robust { grid-template-columns: 1fr; } }
  .knob { display: flex; flex-direction: column; gap: .3rem; margin: .5rem 0; font-size: .85rem; color: var(--muted); }
  .opts { display: flex; flex-wrap: wrap; gap: .25rem; }
  .once { font-size: .8rem; color: var(--accent-2); margin: 0 0 .2rem; }
  .verdict { font-size: .9rem; color: #cfcdc8; }
  .verdict strong { color: var(--accent); }
  svg { width: 100%; height: auto; display: block; overflow: visible; }
  .bar { transition: y 0.5s, height 0.5s; }
  .v { fill: var(--ink); font-size: 12px; text-anchor: middle; font-weight: 600; }
  .t { fill: var(--muted); font-size: 11px; text-anchor: middle; }
</style>
