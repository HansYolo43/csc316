<script>
  /** Pill buttons that pick one mode: <Toggle options={[{ value, label }]} bind:value /> */
  let { options, value = $bindable() } = $props();
</script>

{#each options as o (o.value)}
  <button
    type="button"
    class="toggle"
    class:active={value === o.value}
    aria-pressed={value === o.value}
    onclick={() => (value = o.value)}>{o.label}</button>
{/each}
