<script>
  // Small bar strip for "Check your track": the same data as a chart in the story, with the
  // reader's own choice outlined and labelled "you".
  import { scaleBand, scaleLinear } from "d3";

  /** @type {{ data: { label: string, value: number }[], mark: string | null, good: Set<string>, max?: number, label: string }} */
  let { data, mark, good, max = 60, label } = $props();

  const W = 300, H = 92, m = { top: 16, bottom: 18 };
  let x = $derived(scaleBand().domain(data.map(d => d.label)).range([0, W]).padding(0.18));
  let y = $derived(scaleLinear().domain([0, max]).range([H - m.bottom, m.top]));
</script>

<svg viewBox="0 0 {W} {H}" role="img" aria-label={label}>
  {#each data as d (d.label)}
    {@const isMe = d.label === mark}
    <rect x={x(d.label)} width={x.bandwidth()} y={y(d.value)} height={y(0) - y(d.value)} rx="1.5"
          fill={good.has(d.label) ? "var(--accent)" : "var(--context)"} opacity={isMe || !mark ? 1 : 0.45}
          stroke={isMe ? "var(--ink)" : "none"} stroke-width="2" />
    <text x={x(d.label) + x.bandwidth() / 2} y={H - 5} text-anchor="middle" class="tick" class:me={isMe}>{d.label}</text>
    {#if isMe}
      <text x={x(d.label) + x.bandwidth() / 2} y={y(d.value) - 4} text-anchor="middle" class="you">you · {d.value}</text>
    {/if}
  {/each}
</svg>

<style>
  svg { width: 100%; height: auto; display: block; overflow: visible; }
  .tick { fill: var(--muted); font-size: 8.5px; }
  .tick.me { fill: var(--ink); font-weight: 700; }
  .you { fill: var(--ink); font-size: 10px; font-weight: 700; }
</style>
