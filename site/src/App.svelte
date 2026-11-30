<script>
  // The story page, following the data-storytelling arc (lecture 07, Dykes):
  // Hook → Rising insights ①–⑥ (+ a context strip) → Aha moment (hit profile) → Next step (where your track stands).
  // Framing (critique): an artist can't remake a finished song, so the page describes where a song stands
  // and what to expect; it does not tell artists what to change.
  // Every number in the text is computed from the data files, so headlines can't drift from the charts.
  import { sum, min, max } from "d3";
  import * as data from "./lib/data.js";
  import { fmtInt, fmtPct0, fmtPct1, fmtMinSec } from "./lib/format.js";
  import { clearGenre } from "./lib/selection.svelte.js";
  import Tooltip from "./lib/Tooltip.svelte";
  import HookWall from "./lib/charts/HookWall.svelte";
  import GenreBubbles from "./lib/charts/GenreBubbles.svelte";
  import HitFeatures from "./lib/charts/HitFeatures.svelte";
  import VocalsBars from "./lib/charts/VocalsBars.svelte";
  import LoudnessWave from "./lib/charts/LoudnessWave.svelte";
  import LengthLine from "./lib/charts/LengthLine.svelte";
  import LengthBars from "./lib/charts/LengthBars.svelte";
  import ExplicitDumbbell from "./lib/charts/ExplicitDumbbell.svelte";
  import FridayLine from "./lib/charts/FridayLine.svelte";
  import FridayDays from "./lib/charts/FridayDays.svelte";
  import FridayGenres from "./lib/charts/FridayGenres.svelte";
  import GenrePicker from "./lib/GenrePicker.svelte";
  import HitProfile from "./lib/charts/HitProfile.svelte";
  import CheckTrack from "./lib/charts/CheckTrack.svelte";
  import RobustnessCheck from "./lib/charts/RobustnessCheck.svelte";
  import Why from "./lib/Why.svelte";

  // nav highlights the section currently in view (sections are observed once the page mounts)
  let current = $state("hook");
  $effect(() => {
    const io = new IntersectionObserver(
      entries => { for (const e of entries) if (e.isIntersecting) current = e.target.id; },
      { rootMargin: "-45% 0px -50% 0px" }
    );
    nav.forEach(([id]) => { const el = document.getElementById(id); if (el) io.observe(el); });
    return () => io.disconnect();
  });

  const nav = [
    ["hook", "Hook"], ["genres", "Genres"], ["sound", "Sound"], ["vocals", "Vocals"],
    ["loudness", "Loudness"], ["length", "Length"], ["explicit", "Explicit"], ["friday", "Friday"],
    ["profile", "Hit profile"], ["checklist", "Where you stand"], ["notes", "Data notes"]
  ];

  // ---- numbers used in the text ----
  const stats = data.hook.stats;
  const nSample = data.hook.sample.length;
  const nHits = data.hook.sample.filter(d => d.hit).length;
  const loudN = sum(data.loudness.decades, d => d.n);
  const loud = data.loudness.decades;
  const loudGain = max(loud, d => d.median) - loud[0].median;

  const vocal = Object.fromEntries(data.vocals.map(d => [d.band, d]));

  const byYear = Object.fromEntries(data.length.by_year.map(d => [d.year, d.median]));
  const lastYear = max(data.length.by_year, d => d.year);
  const lostSec = Math.round((byYear[2000] - byYear[lastYear]) * 60);
  const lenBin = Object.fromEntries(data.length.by_length.map(d => [d.bin, d.median]));

  const gaps = data.explicit.map(d => d.explicit - d.clean);
  const nExplicitAhead = gaps.filter(g => g > 0).length;

  const fri = data.friday;
  const friBefore = fri.filter(d => d.year < 2015), friAfter = fri.filter(d => d.year >= 2016);
  const friDay = Object.fromEntries(data.fridayExtras.weekday.map(d => [d.day, d.median]));
  const otherDays = data.fridayExtras.weekday.filter(d => d.day !== "Fri");
  const fg = data.fridayExtras.by_genre;

  const log = data.cleaningLog;
  const genresShown = data.genres.filter(d => d.reliable && d.crowd_tracks_600k !== null && d.crowd_tracks_600k >= 20).length;
  const genresUnmapped = data.genres.filter(d => d.crowd_tracks_600k === null).length;
  const latin = data.genres.find(d => d.track_genre === "latin");
  const latino = data.genres.find(d => d.track_genre === "latino");
  const hp = data.hitProfile;
  const explicitMin = min(data.explicit, d => Math.min(d.n_explicit, d.n_clean));
  // every genre label the page knows, so the first picker can list genres the bubble chart can't show
  const allGenres = [...new Set([...data.genres.filter(d => d.reliable).map(d => d.track_genre),
                                 ...data.explicit.map(d => d.genre), ...fg.map(d => d.genre)])];
