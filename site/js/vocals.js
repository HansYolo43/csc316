// ③ Vocals carry songs: median popularity by how instrumental a track is (2015-2021).
class VocalsBars {
  constructor(selector, data) {
    const W = 960, H = 320, m = { top: 26, right: 20, bottom: 50, left: 46 };
    const w = W - m.left - m.right, h = H - m.top - m.bottom;
    const g = d3.select(selector).append("svg").attr("viewBox", `0 0 ${W} ${H}`)
      .append("g").attr("transform", `translate(${m.left},${m.top})`);

    const x = d3.scaleBand().domain(data.map(d => d.band)).range([0, w]).padding(0.35);
    const y = d3.scaleLinear().domain([0, 60]).range([h, 0]);
    const vocal = new Set(["fully vocal", "mostly vocal"]);

    g.append("g").attr("class", "grid").call(d3.axisLeft(y).ticks(6).tickSize(-w).tickFormat(""));
    g.append("g").attr("class", "axis").attr("transform", `translate(0,${h})`).call(d3.axisBottom(x));
    g.append("g").attr("class", "axis").call(d3.axisLeft(y).ticks(6));
    g.append("text").attr("class", "axis-title").attr("x", w / 2).attr("y", h + 42).attr("text-anchor", "middle")
      .text("vocal ←  Spotify instrumentalness score  → instrumental");

    g.selectAll(".vbar").data(data).join("rect").attr("class", "vbar")
      .attr("x", d => x(d.band)).attr("width", x.bandwidth()).attr("y", h).attr("height", 0)
      .attr("fill", d => vocal.has(d.band) ? "var(--accent)" : "#5b616e")
      .on("mouseover", (e, d) => Tooltip.show(
        `<strong>${d.band}</strong><br>Median popularity ${d.median}<br>${d3.format(",")(d.n)} tracks`, e))
      .on("mousemove", e => Tooltip.move(e))
      .on("mouseout", () => Tooltip.hide())
      .transition().duration(800).delay((d, i) => i * 80)
      .attr("y", d => y(d.median)).attr("height", d => h - y(d.median));

    g.selectAll(".vlab").data(data).join("text").attr("class", "value-label")
      .attr("x", d => x(d.band) + x.bandwidth() / 2).attr("y", d => y(d.median) - 6).text(d => d.median);
  }
}
