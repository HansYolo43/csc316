// Songs are shrinking: (a) median length by year (line), (b) median popularity by length (bars).
class LengthStory {
  constructor(lineSel, barSel, data) {
    this.byYear = data.by_year;
    this.byLength = data.by_length;
    d3.select("#length-n").text(d3.format(",")(data.n_recent));
    this.drawLine(lineSel);
    this.drawBars(barSel);
  }

  drawLine(sel) {
    const W = 480, H = 320, m = { top: 24, right: 18, bottom: 30, left: 46 };
    const w = W - m.left - m.right, h = H - m.top - m.bottom;
    const g = d3.select(sel).append("svg").attr("viewBox", `0 0 ${W} ${H}`)
      .append("g").attr("transform", `translate(${m.left},${m.top})`);
    const data = this.byYear;

    const x = d3.scaleLinear().domain(d3.extent(data, d => d.year)).range([0, w]);
    const y = d3.scaleLinear().domain([2.5, 4.25]).range([h, 0]);

    g.append("g").attr("class", "grid").call(d3.axisLeft(y).ticks(5).tickSize(-w).tickFormat(""));
    g.append("g").attr("class", "axis").attr("transform", `translate(0,${h})`)
      .call(d3.axisBottom(x).ticks(6).tickFormat(d3.format("d")));
    g.append("g").attr("class", "axis").call(d3.axisLeft(y).ticks(5).tickFormat(fmtMinSec));

    const line = d3.line().x(d => x(d.year)).y(d => y(d.median)).curve(d3.curveMonotoneX);
    const path = g.append("path").datum(data).attr("fill", "none")
      .attr("stroke", "var(--ink)").attr("stroke-width", 2).attr("d", line);
    const L = path.node().getTotalLength();
    path.attr("stroke-dasharray", `${L} ${L}`).attr("stroke-dashoffset", L)
      .transition().duration(1400).attr("stroke-dashoffset", 0);

    // annotate peak and latest
    const peak = data.reduce((a, b) => (b.median > a.median ? b : a));
    const last = data[data.length - 1];
    [[peak, `peak ${peak.year}: ${fmtMinSec(peak.median)}`, -10, "middle"],
     [last, `${last.year}: ${fmtMinSec(last.median)}`, 18, "end"]].forEach(([d, txt, dy, anchor]) => {
      g.append("circle").attr("cx", x(d.year)).attr("cy", y(d.median)).attr("r", 4).attr("fill", "var(--accent-2)");
      g.append("text").attr("class", "annot").attr("x", x(d.year)).attr("y", y(d.median) + dy)
        .attr("text-anchor", anchor).text(txt);
    });

    // hover: vertical rule + tooltip
    const rule = g.append("line").attr("y1", 0).attr("y2", h).attr("stroke", "#5b616e").attr("opacity", 0);
    const dot = g.append("circle").attr("r", 4).attr("fill", "var(--accent)").attr("opacity", 0);
    const bisect = d3.bisector(d => d.year).center;
    g.append("rect").attr("width", w).attr("height", h).attr("fill", "transparent")
      .on("mousemove", e => {
        const d = data[bisect(data, x.invert(d3.pointer(e)[0]))];
        rule.attr("x1", x(d.year)).attr("x2", x(d.year)).attr("opacity", 1);
        dot.attr("cx", x(d.year)).attr("cy", y(d.median)).attr("opacity", 1);
        Tooltip.show(`<strong>${d.year}</strong><br>Median length ${fmtMinSec(d.median)}<br>${d3.format(",")(d.n)} tracks`, e);
      })
      .on("mouseleave", () => { rule.attr("opacity", 0); dot.attr("opacity", 0); Tooltip.hide(); });
  }

  drawBars(sel) {
    const W = 480, H = 320, m = { top: 24, right: 10, bottom: 44, left: 40 };
    const w = W - m.left - m.right, h = H - m.top - m.bottom;
    const g = d3.select(sel).append("svg").attr("viewBox", `0 0 ${W} ${H}`)
      .append("g").attr("transform", `translate(${m.left},${m.top})`);
    const data = this.byLength;
    const sweet = new Set(["2.5–3", "3–3.5"]);

    const x = d3.scaleBand().domain(data.map(d => d.bin)).range([0, w]).padding(0.22);
    const y = d3.scaleLinear().domain([0, 60]).range([h, 0]);

    g.append("g").attr("class", "grid").call(d3.axisLeft(y).ticks(6).tickSize(-w).tickFormat(""));
    g.append("g").attr("class", "axis").attr("transform", `translate(0,${h})`).call(d3.axisBottom(x));
    g.append("text").attr("class", "axis").attr("x", w / 2).attr("y", h + 36)
      .attr("text-anchor", "middle").attr("fill", "var(--muted)").attr("font-size", 11).text("song length (minutes)");
    g.append("g").attr("class", "axis").call(d3.axisLeft(y).ticks(6));

    // sweet-spot band
    const x0 = x("2.5–3") - x.step() * x.paddingInner() / 2;
    g.append("rect").attr("x", x0).attr("y", 0).attr("width", x.step() * 2).attr("height", h)
      .attr("fill", "var(--accent)").attr("opacity", 0.07);
    g.append("text").attr("class", "annot").attr("x", x0 + x.step()).attr("y", -8)
      .attr("text-anchor", "middle").attr("fill", "var(--accent)").text("sweet spot");

    g.selectAll(".bar").data(data).join("rect").attr("class", "bar")
      .attr("x", d => x(d.bin)).attr("width", x.bandwidth())
      .attr("y", h).attr("height", 0)
      .attr("fill", d => sweet.has(d.bin) ? "var(--accent)" : "#5b616e")
      .on("mouseover", (e, d) => Tooltip.show(
        `<strong>${d.bin} min</strong><br>Median popularity ${d.median}<br>${d3.format(",")(d.n)} tracks`, e))
      .on("mousemove", e => Tooltip.move(e))
      .on("mouseout", () => Tooltip.hide())
      .transition().duration(800).delay((d, i) => i * 60)
      .attr("y", d => y(d.median)).attr("height", d => h - y(d.median));

    g.selectAll(".lbl").data(data).join("text").attr("class", "value-label")
      .attr("x", d => x(d.bin) + x.bandwidth() / 2).attr("y", d => y(d.median) - 5).text(d => d.median);
  }
}
