<script>
  // ③ Vocals carry songs: median popularity by how instrumental a track is (2015-2021).
  import { scaleBand, scaleLinear, axisBottom, axisLeft } from "d3";
  import { axis } from "../axis.js";
  import { growY } from "../transitions.js";
  import { tooltip } from "../tooltip.svelte.js";
  import { fmtInt } from "../format.js";

  let { data } = $props();

  const W = 960, H = 320, m = { top: 26, right: 20, bottom: 50, left: 46 };
  const w = W - m.left - m.right, h = H - m.top - m.bottom;
  let x = $derived(scaleBand().domain(data.map(d => d.band)).range([0, w]).padding(0.35));
  const y = scaleLinear().domain([0, 60]).range([h, 0]);
  const vocal = new Set(["fully vocal", "mostly vocal"]);
</script>

<svg viewBox="0 0 {W} {H}">
  <g transform="translate({m.left},{m.top})">
    <g class="grid" use:axis={{ axis: axisLeft(y).ticks(6).tickSize(-w).tickFormat(() => "") }} />
    <g class="axis" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x) }} />
    <g class="axis" use:axis={{ axis: axisLeft(y).ticks(6) }} />
    <text class="axis-title" x={w / 2} y={h + 42} text-anchor="middle">vocal ←  Spotify instrumentalness score  → instrumental</text>

    {#each data as d, i (d.band)}
      <rect
        x={x(d.band)} width={x.bandwidth()} y={y(d.median)} height={h - y(d.median)}
        fill={vocal.has(d.band) ? "var(--accent)" : "#5b616e"}
        in:growY|global={{ delay: i * 80, duration: 800 }}
        use:tooltip={{ title: d.band, lines: [`Median popularity ${d.median}`, `${fmtInt(d.n)} tracks`] }}
      />
      <text class="value-label" x={x(d.band) + x.bandwidth() / 2} y={y(d.median) - 6}>{d.median}</text>
    {/each}
  </g>
</svg>
