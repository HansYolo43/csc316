<script>
  // Next step: "Where does your track stand?" After the author-driven story, the reader describes
  // their finished song and sees where it sits on the story's charts (mini versions with "you"
  // marked), relative to recent releases and to their genre. Critique-driven framing: an artist
  // can't remake a finished song, so this positions the track and sets expectations; it gives no
  // instructions. Genre is the page-wide selection, so choosing it here highlights it everywhere.
  import { median } from "d3";
  import Toggle from "../Toggle.svelte";
  import GenrePicker from "../GenrePicker.svelte";
  import MiniBars from "./MiniBars.svelte";
  import DotGrid from "./DotGrid.svelte";
  import { sel } from "../selection.svelte.js";
  import { fmtMinSec, fmtPct0, fmtInt } from "../format.js";

  let { length, vocals, fridayExtras, explicit, hitProfile, genres } = $props();

  // ---- the reader's finished track (defaults: a typical 4-minute vocal song) ----
  let minutes = $state(4.0);
  let day = $state("Fri");
  let band = $state("fully vocal");
  let isExplicit = $state("clean");

  const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  const VOCAL_CHOICES = [
    ["fully vocal", "Lead vocal all the way through"],
    ["mostly vocal", "Vocals, with some instrumental sections"],
    ["mixed", "About half vocal, half instrumental"],
    ["mostly instrumental", "Mostly instrumental (a vocal hook or sample)"],
    ["instrumental", "Instrumental"]
  ];
  const VOCAL_SHORT = { "fully vocal": "vocal", "mostly vocal": "mostly vocal", mixed: "mixed",
                        "mostly instrumental": "mostly instr.", instrumental: "instr." };
  const EDGES = [0, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6, 20]; // same bins as the pipeline's length chart
  const MARKET = 0.35; // below this Friday share, a genre's market mostly releases on other days

  // ---- lookups into the story's data ----
  let binIdx = $derived(Math.max(0, EDGES.findIndex(e => minutes < e) - 1));
  let lenBin = $derived(length.by_length[binIdx]);
  let dayRow = $derived(fridayExtras.weekday.find(d => d.day === day));
  let bandIdx = $derived(vocals.findIndex(v => v.band === band));
  let bandRow = $derived(vocals[bandIdx]);
  let genreFriday = $derived(fridayExtras.by_genre.find(g => g.genre === sel.genre) ?? null);
  let genreExplicit = $derived(explicit.find(g => g.genre === sel.genre) ?? null);

  // where the track sits among recent releases (share strictly before its group + half of its group)
  const shareBefore = (rows, i) => {
    const total = rows.reduce((a, r) => a + r.n, 0);
    return (rows.slice(0, i).reduce((a, r) => a + r.n, 0) + rows[i].n / 2) / total;
  };
  let longerThan = $derived(shareBefore(length.by_length, binIdx));
  let moreVocalThan = $derived(1 - shareBefore(vocals, bandIdx));
  let dayShare = $derived(dayRow.n / fridayExtras.weekday.reduce((a, r) => a + r.n, 0));

  // genre landscape position (same genres and medians as the bubble chart)
  let shown = $derived(genres.filter(g => g.reliable && g.crowd_tracks_600k !== null && g.crowd_tracks_600k >= 20));
  let genreInfo = $derived(shown.find(g => g.track_genre === sel.genre) ?? null);
  let corner = $derived.by(() => {
    if (!genreInfo) return null;
    const crowded = genreInfo.crowd_tracks_600k >= median(shown, g => g.crowd_tracks_600k);
    const loved = genreInfo.median_pop >= median(shown, g => g.median_pop);
    return `${crowded ? "crowded" : "niche"} & ${loved ? "loved" : "less popular"}`;
  });
  let genreOptions = $derived([...new Set([
    ...shown.map(g => g.track_genre), ...explicit.map(g => g.genre), ...fridayExtras.by_genre.map(g => g.genre)
  ])]);

  // ---- the three hit-profile traits ----
  let traits = $derived({
    friday: day === "Fri",
    length: minutes >= 2.5 && minutes < 3.5,
    vocal: band === "fully vocal" || band === "mostly vocal"
  });
  let met = $derived(Number(traits.friday) + Number(traits.length) + Number(traits.vocal));
  // the exact combination of traits, not just how many (think-aloud: an instrumental Friday track
  // was shown the 2-of-3 rate, 8.2%, although instrumental Friday tracks of that length hit 3.7%)
  let profile = $derived(hitProfile.combos.find(c =>
    c.friday === traits.friday && c.length === traits.length && c.vocal === traits.vocal));
  let comboText = $derived([
    traits.friday ? "released on a Friday" : "released on another day",
    traits.length ? "2:30–3:29 long" : "shorter or longer than 2:30–3:29",
    traits.vocal ? "vocal-led" : "mostly instrumental"
  ].join(", "));

  // ---- descriptions: what the data says about tracks like this, never what to do ----
  let dayNote = $derived.by(() => {
    const market = genreFriday
      ? ` ${fmtPct0(genreFriday.share)} of ${sel.genre} releases come out on a Friday${genreFriday.share < MARKET ? ", so in your market Friday is not the norm" : ""}.`
      : "";
    const noSplit = sel.genre ? ` (We don't have enough dated ${sel.genre} tracks to compare popularity by day within the genre.)` : "";
    return { fits: traits.friday, text: `${fmtPct0(dayShare)} of recent releases came out on a ${day === "Fri" ? "Friday" : day}, with a median popularity of ${dayRow.median}.${market}${noSplit}` };
  });
  let lenNote = $derived({
    fits: traits.length,
    text: `${fmtMinSec(minutes)} is longer than about ${fmtPct0(longerThan)} of recent releases. Tracks of ${lenBin.bin} min had a median popularity of ${lenBin.median}.`
  });
  let vocalNote = $derived({
    fits: traits.vocal,
    text: `${moreVocalThan >= 0.5 ? `More vocal than about ${fmtPct0(moreVocalThan)}` : `More instrumental than about ${fmtPct0(1 - moreVocalThan)}`} of recent releases. Tracks like this had a median popularity of ${bandRow.median}.`
  });
  let explicitNote = $derived.by(() => {
    if (!sel.genre) return { fits: null, text: "Explicit or clean depends on the genre. Pick your genre to see its pattern." };
    if (!genreExplicit) return { fits: null, text: `${sel.genre} has too few explicit or clean tracks to compare fairly.` };
    const gap = genreExplicit.explicit - genreExplicit.clean;
    if (Math.abs(gap) <= 2)
      return { fits: null, text: `In ${sel.genre} it barely matters: explicit ${genreExplicit.explicit}, clean ${genreExplicit.clean}.` };
    const leader = gap > 0 ? "explicit" : "clean";
    return { fits: leader === isExplicit,
             text: `In ${sel.genre}, ${leader} tracks have the higher median popularity (${Math.max(genreExplicit.explicit, genreExplicit.clean)} vs ${Math.min(genreExplicit.explicit, genreExplicit.clean)}).` };
  });
  const badge = f => (f === null ? ["none", "No pattern"] : f ? ["ok", "Fits"] : ["off", "Outside"]);