</script>

<svelte:window onkeydown={e => { if (e.key === "Escape") clearGenre(); }} />

<nav class="topnav" aria-label="Sections">
  <span class="brand">Drop It Right</span>
  {#each nav as [id, label] (id)}<a href="#{id}" class:current={current === id} aria-current={current === id ? "location" : undefined}>{label}</a>{/each}
</nav>

<!-- ================= HOOK ================= -->
<header id="hook" class="section hero">
  <p class="kicker">A data story for independent artists</p>
  <h1>You just finished a song.<br />Where does it stand?</h1>
  <p class="lede">
    Streaming is a winner-takes-most game. Of {fmtInt(stats.n_artists)} artists on Spotify,
    the top 1% hold <strong>{fmtPct0(stats.top1pct_follower_share)}</strong> of all followers, while the median artist has
    just <strong>{fmtInt(stats.median_followers)} followers</strong>. Independent artists can't buy a major label's
    marketing budget, and a finished song is finished. What you can know is where it stands: how crowded your genre is,
    which traits hits tend to share, and how your track compares. That sets realistic expectations before you release.
  </p>
  <div class="viz"><HookWall sample={data.hook.sample} /></div>
  <p class="hint">Hover or tap a dot to see the track. Regroup the dots to preview the traits this story looks at.
    Throughout the page, <span class="dotted">dotted-underlined</span> numbers explain where they come from.</p>
  <p class="caption">Each dot is one real track, <Why term="drawn at random" label="Why 1,500 tracks?">All {fmtInt(stats.n_recent)} tracks would be too many dots to read, so we draw
      {fmtInt(nSample)} at random: about as many as fit legibly. The draw is fixed (same seed every time), so the numbers on
      this page don't change. The sample is representative: {fmtPct1(nHits / nSample)} of it are hits, against
      {fmtPct1(stats.recent_hit_share)} of all {fmtInt(stats.n_recent)} tracks.</Why> from the {fmtInt(stats.n_recent)} released 2015–2021.
    Only {nHits} of {fmtInt(nSample)} ({fmtPct1(nHits / nSample)}) are hits, meaning a Spotify
    <Why term="popularity of 70 or more" label="Why popularity 70?">Spotify's popularity score runs from 0 to 100 and is driven mostly by how many
      recent plays a track gets. We call 70 or more a hit: roughly the top {fmtPct0(stats.recent_hit_share)} of tracks
      released 2015–2021. The main result still holds if a hit means 60 or 80 (see the check after the hit profile).</Why>.</p>
</header>

<!-- ================= RISING INSIGHTS ================= -->
<section id="genres" class="section">
  <p class="step"><span class="role">Rising insight</span> ① Where you compete</p>
  <h2>Pop, dance and hip-hop are crowded and loved. A few niche genres, like grunge and blues, punch above their size.</h2>
  <p class="body">
    Each circle is a genre. The further right, the more tracks compete in it; the higher, the more popular
    its typical track. Find your genre first: it changes what the rest of the story means for you, and your choice
    follows you through every chart below.
  </p>
  <div class="viz"><GenreBubbles data={data.genres} {allGenres} /></div>
  <p class="caption">Popularity: Spotify Tracks Dataset 2022 (duplicate uploads collapsed, popularity 0 removed). Crowdedness: 2015–2021
    tracks in the 600k dataset whose lead artist carries that genre tag. <Why term="{genresShown} genres shown" label="Why at least 20 tracks?">Crowdedness
      is counted from artists' genre tags. With fewer than 20 matching tracks, the count says more about how a few artists
      tag themselves than about the genre's size, so those genres are left out. The dashed lines are simply the medians.</Why>. Not shown: {genresUnmapped} mood
    labels with no matching artist tag (such as "sad" and "study"), genres with fewer than 20 matching tracks, and "latin",
    whose 2022 sample is mostly duplicate playlist uploads (see the data notes).</p>
</section>

<section id="sound" class="section">
  <p class="step"><span class="role">Rising insight</span> ② What hits sound like</p>
  <h2>Hits sound more danceable and less acoustic, but within a genre almost every gap disappears.</h2>
  <p class="body">
    Compared with low-popularity tracks, hits are far less instrumental. That is the biggest raw difference.
    Compare tracks only against their own genre and every gap shrinks below 0.04. The two that stay negative,
    acousticness and instrumentalness, both point to vocal-led songs. In other words, "the sound of a hit" is mostly the
    sound of popular genres; the one trait that crosses genres is a clear vocal.
  </p>
  <div class="viz"><HitFeatures data={data.hitFeatures} /></div>
  <p class="caption">Spotify Tracks Dataset 2022, excluding "latin". Hits: popularity ≥ 70. Low:
    <Why term="popularity 1–29" label="Why compare with popularity 1–29?">Popularity 0 means never played (or a duplicate upload), so it is
      left out. Comparing the top band (70+) with the bottom band (1–29) shows what separates them without the large
      middle diluting the difference.</Why>.</p>
</section>

<section id="vocals" class="section">
  <p class="step"><span class="role">Rising insight</span> ③ Vocals carry songs</p>
  <h2>Fully vocal tracks have a median popularity of {vocal["fully vocal"].median}. Instrumental tracks: {vocal.instrumental.median}.</h2>
  <p class="body">
    Spotify scores how likely a track is to have no vocals. Among recent releases, popularity falls off a cliff
    as tracks become more instrumental. If your track is instrumental, it competes in a much quieter part of the market,
    which is worth knowing before you judge its numbers.
  </p>
  <div class="viz"><VocalsBars data={data.vocals} /></div>
  <p class="caption">Spotify 600k tracks dataset, tracks released 2015–2021. Fully vocal = instrumentalness below 0.001;
    <Why term="instrumental = 0.9 or higher" label="Why these instrumentalness bands?">Spotify's instrumentalness is its confidence,
      from 0 to 1, that a track has no vocals; Spotify treats values above 0.5 as likely instrumental. We split the scale into
      five bands. "Vocal-led" in the hit profile means below 0.1 (the two green bands). Moving that cutoff to 0.01 or 0.5
      gives the same result.</Why>. Instrumental music has its own audiences (study and sleep playlists) that popularity scores may undercount.</p>
</section>

<!-- Context strip: the rules change over time -->
<section id="loudness" class="section context">
  <p class="step"><span class="role">Context</span> The rules change</p>
  <h2>The Loudness War: music got about {Math.round(loudGain)} dB louder, then stopped.</h2>
  <p class="body">
    Each bar is drawn like an audio waveform: the louder the median track from that period, the fatter the wave.
    From the 1950s to the 2000s, mastering got steadily louder. Since the 2000s it has stayed flat, so "louder" is no longer an edge.
    What made a hit in one era is not a rule for every era, which is why the rest of the story uses recent releases.
  </p>
  <div class="viz"><LoudnessWave data={data.loudness} /></div>
  <p class="caption">Median loudness (dB, closer to 0 = louder) of tracks released 1950–2021.
    Source: Spotify 600k tracks dataset, spoken-word removed (n = {fmtInt(loudN)} tracks from 1950 on). Centre line:
    <Why term="−16 dB" label="Why a −16 dB centre line?">Decibels have no natural zero, so a waveform needs a reference level.
      −16 dB is quieter than every decade's median, so every bar is visible, and the edge (−4 dB) is near the digital
      ceiling. It is a drawing choice, not a data cutoff: compare the bars with each other, not with the edge.</Why>.</p>
</section>

<section id="length" class="section">
  <p class="step"><span class="role">Rising insight</span> ④ Songs are shrinking</p>
  <h2>Songs lost about {lostSec} seconds since 2000, and <Why term="2½ to 3½ minutes" label="Why 2½ to 3½ minutes?">The
      bars use 30-second groups. 2:30–3:00 has the highest median popularity ({lenBin["2.5–3"]}). Its neighbours on both
      sides tie at {lenBin["2–2.5"]}, so 2:00–3:00 would be just as fair a window; we centred ours on the peak, 2:30–3:29.
      The exact edges don't matter much: the hit-profile result holds with 2:00–2:59 or 3:00–3:59 too (see the cutoff check).</Why> is the sweet spot.</h2>
  <p class="body">
    The median track peaked near four minutes around 2000 and was {fmtMinSec(byYear[lastYear])} by {lastYear}.
    Among recent releases, 2:30–3:00 has the highest median popularity ({lenBin["2.5–3"]}), with 2:00–2:30 and 3:00–3:30
    close behind ({lenBin["2–2.5"]} and {lenBin["3–3.5"]}). Popularity then drops steadily for longer songs and collapses
    under two minutes ({lenBin["<2"]}) and over six ({lenBin["6+"]}). The data shows <em>when</em> songs got shorter, not <em>why</em>;
    a common explanation is that streaming pays per play and listeners skip.
  </p>
  <div class="two-up">
    <div>
      <h3>Median song length by release year</h3>
      <div class="viz"><LengthLine data={data.length.by_year} /></div>
      <p class="hint">Hover or tap the line for any year.</p>
    </div>
    <div>
      <h3>Median popularity by song length (2015–2021)</h3>
      <div class="viz"><LengthBars data={data.length.by_length} /></div>
    </div>
  </div>
  <p class="caption">Source: Spotify 600k tracks dataset, 1960–2021. Right chart: n = {fmtInt(data.length.n_recent)} tracks released 2015–2021.</p>
</section>

<section id="explicit" class="section">
  <p class="step"><span class="role">Rising insight</span> ⑤ Explicit or clean?</p>
  <h2>Explicit tracks lead in {nExplicitAhead} of {data.explicit.length} genres, but not in every genre.</h2>
  <p class="body">
    Rock styles, indie and pop reward explicit tracks. Acoustic, garage and French music strongly favour clean ones,
    and in many genres it barely matters. There is no single rule; what matters is your genre's pattern.
  </p>
  <div class="viz"><ExplicitDumbbell data={data.explicit} /></div>
  <p class="caption">Spotify Tracks Dataset 2022. Genres with <Why term="at least 40" label="Why at least 40 of each?">A
      median from a handful of tracks swings a lot. Requiring 40 explicit and 40 clean tracks keeps one outlier from flipping
      a genre; it leaves {data.explicit.length} genres (the smallest group has {explicitMin} tracks).</Why> explicit and 40 clean tracks. Median popularity is used
    because the dataset has no stream counts.</p>
</section>

<section id="friday" class="section">
  <p class="step"><span class="role">Rising insight</span> ⑥ Friday is release day</p>
  <h2>Since 2016, about half of all tracks drop on a Friday, but not in every market.</h2>
  <p class="body">
    From 2005 to 2014, Friday got only {fmtPct0(min(friBefore, d => d.share))}–{fmtPct0(max(friBefore, d => d.share))} of releases,
    already above the <Why term="14%" label="Why 14%?">A week has 7 days. If releases were spread evenly,
      each day would get 1 in 7, about 14%.</Why> you would expect by chance.
    In July 2015 the industry moved to a global Friday release day, and from 2016 Friday's share has stayed at
    {fmtPct0(min(friAfter, d => d.share))}–{fmtPct0(max(friAfter, d => d.share))}. Friday releases also have the highest median
    popularity ({friDay.Fri}, against {min(otherDays, d => d.median)}–{max(otherDays, d => d.median)} for other days).
    But Asian-market genres mostly release on other days: only {fmtPct0(fg.find(d => d.genre === "k-pop")?.share ?? 0)} of
    k-pop and {fmtPct0(fg.find(d => d.genre === "j-pop")?.share ?? 0)} of j-pop tracks come out on a Friday.
  </p>
  <div class="viz"><FridayLine data={data.friday} /></div>
  <GenrePicker id="friday-select" options={fg.map(d => d.genre)} label="Your genre:"
               missing="fewer than 60 dated tracks in this genre" />
  <div class="two-up">
    <div>
      <h3>Median popularity by release day, 2016–2021</h3>
      <div class="viz"><FridayDays data={data.fridayExtras.weekday} /></div>
      <p class="caption">Caveat: major labels release on Fridays too, so the day is not the only reason Friday releases score higher.</p>
    </div>
    <div>
      <h3>Share of each genre's releases that land on a Friday</h3>
      <div class="viz"><FridayGenres data={fg} /></div>
      <p class="caption">{fmtInt(data.fridayExtras.n_tracks)} tracks found in both datasets (exact date from the 600k set,
        genre from the 2022 set), 2016–2021, genres with <Why term="at least 60 tracks" label="Why at least 60 tracks?">Only tracks
          found in both datasets have both a genre and an exact date, so some genres have very few. Below 60, one label's
          release schedule could decide the share.</Why>.</p>
    </div>
  </div>
  <p class="caption">Spotify 600k tracks dataset, tracks with a full release date. <Why term="January 1" label="Why leave out January 1?">Many back-catalogue uploads are stamped 1 January as a placeholder.
      1 January 2010 was a Friday, so keeping them would create a fake spike: 39% of 2010 releases on "Friday".</Why> dates are excluded because they are often placeholders.</p>
</section>

<!-- ================= AHA ================= -->
<section id="profile" class="section message">
  <p class="step"><span class="role">Aha moment</span> The hit profile</p>
  <h2>Hits share a profile: short, vocal-led and released on a Friday.</h2>
  <p class="body">You can't rewrite a finished song for an algorithm, and this page doesn't ask you to. The profile is a
    yardstick: knowing how close your song is tells you what to expect, not what to change. Scroll to see how the share
    of hits shifts with each trait.</p>
  <HitProfile data={hp} />
  <h3 class="robust-title">Do these results depend on our cutoffs?</h3>
  <p class="body">Every threshold on this page (a "hit" is popularity 70+, the 2:30–3:29 window, vocal-led below 0.1) is a choice.
    Move any of them and the staircase is recomputed from the data.</p>
  <RobustnessCheck data={hp.robustness} />
</section>

<!-- ================= SOLUTION ================= -->
<section id="checklist" class="section">
  <p class="step"><span class="role">Next step</span> Your turn</p>
  <h2>Where does your finished track stand?</h2>
  <p class="body">What the story found about recent hits:</p>
  <ul class="checklist">
    <li>Most are released on a <strong>Friday</strong>, except in markets that release on other days.</li>
    <li>Most are <strong>2½ to 3½ minutes</strong> long.</li>
    <li>Most are <strong>vocal-led</strong>.</li>
    <li>Whether they are <strong>explicit or clean</strong> depends on the genre.</li>
  </ul>
  <p class="body">Describe your song to see where it lands on the charts from this story, and what share of similar tracks became hits.</p>
  <CheckTrack length={data.length} vocals={data.vocals} fridayExtras={data.fridayExtras} explicit={data.explicit}
              hitProfile={data.hitProfile} genres={data.genres} />
  <p class="caveat">These are patterns across hundreds of thousands of tracks. They describe what to expect, not what will happen to any single song.</p>
</section>

<section id="notes" class="section compact">
  <p class="step">About the data</p>
  <details class="notes">
    <summary>How we cleaned the data, and what we left out</summary>
    <ul>
      <li><strong>Spotify 600k tracks dataset</strong> (1921–2021): {fmtInt(log.tracks_raw_rows)} tracks. We kept release years 1921–2021,
        lengths of 30 s–20 min and valid loudness and tempo ({fmtInt(log.tracks_after_validity_filters)} left), then removed spoken word
        (speechiness above 0.66, Spotify's own cut-off for audiobooks and podcasts), leaving {fmtInt(log.tracks_after_removing_spoken_word)}.</li>
      <li><strong>Release days</strong> only use tracks with a full release date. January 1 is excluded: it is a placeholder date for
        back-catalogue uploads, and 1 January 2010 was a Friday, which created a fake spike.</li>
      <li><strong>Spotify Tracks Dataset 2022</strong>: {fmtInt(log.g2022_raw_rows)} rows sampled at about 1,000 per genre, so its row counts
        can't show how crowded a genre is (we use the 600k set for that). The same song often appears several times as separate
        playlist uploads; we keep the most popular copy ({fmtInt(log.g2022_after_collapsing_duplicate_uploads)} rows left) and leave out
        popularity 0 (never played).</li>
      <li><strong>"latin"</strong> is left out of genre views. Most of its roughly 1,000 rows are duplicate playlist uploads or
        never played; only {latin.sample_rows} usable rows remain, with a median popularity of {latin.median_pop}, against
        {latino.median_pop} for "latino". That looks like a sampling artefact, not a real genre.</li>
      <li><strong>Genre crowdedness and the within-genre check</strong> match the 2022 genre labels to the lead artist's Spotify tags
        (for example "deep house" counts for house). Mood labels like "sad" or "study" have no matching tag and are left out.</li>
      <li><strong>Popularity</strong> is Spotify's 0–100 score, based mostly on recent plays. Neither dataset has stream counts. "Hit" means popularity ≥ 70.</li>
      <li>Everything here is an association across many tracks. None of it proves that a choice causes a hit.</li>
    </ul>
  </details>
</section>

<footer class="section footer">
  <p>By Duain Chhabra &amp; Amina Enkhbayar · CSC316, University of Toronto, Fall 2026.</p>
  <p>Data: Spotify Dataset 1921–2020, 600k+ Tracks (Kaggle, yamaerenay) · Spotify Tracks Dataset 2022 (Kaggle).
     Built with Svelte and D3 v7.</p>
</footer>

<Tooltip />
