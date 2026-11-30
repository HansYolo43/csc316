<script>
  // "Out of 100 tracks, how many are hits?" A 10x10 grid in the same visual language as the hook's
  // wall: green dot = hit. Lit dots fill from the bottom-left and light up one by one when the
  // grid appears, so a change of group reads as a new count, not a redraw.
  import { fmtInt } from "../format.js";

  /** @type {{ rate: number | null, title: string, n: number, emphasis?: boolean, small?: boolean }} */
  let { rate, title, n, emphasis = false, small = false } = $props();

  let lit = $derived(rate === null ? 0 : Math.round(rate * 100));
  let pct = $derived(rate === null ? "–" : rate < 0.1 ? `${(rate * 100).toFixed(1)}%` : `${Math.round(rate * 100)}%`);
  const gap = 13;
</script>

<figure class="grid" class:emphasis class:small>
  <figcaption>
    <span class="pct">{pct}</span>
    <span class="title">{title}</span>
    <span class="n">{n < 20 ? "too few tracks" : `${fmtInt(n)} tracks`}</span>
  </figcaption>
  <svg viewBox="0 0 {10 * gap} {10 * gap}" role="img" aria-label="{title}: {pct} are hits">
    {#each { length: 100 } as _, k (k)}
      <circle cx={(k % 10) * gap + gap / 2} cy={(9 - Math.floor(k / 10)) * gap + gap / 2} r="4.6"
              class:lit={k < lit} style:animation-delay="{k * 28}ms" />
    {/each}
  </svg>
</figure>

<style>
  .grid { margin: 0; flex: 1 1 110px; max-width: 150px; display: flex; flex-direction: column; gap: .35rem; }
  .grid.small { max-width: 120px; flex-basis: 90px; }
  figcaption { display: flex; flex-direction: column; line-height: 1.2; min-height: 4.6em; justify-content: flex-end; }
  .pct { font-size: 1.6rem; font-weight: 700; color: var(--ink); }
  .small .pct { font-size: 1.2rem; }
  .emphasis .pct { color: var(--accent); }
  .title { font-size: .8rem; color: var(--ink); }
  .n { font-size: .72rem; color: var(--muted); }
  svg { width: 100%; height: auto; display: block; }
  circle { fill: #5b616e; }
  circle.lit { fill: var(--accent); animation: light 0.35s ease-out both; }
  @keyframes light { from { fill: #5b616e; transform: scale(0.6); } to { fill: var(--accent); transform: scale(1); } }
  circle { transform-box: fill-box; transform-origin: center; }
  @media (max-width: 760px) {
    .grid.small { flex-basis: 64px; }
    .pct { font-size: 1.3rem; }
    .small .pct { font-size: 1rem; }
    .title { font-size: .7rem; }
    figcaption { min-height: 5.2em; }
  }
</style>
