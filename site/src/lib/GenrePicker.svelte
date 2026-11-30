<script>
  // Genre dropdown bound to the page-wide selection. Each chart passes the genres it can show;
  // if the selected genre isn't one of them, say so instead of silently showing nothing.
  import { sel, setGenre, clearGenre } from "./selection.svelte.js";

  // `others`: genres the page knows about that this chart can't show; listed separately so readers
  // can still pick their genre here and get told why it is missing (think-aloud: "chill" was absent).
  let { id, options, others = [], label = "Your genre:", missing = "not in this chart" } = $props();

  let sorted = $derived([...options].sort());
  let rest = $derived(others.filter(o => !options.includes(o)).sort());
  let absent = $derived(sel.genre !== null && !options.includes(sel.genre));
</script>

<div class="controls">
  <label for={id}>{label}</label>
  <select {id} class="select" value={sel.genre ?? ""} onchange={e => setGenre(e.currentTarget.value)}>
    <option value="">(none)</option>
    {#if absent && !rest.includes(sel.genre)}<option value={sel.genre}>{sel.genre}</option>{/if}
    {#each sorted as o (o)}<option value={o}>{o}</option>{/each}
    {#if rest.length}
      <optgroup label="Not in this chart">
        {#each rest as o (o)}<option value={o}>{o}</option>{/each}
      </optgroup>
    {/if}
  </select>
  <button type="button" class="toggle" disabled={!sel.genre} onclick={clearGenre}>Clear</button>
  <span class="status" aria-live="polite">
    {#if absent}{sel.genre}: <em>{missing}</em>
    {:else if sel.genre}<em>Highlighting</em> {sel.genre} <em>in every chart · Esc clears</em>{/if}
  </span>
</div>
