<script>
  // The story page: hook → rising insights → main message → solution (Milestone 6 storyboard).
  import { sum } from "d3";
  import * as data from "./lib/data.js";
  import { fmtInt, fmtPct0, fmtPct1 } from "./lib/format.js";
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

  const nav = [
    ["hook", "Hook"], ["genres", "Genres"], ["sound", "Sound"], ["vocals", "Vocals"],
    ["loudness", "Loudness"], ["length", "Length"], ["explicit", "Explicit"], ["friday", "Friday"],
    ["profile", "Hit profile"], ["checklist", "Checklist"]
  ];

  const stats = data.hook.stats;
  const nSample = data.hook.sample.length;
  const nHits = data.hook.sample.filter(d => d.hit).length;
  const loudN = sum(data.loudness.decades, d => d.n);
</script>

<nav class="topnav">
  <span class="brand">Drop It Right</span>
  {#each nav as [id, label] (id)}<a href="#{id}">{label}</a>{/each}
</nav>

<!-- ================= HOOK ================= -->
<header id="hook" class="section hero">
  <p class="kicker">CSC316 · Prototype V1 · Duain Chhabra &amp; Amina Enkhbayar</p>
  <h1>You just finished a song.<br />When should you drop it, and how long should it be?</h1>
  <p class="lede">
    Streaming is a winner-takes-most game. Of {fmtInt(stats.n_artists)} artists on Spotify,
    the top 1% hold <strong>{fmtPct0(stats.top1pct_follower_share)}</strong> of all followers, while the median artist has
    just <strong>{fmtInt(stats.median_followers)} followers</strong>. Independent artists can't buy a major label's
    marketing budget, but some choices are free.
  </p>
  <div class="viz"><HookWall sample={data.hook.sample} /></div>
  <p class="caption">Each dot is one real track released 2015–2021 (random sample of 1,500).
    Lit dots have popularity ≥ 70. Only {nHits} of {nSample} ({fmtPct1(nHits / nSample)}) are hits.</p>
</header>

<!-- ================= RISING INSIGHTS ================= -->
<section id="genres" class="section">
  <p class="step">① The genre landscape</p>
  <h2>Pop, dance and hip-hop are crowded and loved. A few niche genres punch above their size.</h2>
  <p class="body">
    Each circle is a genre. The further right, the more tracks compete in it; the higher, the more popular
    its typical track. Bigger circles have a larger share of hits. Green genres are above the median popularity.
    Pick your genre to see where it sits.
  </p>
  <div class="viz"><GenreBubbles data={data.genres} /></div>
  <p class="caption">Popularity: Spotify Tracks Dataset 2022 (tracks with popularity 0 removed). Crowdedness: 2015–2021 tracks in the
    600k dataset whose artist carries that genre tag. Genres with fewer than 20 matching tracks are not shown.</p>
</section>

<section id="sound" class="section">
  <p class="step">② What hits sound like</p>
  <h2>Hits lean more danceable and less acoustic, but genre explains most of the gap.</h2>
  <p class="body">
    Comparing hits with low-popularity tracks, the biggest raw difference is instrumentalness: hits have far less of it.
    Switch to <em>genre-adjusted</em> to compare each track only against its own genre, and watch most gaps shrink.
    Choose your genre first, then match its sound. One rule survives the adjustment: hits are less instrumental.
  </p>
  <div class="viz"><HitFeatures data={data.hitFeatures} /></div>
  <p class="caption">Spotify Tracks Dataset 2022. Hits: popularity ≥ 70. Low: popularity 1–29. Audio features range from 0 to 1.</p>
</section>

<section id="vocals" class="section">
  <p class="step">③ Vocals carry songs</p>
  <h2>Tracks with vocals have a median popularity of 49. Instrumental tracks: 6.</h2>
  <p class="body">
    Spotify scores how likely a track is to have no vocals. Among recent releases, popularity falls off a cliff
    as tracks become more instrumental. If you produce beats, featuring a vocalist is one of the biggest levers you have.
  </p>
  <div class="viz"><VocalsBars data={data.vocals} /></div>
  <p class="caption">Spotify 600k tracks dataset, tracks released 2015–2021. Fully vocal = instrumentalness below 0.001;
    instrumental = 0.9 or higher.</p>
</section>

<!-- Context strip: Loudness War (novel view) -->
<section id="loudness" class="section context">
  <p class="step">Context: the rules change</p>
  <h2>The Loudness War: music got about 7 dB louder, then stopped.</h2>
  <p class="body">
    Each bar is drawn like an audio waveform: the louder the median track from that period,
    the fatter the wave. From the 1950s to the 2000s, mastering got steadily louder.
    Since the 2000s it has plateaued, so "louder" is no longer an edge.
  </p>
  <div class="viz"><LoudnessWave data={data.loudness} /></div>
  <p class="caption">Median loudness (dB, closer to 0 = louder) of tracks released 1950–2021.
    Source: Spotify 600k tracks dataset, spoken-word removed (n = {fmtInt(loudN)} tracks from 1950 on).</p>
</section>

<section id="length" class="section">
  <p class="step">④ Songs are shrinking</p>
  <h2>Songs lost about 45 seconds since 2000, and 2.5–3.5 minutes is the sweet spot.</h2>
  <p class="body">
    The median track peaked near four minutes around 2000. Streaming pays per play, and
    listeners skip, so songs have been getting shorter. Among recent releases, tracks between
    2.5 and 3.5 minutes have the highest median popularity. Hover over the line or bars for exact values.
  </p>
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
  <p class="caption">Source: Spotify 600k tracks dataset, 1960–2021. Right chart: n = {fmtInt(data.length.n_recent)} tracks released 2015–2021.</p>
</section>

<section id="explicit" class="section">
  <p class="step">⑤ Explicit or clean?</p>
  <h2>Explicit tracks win in 37 of 55 genres, but not in every genre.</h2>
  <p class="body">
    Each row is a genre. The hollow dot is the median popularity of its clean tracks; the filled dot, its explicit tracks.
    Green lines mean explicit is ahead, amber lines mean clean is ahead. Rock styles and indie reward explicit tracks;
    reggae, acoustic and French music strongly favour clean ones. Follow your genre's norm.
  </p>
  <div class="viz"><ExplicitDumbbell data={data.explicit} /></div>
  <p class="caption">Spotify Tracks Dataset 2022. Genres with at least 40 explicit and 40 clean tracks. Median popularity is used
    because the dataset has no stream counts.</p>
</section>

<section id="friday" class="section">
  <p class="step">⑥ Friday is release day</p>
  <h2>Since 2016, about half of all tracks drop on a Friday.</h2>
  <p class="body">
    Before 2015, Friday got only about one release in five. Then the industry agreed on a global release day, and
    playlists like New Music Friday refresh on it. Releasing on a Friday puts your track in front of editors and
    listeners when they are looking for new music.
  </p>
  <div class="viz"><FridayLine data={data.friday} /></div>
  <p class="caption">Spotify 600k tracks dataset, tracks with a full release date. January 1 dates are excluded because they are
    often placeholders.</p>
</section>

<!-- ================= MAIN MESSAGE ================= -->
<section id="profile" class="section message">
  <p class="step">Main message</p>
  <h2>Streaming has rewritten what a hit looks like: shorter, vocal-led songs released on a Friday.</h2>
  <p class="body">These are choices an independent artist can make for free, unlike a major label's marketing budget.</p>
  <div class="placeholder">
    <strong>Visualization placeholder: Hit profile</strong>
    One combined view that pulls the highlighted bars from ③, ④ and ⑥ together.
  </div>
</section>

<!-- ================= SOLUTION ================= -->
<section id="checklist" class="section">
  <p class="step">What to do</p>
  <h2>Your release checklist</h2>
  <ul class="checklist">
    <li>Release on a <strong>Friday</strong>, unless your genre's market releases on other days.</li>
    <li>Aim for <strong>2.5–3.5 minutes</strong>.</li>
    <li>Lead with <strong>vocals</strong>.</li>
    <li>Follow your <strong>genre's explicit norm</strong>.</li>
  </ul>
  <div class="placeholder">
    <strong>Interactive placeholder: "Check your track"</strong>
    Artist enters length, release day, genre and explicit flag; the page shows where the track sits on each chart.
  </div>
  <p class="caveat">These are patterns across hundreds of thousands of tracks, not guarantees for any single song.</p>
</section>

<footer class="section footer">
  <p>Data: Spotify Dataset 1921–2020, 600k+ Tracks (Kaggle, yamaerenay) · Spotify Tracks Dataset 2022 (Kaggle).
     Built with Svelte and D3 v7. CSC316, University of Toronto, Fall 2026.</p>
</footer>

<Tooltip />
