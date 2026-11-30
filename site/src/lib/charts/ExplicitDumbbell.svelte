<script>
  // ⑤ Explicit vs Clean: dumbbell plot per genre (novel view #2).
  // Hollow dot = clean median popularity, filled dot = explicit. Line colour shows which wins.
  // Buttons switch between the biggest gaps and all genres; a dropdown highlights one genre.
  import { scaleLinear, scaleBand, axisBottom } from "d3";
  import { fade } from "svelte/transition";
  import Toggle from "../Toggle.svelte";
  import { axis } from "../axis.js";
  import { tooltip } from "../tooltip.svelte.js";

  let { data } = $props();

  const NONE = "(none)";
  let all = $derived(data.map(d => ({ ...d, gap: d.explicit - d.clean })).sort((a, b) => b.gap - a.gap));
  let top = $derived(all.slice(0, 8).concat(all.slice(-8)));
  let options = $derived([NONE, ...all.map(d => d.genre).sort()]);

  let mode = $state("top");
  let focus = $state(NONE);

  // a highlighted genre outside the biggest gaps forces the full list
  function onfocus() {
    if (focus !== NONE && mode === "top" && !top.some(d => d.genre === focus)) mode = "all";
  }

  const W = 960, m = { top: 30, right: 40, bottom: 40, left: 120 }, rowH = 22;
  const w = W - m.left - m.right;
  const x = scaleLinear().domain([0, 85]).range([0, w]);

  let rows = $derived(mode === "top" ? top : all);
  let h = $derived(rows.length * rowH);
  let y = $derived(scaleBand().domain(rows.map(d => d.genre)).range([0, h]).padding(0.4));
  let rowY = $derived(d => y(d.genre) + y.bandwidth() / 2);

  // divider between "explicit ahead" and "clean ahead"
  let firstClean = $derived(rows.find(d => d.gap < 0));
  let divY = $derived(firstClean ? y(firstClean.genre) - (y.step() * y.paddingInner()) / 2 - 2 : null);
</script>

<div class="controls">
  <Toggle bind:value={mode} options={[{ value: "top", label: "Biggest gaps" }, { value: "all", label: "All 55 genres" }]} />
  <label for="explicit-select" style="margin-left:1rem">Highlight:</label>
  <select id="explicit-select" class="select" bind:value={focus} onchange={onfocus}>
    {#each options as o (o)}<option value={o}>{o}</option>{/each}
  </select>
</div>

<svg viewBox="0 0 {W} {h + m.top + m.bottom}">
  <g transform="translate({m.left},{m.top})">
    <g class="axis" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(8) }} />
    <g class="grid" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(8).tickSize(-h).tickFormat(() => "") }} />

    {#each rows as d (d.genre)}
      <g
        class="drow"
        style:transform="translate(0px, {rowY(d)}px)"
        style:opacity={focus === NONE || d.genre === focus ? 1 : 0.18}
        transition:fade|global={{ duration: 600 }}
      >
        <text class="dlabel" x={-10} y={4} text-anchor="end" font-weight={d.genre === focus ? 700 : 400}>
          {d.gap === 0 ? `${d.genre} (tie)` : d.genre}
        </text>
        <line x1={x(d.clean)} x2={x(d.explicit)} stroke-width="3"
              stroke={d.gap >= 0 ? "var(--accent)" : "#f5b942"} stroke-opacity="0.7" />
        <circle cx={x(d.clean)} r="5.5" fill="var(--bg)" stroke="var(--ink)" stroke-width="1.5" />
        <circle cx={x(d.explicit)} r="5.5" fill="var(--ink)" />
        <rect
          x={-m.left} y={-rowH / 2} width={W} height={rowH} fill="transparent"
          use:tooltip={{
            title: d.genre,
            lines: [`Explicit: ${d.explicit} (${d.n_explicit} tracks)`, `Clean: ${d.clean} (${d.n_clean} tracks)`,
                    `${d.gap >= 0 ? "Explicit" : "Clean"} ahead by ${Math.abs(d.gap).toFixed(1)}`]
          }}
        />
      </g>
    {/each}

    {#if divY !== null}
      <line class="annot-line" x1={-m.left + 10} x2={w} y1={divY} y2={divY} />
      <text class="annot" x={w} y={divY - 6} text-anchor="end" fill="var(--accent)">▲ explicit ahead</text>
      <text class="annot" x={w} y={divY + 16} text-anchor="end">▼ clean ahead</text>
    {/if}
  </g>
</svg>

<style>
  .drow { transition: transform 0.6s, opacity 0.6s; }
</style>
