<script>
  // Collapsed "how to read" note for the less familiar encodings (waveform, dumbbell, diverging
  // bars, log scale). Our audience has moderate visualization literacy (Milestone 2), so these
  // need a short explanation, but readers who get it at a glance can skip it.
  let { children, label = "How to read this chart" } = $props();
</script>

<details class="howto">
  <summary>{label}</summary>
  {@render children()}
</details>
