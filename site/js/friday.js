// ⑥ Friday is release day: share of tracks released on a Friday, 2005-2021,
// against the 1-in-7 (14%) you'd expect if release days were random.
class FridayLine {
  constructor(selector, data) {
    const W = 960, H = 340, m = { top: 30, right: 30, bottom: 34, left: 50 };
    const w = W - m.left - m.right, h = H - m.top - m.bottom;
    const g = d3.select(selector).append("svg").attr("viewBox", `0 0 ${W} ${H}`)
      .append("g").attr("transform", `translate(${m.left},${m.top})`);

    const x = d3.scaleLinear().domain(d3.extent(data, d => d.year)).range([0, w]);
    const y = d3.scaleLinear().domain([0, 0.65]).range([h, 0]);

    g.append("g").attr("class", "grid").call(d3.axisLeft(y).ticks(6).tickSize(-w).tickFormat(""));
    g.append("g").attr("class", "axis").attr("transform", `translate(0,${h})`)
      .call(d3.axisBottom(x).ticks(9).tickFormat(d3.format("d")));
    g.append("g").attr("class", "axis").call(d3.axisLeft(y).ticks(6).tickFormat(d3.format(".0%")));

    // chance line
    g.append("line").attr("class", "annot-line").attr("x1", 0).attr("x2", w)
      .attr("y1", y(1 / 7)).attr("y2", y(1 / 7));
    g.append("text").attr("class", "annot").attr("x", w).attr("y", y(1 / 7) - 6).attr("text-anchor", "end")
      .text("14%: what you'd expect if every day were equal");

    // July 2015: the music industry moved to a global Friday release day
    g.append("line").attr("x1", x(2015)).attr("x2", x(2015)).attr("y1", 0).attr("y2", h)
      .attr("stroke", "#5b616e").attr("stroke-dasharray", "2 4");
    g.append("text").attr("class", "annot").attr("x", x(2015) + 6).attr("y", 12)
      .text("2015: global \"New Music Friday\"");

    const area = d3.area().x(d => x(d.year)).y0(h).y1(d => y(d.share)).curve(d3.curveMonotoneX);
    const line = d3.line().x(d => x(d.year)).y(d => y(d.share)).curve(d3.curveMonotoneX);
    g.append("path").datum(data).attr("fill", "var(--accent)").attr("opacity", 0.08).attr("d", area);
    const path = g.append("path").datum(data).attr("fill", "none").attr("stroke", "var(--accent)")
      .attr("stroke-width", 2.5).attr("d", line);
    const L = path.node().getTotalLength();
    path.attr("stroke-dasharray", `${L} ${L}`).attr("stroke-dashoffset", L)
      .transition().duration(1400).attr("stroke-dashoffset", 0);

    g.selectAll(".fdot").data(data).join("circle").attr("class", "fdot")
      .attr("cx", d => x(d.year)).attr("cy", d => y(d.share)).attr("r", 4)
      .attr("fill", "var(--bg)").attr("stroke", "var(--accent)").attr("stroke-width", 2)
      .on("mouseover", (e, d) => Tooltip.show(
        `<strong>${d.year}</strong><br>${d3.format(".0%")(d.share)} released on a Friday<br>${d3.format(",")(d.n)} dated tracks`, e))
      .on("mousemove", e => Tooltip.move(e))
      .on("mouseout", () => Tooltip.hide());

    const last = data[data.length - 1];
    g.append("text").attr("class", "value-label").attr("x", x(last.year)).attr("y", y(last.share) - 12)
      .text(d3.format(".0%")(last.share));
  }
}
