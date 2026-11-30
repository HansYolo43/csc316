<script>
  // ① Crowded vs Loved: bubble scatter of genres.
  // x = how crowded (2015-2021 tracks in the 600k set, log), y = median popularity (2022 set),
  // size = share of hits (popularity >= 70). A dropdown lets an artist find their own genre.
  import { scaleLog, scaleLinear, scaleSqrt, max, median, axisBottom, axisLeft } from "d3";
  import { axis } from "../axis.js";
  import { pop } from "../transitions.js";
  import { tooltip } from "../tooltip.svelte.js";
  import { fmtInt, fmtPct0 } from "../format.js";

  let { data: raw } = $props();

  const ALL = "(all genres)";
  let focus = $state(ALL);

  // genres with almost no matching artist tags can't be placed reliably;
  // big circles are drawn first so small ones stay on top
  let data = $derived(raw.filter(d => d.crowd_tracks_600k >= 20).sort((a, b) => b.share_hits - a.share_hits));
  let options = $derived([ALL, ...data.map(d => d.track_genre).sort()]);

  const W = 960, H = 520, m = { top: 20, right: 30, bottom: 48, left: 54 };
  const w = W - m.left - m.right, h = H - m.top - m.bottom;

  const y = scaleLinear().domain([0, 75]).range([h, 0]);
  let x = $derived(scaleLog().domain([15, max(data, d => d.crowd_tracks_600k) * 1.4]).range([0, w]));
  let r = $derived(scaleSqrt().domain([0, max(data, d => d.share_hits)]).range([2, 26]));
  let xMed = $derived(median(data, d => d.crowd_tracks_600k));
  let yMed = $derived(median(data, d => d.median_pop));

  const quadrants = [
    ["niche & loved", 8, 14, "start"], ["crowded & loved", w - 8, 14, "end"],
    ["niche & ignored", 8, h - 8, "start"], ["crowded & ignored", w - 8, h - 8, "end"]
  ];
  const named = new Set(["pop", "hip-hop", "dance", "rock", "house", "edm", "indie", "grunge",
                         "british", "piano", "metal", "k-pop", "country", "jazz"]);

  let all = $derived(focus === ALL);
  let focused = $derived(all ? null : data.find(d => d.track_genre === focus));
  const loved = d => d.median_pop >= yMed;
</script>

<div class="controls">
  <label for="genre-select">Find your genre:</label>
  <select id="genre-select" class="select" bind:value={focus}>
    {#each options as o (o)}<option value={o}>{o}</option>{/each}
  </select>
</div>

<svg viewBox="0 0 {W} {H}">
  <g transform="translate({m.left},{m.top})">
    <g class="grid" use:axis={{ axis: axisLeft(y).ticks(5).tickSize(-w).tickFormat(() => "") }} />
    <g class="axis" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(6, "~s") }} />
    <g class="axis" use:axis={{ axis: axisLeft(y).ticks(5) }} />
    <text class="axis-title" x={w / 2} y={h + 40} text-anchor="middle">how crowded: tracks released 2015–2021 (log scale) →</text>
    <text class="axis-title" transform="rotate(-90)" x={-h / 2} y={-40} text-anchor="middle">median popularity →</text>

    <!-- quadrant lines at the medians -->
    <line class="annot-line" x1={x(xMed)} x2={x(xMed)} y1={0} y2={h} />
    <line class="annot-line" x1={0} x2={w} y1={y(yMed)} y2={y(yMed)} />
    {#each quadrants as [t, tx, ty, anchor] (t)}
      <text class="annot" x={tx} y={ty} text-anchor={anchor}>{t}</text>
    {/each}

    {#each data as d, i (d.track_genre)}
      <circle
        class="bubble"
        cx={x(d.crowd_tracks_600k)}
        cy={y(d.median_pop)}
        r={r(d.share_hits)}
        fill={loved(d) ? "var(--accent)" : "#6b7280"}
        stroke={loved(d) ? "var(--accent)" : "#8a8f99"}
        style:fill-opacity={all ? 0.35 : d === focused ? 0.9 : 0.08}
        style:stroke-opacity={all || d === focused ? 1 : 0.2}
        in:pop|global={{ delay: i * 6, duration: 800 }}
        use:tooltip={{
          title: d.track_genre,
          lines: [`Median popularity: ${d.median_pop}`, `Hits (popularity ≥ 70): ${fmtPct0(d.share_hits)}`,
                  `Tracks 2015–2021: ${fmtInt(d.crowd_tracks_600k)}`],
          note: d.track_genre === "latin" ? "Low value is likely a data artefact in the 2022 set" : ""
        }}
      />
    {/each}

    <!-- labels for the most notable genres -->
    {#each data.filter(d => named.has(d.track_genre)) as d (d.track_genre)}
      <text class="blabel" x={x(d.crowd_tracks_600k) + r(d.share_hits) + 3} y={y(d.median_pop) + 4}
            opacity={all ? 1 : 0.15}>{d.track_genre}</text>
    {/each}

    {#if focused}
      <text class="focus-label" x={x(focused.crowd_tracks_600k)} y={y(focused.median_pop) - r(focused.share_hits) - 8}
            text-anchor="middle">{focused.track_genre}: popularity {focused.median_pop}</text>
    {/if}
  </g>
</svg>

<style>
  .bubble { transition: fill-opacity 0.3s, stroke-opacity 0.3s; }
</style>
