<script>
  // Aha moment: the "hit profile". Author-driven scrollytelling, one change per step:
  // the whole population → each trait on its own → all three stacked → the same check within
  // genre. Framed as a yardstick ("know where you stand"), not a recipe: a finished song is finished. The graphic is derived entirely from `step` (and the page-wide genre).
  import { fade } from "svelte/transition";
  import Scrolly from "../Scrolly.svelte";
  import DotGrid from "./DotGrid.svelte";
  import { sel } from "../selection.svelte.js";
  import { fmtInt } from "../format.js";
  import Why from "../Why.svelte";

  let { data } = $props();

  let step = $state(0);

  const pct = r => (r < 0.1 ? `${(r * 100).toFixed(1)}%` : `${Math.round(r * 100)}%`);
  const times = (a, b) => `${(a / b).toFixed(1)}×`;

  let P = $derived(data.per_rule);
  let C = $derived(data.by_count);
  let W = $derived(data.within_genre);
  let [y0, y1] = $derived(data.years);
  let genreRow = $derived(W.genres.find(g => g.genre === sel.genre) ?? null);
  const countTitle = ["none of the three", "1 of the 3", "2 of the 3", "all three"];

  const pair = (k, yes, no) => [
    { id: `${k}-yes`, title: yes, ...P[k].yes, emphasis: true },
    { id: `${k}-no`, title: no, ...P[k].no }
  ];
  let staircase = $derived(C.map(c => ({ id: `c${c.met}`, title: `has ${countTitle[c.met]}`, ...c, emphasis: c.met === 3 })));

  // what the sticky graphic shows at each step: its own title (Lab 5 feedback) + groups
  let frames = $derived([
    { title: `All tracks released ${y0}–${y1}`, groups: [{ id: "all", title: "every track", ...data.overall }] },
    { title: "① Released on a Friday?", groups: pair("friday", "on a Friday", "on another day") },
    { title: "② 2.5–3.5 minutes long?", groups: pair("length", "2:30–3:29 long", "shorter or longer") },
    { title: "③ Vocal-led?", groups: pair("vocal", "vocal-led", "mostly instrumental") },
    { title: "All three traits, stacked", groups: staircase },
    genreRow
      ? { title: `Within one genre: ${genreRow.genre}`,
          groups: genreRow.by_count.map(c => ({ id: `g-${genreRow.genre}-${c.met}`, title: `has ${countTitle[c.met]}`, ...c, emphasis: c.met === 3 })) }
      : { title: "All three traits, stacked", groups: staircase }
  ]);
  let frame = $derived(frames[Math.min(step, frames.length - 1)]);
</script>

<Scrolly bind:step>
  {#snippet graphic()}
    <p class="gtitle">{frame.title}</p>
    <p class="gsub">Each grid is 100 typical tracks from the group. Lit (green) dots, filled from the bottom, are hits (popularity ≥ 70).</p>
    {#key frame.title + (genreRow?.genre ?? "")}
      <div class="grids" in:fade={{ duration: 250 }}>
        {#each frame.groups as g (g.id)}
          <DotGrid rate={g.n >= 20 ? g.hit_rate : null} title={g.title} n={g.n} emphasis={g.emphasis} small={frame.groups.length > 2} />
        {/each}
      </div>
    {/key}
  {/snippet}

  <div class="scrolly-step" class:active={step === 0}><div>
    <p>Back to the wall of dots. Of {fmtInt(data.overall.n)} tracks released {y0}–{y1} with an exact release date,
      <strong>{pct(data.overall.hit_rate)}</strong> became hits: <Why term="about {Math.round(data.overall.hit_rate * 100)} in every 100" label="Why do these numbers differ from the dot wall?">The
        wall at the top is a random sample of 1,500 tracks from 2015–2021, so its group shares (like 4% for instrumental tracks)
        come from a few hundred dots and wobble. Here we use all {fmtInt(data.overall.n)} tracks from 2016–2021 with an exact
        release date, so these shares are more precise. Popularity medians (like "instrumental: 6") are a different measure:
        the typical score, not the share of hits.</Why>.</p>
    <p>Now split them by the three traits from the story so far, one at a time.</p>
  </div></div>

  <div class="scrolly-step" class:active={step === 1}><div>
    <p><strong>Release day.</strong> {pct(P.friday.yes.hit_rate)} of Friday releases became hits, against
      {pct(P.friday.no.hit_rate)} of releases on other days: hits were {times(P.friday.yes.hit_rate, P.friday.no.hit_rate)} as common.</p>
  </div></div>

  <div class="scrolly-step" class:active={step === 2}><div>
    <p><strong>Length.</strong> Tracks between 2:30 and 3:29: {pct(P.length.yes.hit_rate)} hits.
      Everything shorter or longer: {pct(P.length.no.hit_rate)}.</p>
  </div></div>

  <div class="scrolly-step" class:active={step === 3}><div>
    <p><strong>Vocals.</strong> The biggest single gap. Vocal-led tracks: {pct(P.vocal.yes.hit_rate)} hits.
      Mostly instrumental tracks: {pct(P.vocal.no.hit_rate)}. Hits were {times(P.vocal.yes.hit_rate, P.vocal.no.hit_rate)} as common with vocals.</p>
  </div></div>

  <div class="scrolly-step" class:active={step === 4}><div>
    <p><strong>Now stack them.</strong> Tracks with none of the three traits: {pct(C[0].hit_rate)} hits.
      All three: <strong>{pct(C[3].hit_rate)}</strong>, {times(C[3].hit_rate, C[0].hit_rate)} as many.
      Each extra trait comes with a higher share of hits.</p>
    <p>{fmtInt(C[3].n)} tracks ({pct(C[3].n / data.overall.n)}) have all three, so this is a common profile, not a rare formula.
      Still, only {pct((C[3].n * C[3].hit_rate) / (data.overall.n * data.overall.hit_rate))} of all hits have all three.</p>
  </div></div>

  <div class="scrolly-step" class:active={step === 5}><div>
    <p><strong>Is it just genre?</strong> Pop songs are short and vocal and pop is popular, so the staircase could just
      be pop. Holding genre fixed, tracks with all three traits still had more hits than those with the
      fewest in <strong><Why term="{W.all3_beats_fewest} of {W.comparable_genres} genres" label="Why only {W.comparable_genres} genres?">A
      staircase needs enough tracks in each of its four groups. We only check genres with at least {W.min_tracks} tracks, and
      where at least 20 tracks have all three traits.</Why></strong>.</p>
    {#if genreRow}
      <p>The grids now show <strong>{genreRow.genre}</strong> only ({fmtInt(genreRow.n)} tracks).</p>
    {:else}
      <p class="muted">Pick a genre in any chart above to see its own staircase here.</p>
    {/if}
    <p class="muted">These are patterns, not causes. Major labels also release on Fridays and have bigger budgets,
      and this data can't separate the trait from who releases the song. Read it as a yardstick for what to expect,
      not as instructions for rewriting a finished song.</p>
  </div></div>
</Scrolly>

<style>
  .gtitle { font-size: 1.15rem; font-weight: 700; margin: 0; }
  .gsub { font-size: .8rem; color: var(--muted); margin: .2rem 0 1rem; }
  .grids { display: flex; flex-wrap: wrap; gap: 1.2rem; align-items: flex-end; }
  @media (max-width: 760px) { .grids { gap: .6rem; flex-wrap: nowrap; } .gsub { display: none; } }
  .scrolly-step p { margin: .3rem 0; color: #cfcdc8; }
  .scrolly-step strong { color: var(--ink); }
  .muted { color: var(--muted) !important; font-size: .88rem; }
</style>