</script>

<div class="tool">
  <form class="inputs" onsubmit={e => e.preventDefault()}>
    <h3>Your finished track</h3>

    <label class="field">
      <span>Length <strong>{fmtMinSec(minutes)}</strong></span>
      <input type="range" min="1" max="8" step={1 / 12} bind:value={minutes} aria-valuetext={fmtMinSec(minutes)} />
    </label>

    <div class="field">
      <span>Planned release day</span>
      <div class="days"><Toggle bind:value={day} options={DAYS.map(d => ({ value: d, label: d }))} /></div>
    </div>

    <label class="field">
      <span>Vocals</span>
      <select class="select" bind:value={band}>
        {#each VOCAL_CHOICES as [v, l] (v)}<option value={v}>{l}</option>{/each}
      </select>
    </label>

    <div class="field">
      <span>Lyrics</span>
      <div class="days"><Toggle bind:value={isExplicit} options={[{ value: "clean", label: "Clean" }, { value: "explicit", label: "Explicit" }]} /></div>
    </div>

    <div class="field genre">
      <GenrePicker id="check-genre" options={genreOptions} label="Genre" missing="no data for this genre" />
    </div>
  </form>

  <div class="results" aria-live="polite">
    <div class="summary">
      <DotGrid rate={profile.hit_rate} n={profile.n} title="of tracks with your traits became hits" emphasis={met === 3} />
      <div>
        <p class="big">Your track has <strong>{met} of the 3</strong> traits hits most often share.</p>
        <p>Of the {fmtInt(profile.n)} tracks released 2016–2021 that were {comboText},
          {(profile.hit_rate * 100).toFixed(1)}% became hits (all tracks: {(hitProfile.overall.hit_rate * 100).toFixed(1)}%).
          That is a realistic baseline for what to expect, not a prediction for your song.</p>
        {#if genreInfo}
          <p class="muted">{sel.genre} sits in the <strong>{corner}</strong> corner of the genre landscape: median popularity
            {genreInfo.median_pop}, {fmtPct0(genreInfo.share_hits)} of its tracks are hits.</p>
        {:else if sel.genre}
          <p class="muted">{sel.genre} isn't on the genre landscape: its size can't be measured from artist tags.</p>
        {:else}
          <p class="muted">Pick your genre to see where it sits in the genre landscape.</p>
        {/if}
      </div>
    </div>

    <div class="cards">
      {#each [
        { key: "day", title: "Release day", href: "#friday", note: dayNote },
        { key: "len", title: "Length", href: "#length", note: lenNote },
        { key: "voc", title: "Vocals", href: "#vocals", note: vocalNote },
        { key: "exp", title: "Explicit or clean", href: "#explicit", note: explicitNote }
      ] as c (c.key)}
        {@const [cls, word] = badge(c.note.fits)}
        <article class="card {cls}">
          <header><span class="badge">{word}</span> {c.title} <a href={c.href}>chart ↑</a></header>
          {#if c.key === "day"}
            <MiniBars data={fridayExtras.weekday.map(d => ({ label: d.day, value: d.median }))} mark={day} good={new Set(["Fri"])}
                      label="Median popularity by release day, your day marked" />
          {:else if c.key === "len"}
            <MiniBars data={length.by_length.map(d => ({ label: d.bin, value: d.median }))} mark={lenBin.bin} good={new Set(["2.5–3", "3–3.5"])}
                      label="Median popularity by song length, your length marked" />
          {:else if c.key === "voc"}
            <MiniBars data={vocals.map(d => ({ label: VOCAL_SHORT[d.band], value: d.median }))} mark={VOCAL_SHORT[band]}
                      good={new Set(["vocal", "mostly vocal"])} label="Median popularity by how instrumental a track is, yours marked" />
          {:else if genreExplicit}
            <svg viewBox="0 0 300 50" role="img" aria-label="Clean versus explicit median popularity in {sel.genre}">
              <line x1="0" x2="300" y1="22" y2="22" stroke="var(--faint)" />
              <line x1={genreExplicit.clean * 3.5} x2={genreExplicit.explicit * 3.5} y1="22" y2="22" stroke-width="3"
                    stroke={genreExplicit.explicit > genreExplicit.clean ? "var(--accent)" : genreExplicit.explicit < genreExplicit.clean ? "var(--neg)" : "var(--context)"} />
              <circle cx={genreExplicit.clean * 3.5} cy="22" r="5.5" fill="var(--bg)" stroke="var(--ink)" stroke-width={isExplicit === "clean" ? 2.5 : 1.5} />
              <circle cx={genreExplicit.explicit * 3.5} cy="22" r="5.5" fill="var(--ink)" />
              <text class="you" x={(isExplicit === "clean" ? genreExplicit.clean : genreExplicit.explicit) * 3.5} y="10" text-anchor="middle">you</text>
              <text class="lbl" x={genreExplicit.clean * 3.5} y="38" text-anchor="middle">clean {genreExplicit.clean}</text>
              <text class="lbl" x={genreExplicit.explicit * 3.5} y="38" text-anchor="middle" dy={Math.abs(genreExplicit.explicit - genreExplicit.clean) < 12 ? 10 : 0}>explicit {genreExplicit.explicit}</text>
            </svg>
          {/if}
          <p>{c.note.text}</p>
        </article>
      {/each}
    </div>
  </div>
</div>

<style>
  .tool { display: grid; grid-template-columns: minmax(240px, 300px) 1fr; gap: 2rem; margin-top: 1.2rem; }
  @media (max-width: 800px) { .tool { grid-template-columns: 1fr; } }

  .inputs { background: var(--panel); border: 1px solid var(--faint); border-radius: 10px; padding: 1rem 1.1rem; align-self: start; position: sticky; top: 3.5rem; }
  @media (max-width: 800px) { .inputs { position: static; } }
  .inputs h3 { color: var(--ink); font-size: 1rem; margin: 0 0 .6rem; }
  .field { display: flex; flex-direction: column; gap: .35rem; margin: .8rem 0; font-size: .85rem; color: var(--muted); }
  .field strong { color: var(--ink); }
  .field input[type="range"] { accent-color: var(--accent); width: 100%; }
  .days { display: flex; flex-wrap: wrap; gap: .25rem; }
  .days :global(.toggle) { padding: .2rem .55rem; }
  .genre :global(.controls) { margin: 0; }

  .summary { display: flex; gap: 1.4rem; align-items: flex-end; margin-bottom: 1.2rem; }
  .summary :global(.grid) { flex: 0 0 120px; }
  .summary p { margin: .3rem 0; color: #cfcdc8; }
  .big { font-size: 1.15rem; }
  .big strong { color: var(--accent); }
  .muted { color: var(--muted) !important; font-size: .85rem; }
  .muted strong { color: var(--ink); }

  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: .9rem; }
  .card { background: var(--panel); border: 1px solid var(--faint); border-left: 4px solid var(--context); border-radius: 8px; padding: .7rem .9rem; }
  .card.ok { border-left-color: var(--accent); }
  .card.off { border-left-color: var(--neg); }
  .card header { font-size: .9rem; font-weight: 600; display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; margin-bottom: .4rem; }
  .card header a { margin-left: auto; font-weight: 400; font-size: .75rem; color: var(--muted); }
  .card p { font-size: .82rem; color: #cfcdc8; margin: .4rem 0 0; }
  .badge { white-space: nowrap; font-size: .7rem; text-transform: uppercase; letter-spacing: .05em; padding: .1rem .45rem; border-radius: 999px; background: var(--faint); color: var(--ink); }
  .ok .badge { background: var(--accent); color: #0b0d10; }
  .off .badge { background: var(--neg); color: #0b0d10; }
  .card svg { width: 100%; height: auto; display: block; overflow: visible; }
  .you { fill: var(--ink); font-size: 10px; font-weight: 700; }
  .lbl { fill: var(--muted); font-size: 9px; }
</style>
