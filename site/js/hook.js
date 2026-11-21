// Hook: "wall of dots" - each dot is a real track, hits light up.
class HookWall {
  constructor(selector, data) {
    this.sel = selector;
    this.stats = data.stats;
    this.tracks = d3.shuffle(data.sample.slice());
    this.init();
  }

  init() {
    const s = this.stats;
    d3.select("#stat-artists").text(d3.format(",")(s.n_artists));
    d3.select("#stat-top1").text(d3.format(".0%")(s.top1pct_follower_share));
    d3.select("#stat-median").text(`${d3.format(",")(s.median_followers)} followers`);

    const cols = 60, r = 4.2, gap = 15;
    const rows = Math.ceil(this.tracks.length / cols);
    const W = cols * gap, H = rows * gap;
    const svg = d3.select(this.sel).append("svg").attr("viewBox", `0 0 ${W} ${H}`);

    const hits = this.tracks.filter(d => d.hit).length;
    d3.select("#hook-share").text(
      `Only ${hits} of ${this.tracks.length} (${d3.format(".1%")(hits / this.tracks.length)}) are hits.`);

    svg.selectAll("circle").data(this.tracks).join("circle")
      .attr("cx", (d, i) => (i % cols) * gap + gap / 2)
      .attr("cy", (d, i) => Math.floor(i / cols) * gap + gap / 2)
      .attr("r", r)
      .attr("fill", d => d.hit ? "var(--accent)" : "#3a3f4a")
      .attr("opacity", 0)
      .on("mouseover", (e, d) => Tooltip.show(
        `<strong>${d.name}</strong><br>${d.year} · ${fmtMinSec(d.duration_min)} · popularity ${d.popularity}`, e))
      .on("mousemove", e => Tooltip.move(e))
      .on("mouseout", () => Tooltip.hide())
      .transition().delay((d, i) => i * 0.8).duration(300)
      .attr("opacity", d => d.hit ? 1 : 0.8);
  }
}
