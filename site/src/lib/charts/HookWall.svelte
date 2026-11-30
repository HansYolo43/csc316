<script>
  // Hook: "wall of dots" - each dot is a real track, hits light up.
  import { shuffle } from "d3";
  import { fade } from "svelte/transition";
  import { tooltip } from "../tooltip.svelte.js";
  import { fmtMinSec } from "../format.js";

  let { sample } = $props();

  const cols = 60, r = 4.2, gap = 15, W = cols * gap;
  let tracks = $derived(shuffle(sample.slice()));
  let H = $derived(Math.ceil(tracks.length / cols) * gap);
</script>

<svg viewBox="0 0 {W} {H}">
  {#each tracks as d, i (i)}
    <circle
      cx={(i % cols) * gap + gap / 2}
      cy={Math.floor(i / cols) * gap + gap / 2}
      {r}
      fill={d.hit ? "var(--accent)" : "#3a3f4a"}
      opacity={d.hit ? 1 : 0.8}
      in:fade|global={{ delay: i * 0.8, duration: 300 }}
      use:tooltip={{ title: d.name, lines: [`${d.year} · ${fmtMinSec(d.duration_min)} · popularity ${d.popularity}`] }}
    />
  {/each}
</svg>
