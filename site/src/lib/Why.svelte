<script>
  // "Why this number?" — the threshold itself becomes the trigger: a dotted underline (the usual
  // "definition" cue) on the term, e.g. <Why term="popularity of 70 or more" label="Why 70?">…</Why>.
  // Critique: unexplained "magic values". Uses the native popover API, so it is keyboard
  // accessible and closes on Esc or a click outside. Positioned next to the term when it opens.
  let { term, children, label = "Why this number?" } = $props();

  const id = `why-${Math.random().toString(36).slice(2, 9)}`;
  let btn, pop;

  function place(e) {
    if (e.newState !== "open") return;
    const b = btn.getBoundingClientRect(), w = Math.min(320, window.innerWidth - 24);
    pop.style.width = `${w}px`;
    pop.style.left = `${Math.max(12, Math.min(b.left + b.width / 2 - w / 2, window.innerWidth - w - 12))}px`;
    const below = b.bottom + 8, h = pop.offsetHeight;
    pop.style.top = `${below + h > window.innerHeight - 8 ? Math.max(8, b.top - h - 8) : below}px`;
  }
</script>

<!-- no whitespace around the button: surrounding punctuation must sit right against the term -->
<button bind:this={btn} type="button" class="term" popovertarget={id} title={label}>{term}</button><span bind:this={pop} {id} popover="auto" class="why-pop" role="note" ontoggle={place}>
  <span class="why-title">{label}</span>
  {@render children()}
</span>

<style>
  .term {
    display: inline; padding: 0; margin: 0; border: none; background: none;
    font: inherit; color: inherit; letter-spacing: inherit; text-transform: inherit; text-align: inherit;
    text-decoration: underline dotted var(--accent-2); text-decoration-thickness: 1.5px; text-underline-offset: 0.22em;
    cursor: help;
  }
  .term:hover, .term:focus-visible { color: var(--accent-2); outline: none; text-decoration-style: solid; }
  .why-pop {
    position: fixed; inset: auto; margin: 0; display: none;
    background: #f4f2ee; color: #111; border: none; border-radius: 8px; padding: 0.7rem 0.85rem;
    font: 400 0.82rem/1.45 var(--font); text-transform: none; letter-spacing: normal; text-align: left;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.5);
  }
  .why-pop:popover-open { display: block; }
  .why-title { display: block; font-weight: 700; margin-bottom: 0.25rem; }
  .why-pop :global(strong) { color: #111; }
  /* dark text on the light box: links in the page's green would be unreadable here */
  .why-pop :global(.src) { display: block; margin-top: 0.45rem; font-size: 0.75rem; color: #444; }
  .why-pop :global(a) { color: #0b6b34; text-decoration: underline; }
</style>
