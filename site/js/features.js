// ② What hits sound like: diverging bars of (hit mean - low mean) per audio feature.
// A toggle switches between the raw difference and the genre-adjusted difference, so the
// reader watches most gaps shrink once genre is taken into account.
class HitFeatures {
  constructor(selector, data) {
    this.sel = selector;
    this.data = data.slice().sort((a, b) => a.raw - b.raw);
    this.mode = "raw";
    this.init();
  }

  init() {
    const W = 960, H = 340, m = { top: 26, right: 60, bottom: 40, left: 130 };
    this.w = W - m.left - m.right; this.h = H - m.top - m.bottom;
    const g = this.g = d3.select(this.sel).append("svg").attr("viewBox", `0 0 ${W} ${H}`)
      .append("g").attr("transform", `translate(${m.left},${m.top})`);

    this.x = d3.scaleLinear().domain([-0.22, 0.09]).range([0, this.w]);
    this.y = d3.scaleBand().domain(this.data.map(d => d.feature)).range([0, this.h]).padding(0.3);

    g.append("g").attr("class", "grid").attr("transform", `translate(0,${this.h})`)
      .call(d3.axisBottom(this.x).ticks(6).tickSize(-this.h).tickFormat(""));
    g.append("g").attr("class", "axis").attr("transform", `translate(0,${this.h})`)
      .call(d3.axisBottom(this.x).ticks(6).tickFormat(d3.format("+.2f")));
    g.append("g").attr("class", "axis").call(d3.axisLeft(this.y).tickSize(0)).select(".domain").remove();
    g.append("line").attr("x1", this.x(0)).attr("x2", this.x(0)).attr("y1", 0).attr("y2", this.h)
      .attr("stroke", "#9a9ca3");
    g.append("text").attr("class", "annot").attr("x", this.x(0) - 6).attr("y", -10).attr("text-anchor", "end")
      .text("← lower in hits");
    g.append("text").attr("class", "annot").attr("x", this.x(0) + 6).attr("y", -10).text("higher in hits →");
    g.append("text").attr("class", "axis-title").attr("x", this.w / 2).attr("y", this.h + 34)
      .attr("text-anchor", "middle")
      .text("average for hits (popularity ≥ 70) minus average for low-popularity tracks (1–29)");

    this.bars = g.selectAll(".fbar").data(this.data, d => d.feature).join("rect").attr("class", "fbar")
      .attr("y", d => this.y(d.feature)).attr("height", this.y.bandwidth())
      .attr("x", this.x(0)).attr("width", 0)
      .on("mouseover", (e, d) => Tooltip.show(
        `<strong>${d.feature}</strong><br>Raw difference: ${d3.format("+.3f")(d.raw)}<br>
         After adjusting for genre: ${d3.format("+.3f")(d.adjusted)}`, e))
      .on("mousemove", e => Tooltip.move(e))
      .on("mouseout", () => Tooltip.hide());
    this.vals = g.selectAll(".fval").data(this.data, d => d.feature).join("text")
      .attr("class", "value-label").attr("y", d => this.y(d.feature) + this.y.bandwidth() / 2 + 4);
    this.update();
  }

  setMode(mode) { this.mode = mode; this.update(); }

  update() {
    const k = this.mode, x = this.x;
    this.bars.transition().duration(700)
      .attr("x", d => x(Math.min(0, d[k]))).attr("width", d => Math.abs(x(d[k]) - x(0)))
      .attr("fill", d => d[k] >= 0 ? "var(--accent)" : "#f5b942");
    this.vals.transition().duration(700)
      .attr("x", d => d[k] >= 0 ? x(d[k]) + 22 : x(d[k]) - 22)
      .tween("text", function (d) {
        const node = this, i = d3.interpolate(+node.dataset.v || 0, d[k]);
        node.dataset.v = d[k];
        return t => { node.textContent = d3.format("+.3f")(i(t)); };
      });
  }
}
