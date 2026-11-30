<script>
  // ⑤ Explicit vs Clean: dumbbell plot per genre (novel view #2).
  // Hollow dot = clean median popularity, filled dot = explicit. Line colour shows which wins.
  // "Biggest gaps" shows the 8 largest gaps each way, plus the page-wide selected genre if it
  // isn't among them, so a reader's own genre is never hidden.
  import { scaleLinear, scaleBand, axisBottom } from "d3";
  import { fade } from "svelte/transition";
  import Toggle from "../Toggle.svelte";
  import Legend from "../Legend.svelte";
  import GenrePicker from "../GenrePicker.svelte";
  import HowToRead from "../HowToRead.svelte";
  import { axis } from "../axis.js";
  import { tooltip } from "../tooltip.svelte.js";
  import { sel, setGenre } from "../selection.svelte.js";

  let { data } = $props();

  let all = $derived(data.map(d => ({ ...d, gap: d.explicit - d.clean })).sort((a, b) => b.gap - a.gap));
  let mode = $state("top");
  let rows = $derived(mode === "all" ? all
    : all.filter((d, i) => i < 8 || i >= all.length - 8 || d.genre === sel.genre));

  let cw = $state(0);
  let W = $derived(Math.max(360, cw || 960));
  const m = { top: 30, right: 40, bottom: 40, left: 120 }, rowH = 22;
  let w = $derived(W - m.left - m.right);
  let x = $derived(scaleLinear().domain([0, 85]).range([0, w]));
  let h = $derived(rows.length * rowH);
  let y = $derived(scaleBand().domain(rows.map(d => d.genre)).range([0, h]).padding(0.4));

  // divider between "explicit ahead" (and ties) and "clean ahead"
  let firstClean = $derived(rows.find(d => d.gap < 0));
  let divY = $derived(firstClean ? y(firstClean.genre) - (y.step() * y.paddingInner()) / 2 - 2 : null);
  const lineColor = d => (d.gap > 0 ? "var(--accent)" : d.gap < 0 ? "var(--neg)" : "var(--context)");
  let nAhead = $derived(all.filter(d => d.gap > 0).length);
  let nTie = $derived(all.filter(d => d.gap === 0).length);
  // only dim the other rows when the selected genre is actually in this chart
  let focusHere = $derived(all.some(d => d.genre === sel.genre));
</script>

<div class="controls">
  <Toggle bind:value={mode} options={[{ value: "top", label: "Biggest gaps" }, { value: "all", label: `All ${all.length} genres` }]} />
</div>
<GenrePicker id="explicit-select" options={all.map(d => d.genre)} label="Your genre:"
             missing="fewer than 40 explicit or 40 clean tracks, so no fair comparison" />
<Legend items={[
  { kind: "ring", color: "var(--ink)", label: "clean tracks" }, { kind: "dot", color: "var(--ink)", label: "explicit tracks" },
  { kind: "line", color: "var(--accent)", label: "explicit ahead" }, { kind: "line", color: "var(--neg)", label: "clean ahead" }
]} />

<div bind:clientWidth={cw}>
  <svg viewBox="0 0 {W} {h + m.top + m.bottom}" role="img"
       aria-label="Median popularity of clean versus explicit tracks for each genre: explicit is ahead in {nAhead} of {all.length} genres">
    <g transform="translate({m.left},{m.top})">
      <g class="axis" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(8) }} />
      <g class="grid" transform="translate(0,{h})" use:axis={{ axis: axisBottom(x).ticks(8).tickSize(-h).tickFormat(() => "") }} />
      <text class="axis-title" x={w / 2} y={h + 34} text-anchor="middle">median popularity (0–100)</text>

      {#each rows as d (d.genre)}
        <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
        <g
          class="drow"
          style:transform="translate(0px, {y(d.genre) + y.bandwidth() / 2}px)"
          style:opacity={!focusHere || d.genre === sel.genre ? 1 : 0.4}
          transition:fade|global={{ duration: 600 }}
          onclick={() => setGenre(d.genre === sel.genre ? null : d.genre)}
        >
          <text class="dlabel" x={-10} y={4} text-anchor="end" font-weight={d.genre === sel.genre ? 700 : 400}>
            {d.gap === 0 ? `${d.genre} (tie)` : d.genre}
          </text>
          <line x1={x(d.clean)} x2={x(d.explicit)} stroke-width="3" stroke={lineColor(d)} stroke-opacity="0.8" />
          <circle cx={x(d.clean)} r="5.5" fill="var(--bg)" stroke="var(--ink)" stroke-width="1.5" />
          <circle cx={x(d.explicit)} r="5.5" fill="var(--ink)" />
          <rect
            x={-m.left} y={-rowH / 2} width={W} height={rowH} fill="transparent"
            use:tooltip={{
              title: d.genre,
              lines: [`Explicit: ${d.explicit} (${d.n_explicit} tracks)`, `Clean: ${d.clean} (${d.n_clean} tracks)`,
                      d.gap === 0 ? "No difference" : `${d.gap > 0 ? "Explicit" : "Clean"} ahead by ${Math.abs(d.gap).toFixed(1)}`]
            }}
          />
        </g>
      {/each}

      {#if divY !== null}
        <line class="annot-line" x1={-m.left + 10} x2={w} y1={divY} y2={divY} />
        {#if W >= 600}
          <text class="annot" x={w} y={divY - 6} text-anchor="end">▲ explicit ahead or tied</text>
          <text class="annot" x={w} y={divY + 16} text-anchor="end">▼ clean ahead</text>
        {/if}
      {/if}
    </g>
  </svg>
</div>
<p class="hint">Hover or tap a row for the track counts; click one to follow that genre.</p>
<HowToRead>
  <ul>
    <li>Each row is one genre. The <strong>hollow</strong> dot is the median popularity of its clean tracks, the <strong>filled</strong> dot its explicit tracks.</li>
    <li>The line between them is the gap: long line = big difference, short line = it barely matters. Rows above the dashed divider have explicit ahead (filled dot to the right, green line); rows below have clean ahead (hollow dot to the right, blue line).</li>
    <li>Explicit is ahead in {nAhead} of {all.length} genres and tied in {nTie}. This is popularity, not streams: neither dataset has stream counts.</li>
  </ul>
</HowToRead>

<style>
  .drow { transition: transform 0.6s, opacity 0.6s; cursor: pointer; }
</style>
