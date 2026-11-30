<script>
  // Scrollytelling: a sticky graphic beside a column of text steps (Lab 5 pattern).
  // `step` is the only state, written only here when a step crosses the middle of the viewport;
  // the graphic derives everything from it. IntersectionObserver is what Scrollama uses under
  // the hood, so no extra dependency is needed.
  import { onMount } from "svelte";

  let { step = $bindable(0), graphic, children } = $props();
  let root;

  onMount(() => {
    // observe the text cards themselves, so a step changes when its card comes into view
    const els = [...root.querySelectorAll(".scrolly-steps > .scrolly-step > div")];
    // desktop: a card is current while it covers the middle line. Phones: the graphic fills the
    // top half, so the trigger line sits lower, where the cards appear.
    const narrow = window.matchMedia("(max-width: 760px)").matches;
    const io = new IntersectionObserver(
      entries => {
        for (const e of entries) if (e.isIntersecting) step = els.indexOf(e.target);
      },
      { rootMargin: narrow ? "-72% 0px -27% 0px" : "-50% 0px -50% 0px" }
    );
    els.forEach(el => io.observe(el));
    return () => io.disconnect();
  });
</script>

<div class="scrolly" bind:this={root}>
  <div class="scrolly-graphic">{@render graphic()}</div>
  <div class="scrolly-steps">{@render children()}</div>
</div>

<style>
  .scrolly { display: grid; grid-template-columns: 1.35fr 1fr; gap: 2.5rem; margin-top: 1.5rem; }
  .scrolly-graphic {
    position: sticky; top: 3.5rem; align-self: start;
    min-height: 60vh; display: flex; flex-direction: column; justify-content: flex-start; padding-top: 2vh;
  }
  .scrolly-steps { padding: 4vh 0 30vh; }
  .scrolly-steps :global(.scrolly-step) {
    min-height: 55vh; display: flex; flex-direction: column; justify-content: center;
    opacity: 0.3; transition: opacity 0.3s;
  }
  .scrolly-steps :global(.scrolly-step.active) { opacity: 1; }
  .scrolly-steps :global(.scrolly-step > div) {
    background: var(--panel); border: 1px solid var(--faint); border-radius: 10px; padding: 1rem 1.2rem;
  }

  /* Lab 5 evaluation: on narrow screens the side-by-side layout fails. Stack instead: the graphic
     sticks to the top half and the text cards scroll over the bottom half. */
  @media (max-width: 760px) {
    .scrolly { grid-template-columns: 1fr; gap: 0; }
    .scrolly-graphic { top: 2.8rem; height: 55vh; z-index: 0; background: var(--bg); }
    .scrolly-steps { position: relative; z-index: 1; padding: 0 0 20vh; margin-top: -40vh; }
    /* one card per screen, sitting below the graphic, so a leaving card never covers the grids */
    .scrolly-steps :global(.scrolly-step) { min-height: 95vh; justify-content: flex-end; padding-bottom: 4vh; }
    /* cards slide over the graphic here, so they must stay opaque (no fade) */
    .scrolly-steps :global(.scrolly-step) { opacity: 1; }
    .scrolly-steps :global(.scrolly-step > div) { box-shadow: 0 -8px 24px rgba(0, 0, 0, 0.5); }
  }
</style>
