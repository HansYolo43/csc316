<script>
  /**
   * Inline legend. Swatches are drawn the same way as the marks they explain (Lab 6 feedback:
   * a key whose swatches don't match the marks can't be decoded).
   * item.kind: "dot" | "ring" | "bar" | "line" | "dash" | "size"
   * @type {{ items: { kind: string, color?: string, label: string, opacity?: number, r?: number }[] }}
   */
  let { items } = $props();
</script>

<div class="legend" role="list" aria-label="Legend">
  {#each items as it (it.label)}
    <span class="item" role="listitem">
      <svg width={it.kind === "size" ? (it.r ?? 6) * 2 + 2 : it.kind === "line" || it.kind === "dash" ? 22 : 14}
           height={it.kind === "size" ? (it.r ?? 6) * 2 + 2 : 14} aria-hidden="true">
        {#if it.kind === "dot"}
          <circle cx="7" cy="7" r="5" fill={it.color} opacity={it.opacity ?? 1} />
        {:else if it.kind === "ring"}
          <circle cx="7" cy="7" r="4.5" fill="var(--bg)" stroke={it.color} stroke-width="1.5" />
        {:else if it.kind === "bar"}
          <rect x="1" y="1" width="12" height="12" rx="2" fill={it.color} opacity={it.opacity ?? 1} />
        {:else if it.kind === "line"}
          <line x1="0" x2="22" y1="7" y2="7" stroke={it.color} stroke-width="3" />
        {:else if it.kind === "dash"}
          <line x1="0" x2="22" y1="7" y2="7" stroke={it.color} stroke-width="1.5" stroke-dasharray="3 3" />
        {:else if it.kind === "size"}
          {@const r = it.r ?? 6}
          <circle cx={r + 1} cy={r + 1} {r} fill={it.color ?? "var(--context)"} fill-opacity="0.35" stroke={it.color ?? "var(--context)"} />
        {/if}
      </svg>
      {it.label}
    </span>
  {/each}
</div>
