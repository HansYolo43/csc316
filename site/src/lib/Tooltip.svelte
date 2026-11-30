<script>
  import { tip } from "./tooltip.svelte.js";

  const pad = 14;
  let width = $state(0);
  // flip to the left of the cursor near the right edge of the window
  let left = $derived(tip.x + pad + width > window.innerWidth ? tip.x - width - pad : tip.x + pad);
</script>

<div
  class="tooltip"
  role="status"
  aria-live="polite"
  bind:offsetWidth={width}
  style:opacity={tip.visible ? 1 : 0}
  style:left="{left}px"
  style:top="{tip.y + pad}px"
>
  {#if tip.title}<strong>{tip.title}</strong>{/if}
  {#each tip.lines as line, i (i)}<br />{line}{/each}
  {#if tip.note}<br /><em>{tip.note}</em>{/if}
</div>
