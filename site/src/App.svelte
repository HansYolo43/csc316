<script>
  // The story page, following the data-storytelling arc (lecture 07, Dykes):
  // Hook → Side A: what gets popular ①–⑥ (+ a loudness side note) → the mainstream formula → Side B: how niche is your taste?
  // Framing (after critique): audience is music enthusiasts who love finding niche songs. Side A explains what
  // mainstream songs have in common; Side B lets readers test how niche their own taste is. Text is kept short:
  // the charts carry the numbers, and methods live in the dotted "Why" notes and the data notes.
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
  import NicheSearch from "./lib/charts/NicheSearch.svelte";
  import SongGraph from "./lib/charts/SongGraph.svelte";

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
    ["hook", "Start"], ["genres", "Genres"], ["sound", "Sound"], ["vocals", "Vocals"],
    ["loudness", "Loudness"], ["length", "Length"], ["explicit", "Explicit"], ["friday", "Friday"],
    ["checklist", "How niche are you?"], ["profile", "The formula"], ["notes", "Data notes"]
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
  <span class="brand">What Makes a Song Mainstream?</span>
  {#each nav as [id, label] (id)}<a href="#{id}" class:current={current === id} aria-current={current === id ? "location" : undefined}>{label}</a>{/each}
</nav>

<!-- ================= HOOK ================= -->
<header id="hook" class="section hero">
  <p class="kicker">A data story about what gets heard</p>
  <h1>What Makes a Song Mainstream?</h1>
  <p class="subtitle">And how far from it is your taste?</p>
  <p class="lede">
    Only the green dots below became hits: about <strong>7 in 100</strong> songs.
  </p>
  <div class="viz"><HookWall sample={data.hook.sample} /></div>
  <p class="hint">Each dot is a real song. Hover anything on this page for details.</p>
  <p class="caption">{fmtInt(nSample)} tracks <Why term="drawn at random" label="Why 1,500 tracks?">All {fmtInt(stats.n_recent)} tracks would be too many dots to read, so we draw
      {fmtInt(nSample)} at random: about as many as fit legibly. The draw is fixed (same seed every time), so the numbers on
      this page don't change. The sample is representative: {fmtPct1(nHits / nSample)} of it are hits, against
      {fmtPct1(stats.recent_hit_share)} of all {fmtInt(stats.n_recent)} tracks.</Why> from 2015–2021. A hit means a
    <Why term="popularity of 70+" label="Why popularity 70?">Spotify's popularity score runs from 0 to 100 and is driven mostly by how many
      recent plays a track gets. We call 70 or more a hit: roughly the top {fmtPct0(stats.recent_hit_share)} of tracks
      released 2015–2021. The main result still holds if a hit means 60 or 80 (see the check after the formula).</Why>.
    <span class="dotted">Dotted</span> words explain themselves.</p>
  <p class="lede after">But those few songs get almost all the attention: the top 1% of artists hold
    <strong>{fmtPct0(stats.top1pct_follower_share)}</strong> of all followers, while the median artist has
    <strong>{fmtInt(stats.median_followers)}</strong>.</p>
  <p class="next">So what do the rare 7 have in common?</p>
</header>

<!-- ================= SIDE A: WHAT GETS POPULAR ================= -->
<section id="genres" class="section">
  <p class="step">01 · Who wins?</p>
  <h2>Pop, dance and hip-hop are crowded and loved. Grunge and blues punch above their size.</h2>
  <p class="body">Most niche genres quietly get ignored. Pick yours: it follows you through the story.</p>
  <div class="viz"><GenreBubbles data={data.genres} {allGenres} /></div>
  <p class="caption">Spotify Tracks Dataset 2022 and 600k dataset. <Why term="{genresShown} genres shown" label="Why at least 20 tracks?">Crowdedness
      is counted from artists' genre tags. With fewer than 20 matching tracks, the count says more about how a few artists
      tag themselves than about the genre's size, so those genres are left out. The dashed lines are simply the medians.</Why>; mood
    labels like "sad" and the "latin" sample are left out (see the data notes).</p>
  <p class="next">But is it the genre, or the sound?</p>
</section>

<section id="sound" class="section">
  <p class="step">02 · Do hits sound different?</p>
  <h2>The "sound of a hit" is mostly the sound of popular genres.</h2>
  <p class="body">Now switch to <strong>Within the same genre</strong> and watch the gaps vanish. What's left points to one thing: a voice.</p>
  <div class="viz"><HitFeatures data={data.hitFeatures} /></div>
  <p class="caption">Spotify Tracks Dataset 2022, excluding "latin". Scores are
    <Why term="Spotify's audio features" label="Where do these scores come from?">We don't make them. Spotify's own audio
      analysis computes them from each track's audio, and they ship with the dataset. Each runs from 0 to 1:
      <strong>danceability</strong> (steady tempo and beat), <strong>energy</strong> (intensity: loud, fast, dense),
      <strong>valence</strong> (how happy it sounds), <strong>acousticness</strong> (confidence it's acoustic),
      <strong>speechiness</strong> (how much spoken word) and <strong>instrumentalness</strong> (confidence there are no
      vocals; "ooh"/"aah" counts as instrumental, rap counts as vocal). Spotify doesn't publish how they're calculated, so
      treat them as Spotify's estimate. Each bar is simply the average score of hits minus the average of low-popularity
      tracks.
      <span class="src">Source: <a href="https://developer.spotify.com/documentation/web-api/reference/get-audio-features" target="_blank" rel="noopener">Spotify's audio-feature definitions</a>
        · data: <a href="https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset" target="_blank" rel="noopener">Spotify Tracks Dataset (Kaggle)</a></span></Why>. Hits: popularity ≥ 70. Low:
    <Why term="popularity 1–29" label="Why compare with popularity 1–29?">Popularity 0 means never played (or a duplicate upload), so it is
      left out. Comparing the top band (70+) with the bottom band (1–29) shows what separates them without the large
      middle diluting the difference.</Why>.</p>
  <p class="next">So how much does a voice matter?</p>
</section>

<section id="vocals" class="section">
  <p class="step">03 · Sing or lose</p>
  <h2>Songs with vocals get heard. Instrumentals mostly don't.</h2>
  <div class="big-compare" aria-label="Median popularity: fully vocal {vocal['fully vocal'].median}, instrumental {vocal.instrumental.median}">
    <div><span class="big win">{vocal["fully vocal"].median}</span><span class="what">🎤 fully vocal</span></div>
    <span class="vs">vs</span>
    <div><span class="big lose">{vocal.instrumental.median}</span><span class="what">🎹 instrumental</span></div>
    <p class="unit">median popularity, 0–100</p>
  </div>
  <div class="viz"><VocalsBars data={data.vocals} /></div>
  <p class="caption">Spotify 600k tracks dataset, 2015–2021. Fully vocal = instrumentalness below 0.001;
    <Why term="instrumental = 0.9 or higher" label="Why these instrumentalness bands?">Spotify's instrumentalness is its confidence,
      from 0 to 1, that a track has no vocals; Spotify treats values above 0.5 as likely instrumental. We split the scale into
      five bands. "Vocal-led" in the formula means below 0.1 (the two green bands). Moving that cutoff to 0.01 or 0.5
      gives the same result.</Why>. Study and sleep playlists may be undercounted.</p>
  <p class="next">What else do popular songs share?</p>
</section>

<!-- side note: the rules change over time -->
<section id="loudness" class="section context">
  <p class="step">Side note · Louder used to win</p>
  <h2>Songs got about {Math.round(loudGain)} dB louder… then stopped.</h2>
  <p class="body">Fatter wave = louder. Since the 2000s, louder is no longer an edge.</p>
  <div class="viz"><LoudnessWave data={data.loudness} /></div>
  <p class="caption">Median loudness of tracks released 1950–2021 (closer to 0 dB = louder). Spotify 600k dataset, spoken word removed,
    n = {fmtInt(loudN)}. Centre line:
    <Why term="−16 dB" label="Why a −16 dB centre line?">Decibels have no natural zero, so a waveform needs a reference level.
      −16 dB is quieter than every decade's median, so every bar is visible, and the edge (−4 dB) is near the digital
      ceiling. It is a drawing choice, not a data cutoff: compare the bars with each other, not with the edge.</Why>.</p>
  <p class="next">Length kept changing, though.</p>
</section>

<section id="length" class="section">
  <p class="step">04 · Shorter wins</p>
  <h2>Songs lost {lostSec} seconds since 2000, and <Why term="2½ to 3½ minutes" label="Why 2½ to 3½ minutes?">The
      bars use 30-second groups. 2:30–3:00 has the highest median popularity ({lenBin["2.5–3"]}). Its neighbours on both
      sides tie at {lenBin["2–2.5"]}, so 2:00–3:00 would be just as fair a window; we centred ours on the peak, 2:30–3:29.
      The exact edges don't matter much: the formula holds with 2:00–2:59 or 3:00–3:59 too (see the cutoff check).</Why> is the sweet spot.</h2>
  <div class="two-up">
    <div>
      <h3>Median song length by release year</h3>
      <div class="viz"><LengthLine data={data.length.by_year} /></div>
    </div>
    <div>
      <h3>Median popularity by song length (2015–2021)</h3>
      <div class="viz"><LengthBars data={data.length.by_length} /></div>
    </div>
  </div>
  <p class="caption">Spotify 600k tracks dataset, 1960–2021. Right chart: n = {fmtInt(data.length.n_recent)} tracks released 2015–2021.
    The data shows when songs got shorter, not why.</p>
  <p class="next">Does what's in the lyrics matter?</p>
</section>

<section id="explicit" class="section">
  <p class="step">05 · It depends who's listening</p>
  <h2>Explicit leads in {nExplicitAhead} of {data.explicit.length} genres. There's no universal rule.</h2>
  <div class="viz"><ExplicitDumbbell data={data.explicit} /></div>
  <p class="caption">Spotify Tracks Dataset 2022. Genres with <Why term="at least 40" label="Why at least 40 of each?">A
      median from a handful of tracks swings a lot. Requiring 40 explicit and 40 clean tracks keeps one outlier from flipping
      a genre; it leaves {data.explicit.length} genres (the smallest group has {explicitMin} tracks).</Why> explicit and 40 clean tracks.</p>
  <p class="next">And does it matter when a song comes out?</p>
</section>

<section id="friday" class="section">
  <p class="step">06 · Release day matters</p>
  <h2>Since 2015, about half of all songs drop on a Friday, and they score highest. Unless it's k-pop or j-pop.</h2>
  <div class="viz"><FridayLine data={data.friday} /></div>
  <GenrePicker id="friday-select" options={fg.map(d => d.genre)} label="Your genre:"
               missing="fewer than 60 dated tracks in this genre" />
  <div class="two-up">
    <div>
      <h3>Median popularity by release day, 2016–2021</h3>
      <div class="viz"><FridayDays data={data.fridayExtras.weekday} /></div>
    </div>
    <div>
      <h3>Share of each genre's releases that land on a Friday</h3>
      <div class="viz"><FridayGenres data={fg} /></div>
    </div>
  </div>
  <p class="caption">Spotify 600k dataset, tracks with a full release date (<Why term="January 1 excluded" label="Why leave out January 1?">Many back-catalogue uploads are stamped 1 January as a placeholder.
      1 January 2010 was a Friday, so keeping them would create a fake spike: 39% of 2010 releases on "Friday".</Why>).
    Genre chart: {fmtInt(data.fridayExtras.n_tracks)} tracks found in both datasets, genres with <Why term="at least 60 tracks" label="Why at least 60 tracks?">Only tracks
      found in both datasets have both a genre and an exact date, so some genres have very few. Below 60, one label's
      release schedule could decide the share.</Why>. Major labels release on Fridays too, so the day isn't the only reason.</p>
  <p class="next">So how close is your taste to all this?</p>
</section>

<!-- ================= SIDE B: YOUR TURN ================= -->
<section id="checklist" class="section">
  <p class="step">07 · Your turn</p>
  <h2>So… how niche is your taste?</h2>
  <p class="body">Search an artist you love. Then find songs that sound like them, but fewer people know.</p>
  <NicheSearch />
  <SongGraph />
  <p class="next">Now, put the whole story together…</p>
</section>

<!-- ================= THE FORMULA ================= -->
<section id="profile" class="section message">
  <p class="step">08 · The mainstream formula</p>
  <h2>So that's what makes a song mainstream: short, sung, released on a Friday.</h2>
  <p class="body">Scroll to stack the three traits.</p>
  <HitProfile data={hp} />
  <details class="notes robust">
    <summary>Do these results depend on our cutoffs? Try changing them.</summary>
    <RobustnessCheck data={hp.robustness} />
  </details>
  <details class="notes maker">
    <summary>Making music yourself? See how your own track compares to the formula.</summary>
    <CheckTrack length={data.length} vocals={data.vocals} fridayExtras={data.fridayExtras} explicit={data.explicit}
                hitProfile={data.hitProfile} genres={data.genres} />
  </details>
  <p class="caveat">These are patterns across hundreds of thousands of songs, not rules for any single one.</p>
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
  <p>Data: <a href="https://www.kaggle.com/datasets/yamaerenay/spotify-dataset-19212020-600k-tracks" target="_blank" rel="noopener">Spotify Dataset 1921–2020, 600k+ Tracks</a> (Kaggle, yamaerenay) ·
     <a href="https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset" target="_blank" rel="noopener">Spotify Tracks Dataset 2022</a> (Kaggle) ·
     <a href="https://developer.spotify.com/documentation/web-api/reference/get-audio-features" target="_blank" rel="noopener">Spotify audio-feature definitions</a>.
     Built with Svelte and D3 v7.</p>
</footer>

<Tooltip />
