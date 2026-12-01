<script>
  // ① Crowded vs Loved: bubble scatter of genres.
  // x = how crowded (2015-2021 tracks in the 600k set, log), y = median popularity (2022 set),
  // colour = share of hits (popularity >= 70), dark grey → bright green. Every dot is the same size so
  // overlapping genres stay readable (critique: big bubbles hid each other). Linked: the selected genre is page-wide.
  import { scaleLog, scaleLinear, scaleSequential, interpolateLab, max, median, axisBottom, axisLeft } from "d3";
  import HowToRead from "../HowToRead.svelte";
  import { axis } from "../axis.js";
  import { pop } from "../transitions.js";
  import { tooltip } from "../tooltip.svelte.js";
  import { sel, setGenre } from "../selection.svelte.js";
  import { fmtInt, fmtPct0 } from "../format.js";
  import GenrePicker from "../GenrePicker.svelte";

  /** @type {{ data: any[], minTracks?: number }} */
  let { data: raw, minTracks = 20, allGenres = [] } = $props();

  // Shown: genres whose crowdedness could be measured from artist tags (not mood labels like
  // "sad"), with enough tracks, and with a reliable popularity sample (not "latin").
  // Brightest (most hits) drawn last so they sit on top.
  let data = $derived(raw
    .filter(d => d.reliable && d.crowd_tracks_600k !== null && d.crowd_tracks_600k >= minTracks)
    .sort((a, b) => a.share_hits - b.share_hits));

  let cw = $state(0);
  let W = $derived(Math.max(400, cw || 960));
  const H = 520, m = { top: 20, right: 30, bottom: 48, left: 54 };
  let w = $derived(W - m.left - m.right);
  const h = H - m.top - m.bottom;

  let x = $derived(scaleLog().domain([15, max(data, d => d.crowd_tracks_600k) * 1.4]).range([0, w]));
  const y = scaleLinear().domain([0, 80]).range([h, 0]);
  const R = 7;
  const LOW = "#353a45", HIGH = "#1ed760";
  let hitMax = $derived(max(data, d => d.share_hits));
  // dark → bright: reads by lightness too, so it survives colour blindness and greyscale
  let color = $derived(scaleSequential(interpolateLab(LOW, HIGH)).domain([0, hitMax]));
  let xMed = $derived(median(data, d => d.crowd_tracks_600k));
  let yMed = $derived(median(data, d => d.median_pop));

  let quadrants = $derived([
    ["niche & loved", 8, 14, "start"], ["crowded & loved", w - 8, 14, "end"],
    ["niche & ignored", 8, h - 8, "start"], ["crowded & ignored", w - 8, h - 8, "end"]
  ]);
  const named = new Set(["pop", "hip-hop", "dance", "rock", "house", "edm", "indie", "trance",
                         "grunge", "psych-rock", "blues", "k-pop", "country", "metal"]);

  const namedNarrow = new Set(["pop", "hip-hop", "dance", "grunge", "blues", "trance"]);
  let focused = $derived(data.find(d => d.track_genre === sel.genre) ?? null);
</script>

<GenrePicker id="genre-select" options={data.map(d => d.track_genre)} others={allGenres} label="Find your genre:"
             missing="not on this map: its size can't be measured from artist tags (it appears in later charts)" />
<div class="ramp" aria-label="Colour shows share of hits, from 0% (dark) to {fmtPct0(hitMax)} (bright green)">
  <span>fewer hits</span>
  <span class="bar" style:background="linear-gradient(90deg, {LOW}, {HIGH})"></span>
  <span>more hits</span>
</div>

<div bind:clientWidth={cw}>
  <svg viewBox="0 0 {W} {H}" role="img" aria-label="Bubble chart of genres: how crowded against median popularity">
    <g transform="translate({m.left},{m.top})">
      <g class="grid" use:axis={{ axis: axisLeft(y).ticks(4).tickSize(-w).tickFormat(() => "") }} />
      <g class="axis" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(6, "~s") }} />
      <g class="axis" use:axis={{ axis: axisLeft(y).ticks(4) }} />
      <text class="axis-title" x={w / 2} y={h + 40} text-anchor="middle">{W < 640 ? "how crowded (tracks 2015–2021, log scale) →" : "how crowded: tracks released 2015–2021 (log scale: each step is 10× more) →"}</text>
      <text class="axis-title" transform="rotate(-90)" x={-h / 2} y={-40} text-anchor="middle">median popularity (0–100) →</text>

      <!-- quadrant lines at the medians -->
      <line class="annot-line" x1={x(xMed)} x2={x(xMed)} y1={0} y2={h} />
      <line class="annot-line" x1={0} x2={w} y1={y(yMed)} y2={y(yMed)} />
      {#each quadrants as [t, tx, ty, anchor] (t)}
        <text class="annot" x={tx} y={ty} text-anchor={anchor}>{t}</text>
      {/each}

      {#each data as d, i (d.track_genre)}
        <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
        <circle
          class="bubble"
          cx={x(d.crowd_tracks_600k)}
          cy={y(d.median_pop)}
          r={d === focused ? R + 3 : R}
          fill={color(d.share_hits)}
          stroke={d === focused ? "var(--ink)" : "var(--bg)"}
          stroke-width={d === focused ? 2 : 1.2}
          style:opacity={!focused || d === focused ? 1 : 0.15}
          in:pop|global={{ delay: i * 6, duration: 800 }}
          onclick={() => setGenre(d === focused ? null : d.track_genre)}
          use:tooltip={{
            title: d.track_genre,
            lines: [`Median popularity: ${d.median_pop}`, `Hits (popularity ≥ 70): ${fmtPct0(d.share_hits)}`,
                    `Tracks 2015–2021: ${fmtInt(d.crowd_tracks_600k)}`],
            note: "Click to follow this genre through the story"
          }}
        />
      {/each}

      {#each data.filter(d => (W < 640 ? namedNarrow : named).has(d.track_genre)) as d (d.track_genre)}
        <text class="blabel" x={x(d.crowd_tracks_600k) + R + 4} y={y(d.median_pop) + 4}
              opacity={focused ? 0.15 : 1}>{d.track_genre}</text>
      {/each}

      {#if focused}
        <text class="focus-label" x={x(focused.crowd_tracks_600k)} y={y(focused.median_pop) - R - 10}
              text-anchor={x(focused.crowd_tracks_600k) > w - 80 ? "end" : "middle"}>{focused.track_genre}: popularity {focused.median_pop}</text>
      {/if}
    </g>
  </svg>
</div>
<HowToRead>
  <ul>
    <li>Each dot is one genre. <strong>Right</strong> = more tracks competing in it, <strong>up</strong> = its typical track is more popular.</li>
    <li>The x-axis is a log scale: each labelled step is ten times as many tracks, so pop (about 32,000 tracks) and grunge (about 45) fit on one chart.</li>
    <li>The dashed lines are the medians, splitting genres into four corners. A <strong>brighter</strong> dot means a larger share of the genre's tracks are hits; dark dots have few.</li>
  </ul>
</HowToRead>

<style>
  .bubble { transition: opacity 0.3s, r 0.2s; cursor: pointer; }
  .ramp { display: flex; align-items: center; gap: .5rem; font-size: .8rem; color: var(--muted); margin: .3rem 0 .5rem; }
  .ramp .bar { width: 120px; height: 10px; border-radius: 5px; }
</style>
