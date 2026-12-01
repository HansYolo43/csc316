<!--
  "How niche is your artist?" Search an artist, get a playful niche score.
  0% = as followed as the biggest artist on Spotify, 100% = the median artist (57 followers),
  on a log scale of followers.
-->
<script>
  import { tweened } from "svelte/motion";
  import { cubicOut } from "svelte/easing";
  import { niche } from "../data.js";

  const MAX = Math.log(niche.artists[0][1]);
  const MED = Math.log(Math.max(1, niche.median_followers));
  const hay = niche.artists.map((a) => a[0].toLowerCase());
  const TRY = ["Ed Sheeran", "Clairo", "Men I Trust", "Alvvays"];

  let query = $state("");
  let picked = $state(null);
  const shown = tweened(0, { duration: 1000, easing: cubicOut });

  const matches = $derived.by(() => {
    const q = query.trim().toLowerCase();
    if (q.length < 2 || (picked != null && niche.artists[picked][0].toLowerCase() === q)) return [];
    const starts = [], has = [];
    for (let i = 0; i < hay.length && starts.length < 6; i++) {
      if (hay[i].startsWith(q)) starts.push(i);
      else if (has.length < 6 && hay[i].includes(q)) has.push(i);
    }
    return [...starts, ...has].slice(0, 6);
  });

  const score = $derived(
    picked == null ? null
    : Math.round(Math.min(100, Math.max(0, (100 * (MAX - Math.log(Math.max(1, niche.artists[picked][1])))) / (MAX - MED))))
  );

  // share of all Spotify artists with fewer followers (from the 0.1-percentile cut-offs)
  const beats = $derived.by(() => {
    if (picked == null) return null;
    const x = niche.artists[picked][1], q = niche.quantiles;
    let i = 0;
    while (i < q.length - 1 && q[i + 1] < x) i++;
    return (i / 10).toFixed(1);
  });

  const vibe = $derived(
    score == null ? null
    : score >= 85 ? ["🔦", "Deep cut. You basically discovered them."]
    : score >= 60 ? ["🎧", "Certified niche. Serious indie cred."]
    : score >= 40 ? ["🌱", "Cult favourite. Known in the right circles."]
    : score >= 20 ? ["📻", "Pretty mainstream. Your friends know them."]
    : ["🏟️", "Not niche at all. Stadium energy."]
  );

  $effect(() => {
    if (score != null) {
      shown.set(0, { duration: 0 });
      shown.set(score);
    }
  });

  function pick(i) {
    picked = i;
    query = niche.artists[i][0];
  }

  function tryName(name) {
    const i = hay.indexOf(name.toLowerCase());
    if (i >= 0) pick(i);
  }
</script>

<div class="niche">
  <h3>How niche is your artist?</h3>

  <div class="search">
    <input
      type="search"
      placeholder="Type an artist…"
      bind:value={query}
      onkeydown={(e) => e.key === "Enter" && matches.length && pick(matches[0])}
      aria-label="Search an artist"
      autocomplete="off"
    />
    {#if matches.length}
      <ul class="matches">
        {#each matches as i (i)}
          <li><button type="button" onclick={() => pick(i)}>{niche.artists[i][0]}</button></li>
        {/each}
      </ul>
    {/if}
  </div>

  {#if score == null}
    <p class="try">
      Try:
      {#each TRY as name}
        <button type="button" class="chip" onclick={() => tryName(name)}>{name}</button>
      {/each}
    </p>
  {:else}
    <div class="result" aria-live="polite">
      <div class="score">
        <span class="emoji">{vibe[0]}</span>
        <span class="num">{Math.round($shown)}%</span>
        <span class="word">niche</span>
      </div>
      <p class="vibe">{vibe[1]}</p>

      <div class="meter" aria-hidden="true">
        <div class="fill" style:width="{$shown}%"></div>
        <div class="knob" style:left="{$shown}%">{vibe[0]}</div>
      </div>
      <div class="ends" aria-hidden="true"><span>🏟️ mainstream</span><span>niche 🔦</span></div>

      <p class="fine">Bigger than {beats}% of Spotify artists, because most artists are tiny.</p>
    </div>
  {/if}
</div>

<style>
  .niche { max-width: 560px; margin: 2rem 0; }
  .search { position: relative; z-index: 2; }
  input {
    width: 100%; box-sizing: border-box; background: #1a1a1a; color: inherit;
    border: 1px solid #333; border-radius: 999px; padding: 0.6rem 1rem; font: inherit;
  }
  input:focus { outline: 2px solid #1ed760; outline-offset: 1px; }
  .matches {
    position: absolute; left: 0; right: 0; list-style: none; margin: 0.3rem 0 0; padding: 0.3rem;
    background: #181818; border: 1px solid #333; border-radius: 10px;
  }
  .matches button {
    width: 100%; text-align: left; background: none; color: inherit; border: none;
    padding: 0.4rem 0.6rem; border-radius: 6px; cursor: pointer; font: inherit;
  }
  .matches button:hover, .matches button:focus-visible { background: #2a2a2a; }
  .try { font-size: 0.85rem; opacity: 0.8; display: flex; gap: 0.4rem; flex-wrap: wrap; align-items: center; }
  .chip {
    background: #1c1c1c; color: inherit; border: 1px solid #333; border-radius: 999px;
    padding: 0.3rem 0.7rem; cursor: pointer; font: inherit; font-size: 0.85rem;
  }
  .chip:hover { border-color: #1ed760; }
  .result { margin-top: 1.25rem; }
  .score { display: flex; align-items: baseline; gap: 0.5rem; }
  .emoji { font-size: 2.2rem; }
  .num { font-size: 3.5rem; font-weight: 800; color: #1ed760; line-height: 1; font-variant-numeric: tabular-nums; }
  .word { font-size: 1.5rem; font-weight: 700; }
  .vibe { font-size: 1.05rem; margin: 0.4rem 0 1rem; }
  .meter {
    position: relative; height: 12px; border-radius: 999px;
    background: linear-gradient(90deg, #333, #1ed760);
  }
  .fill { height: 100%; border-radius: 999px; background: rgba(255, 255, 255, 0.08); }
  .knob {
    position: absolute; top: 50%; transform: translate(-50%, -50%);
    font-size: 1.4rem; filter: drop-shadow(0 1px 3px rgba(0, 0, 0, 0.8));
  }
  .ends { display: flex; justify-content: space-between; font-size: 0.75rem; opacity: 0.6; margin-top: 0.5rem; }
  .fine { font-size: 0.8rem; opacity: 0.55; margin-top: 0.75rem; }
</style>
