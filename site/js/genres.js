// ① Crowded vs Loved: bubble scatter of genres.
// x = how crowded (2015-2021 tracks in the 600k set, log), y = median popularity (2022 set),
// size = share of hits (popularity >= 70). A dropdown lets an artist find their own genre.
class GenreBubbles {
  constructor(selector, selectSel, data) {
    // genres with almost no matching artist tags can't be placed reliably
    this.data = data.filter(d => d.crowd_tracks_600k >= 20)
      .sort((a, b) => b.share_hits - a.share_hits); // big circles drawn first (underneath)
    this.sel = selector;
    this.selectSel = selectSel;
    this.init();
  }

  init() {
    const W = 960, H = 520, m = { top: 20, right: 30, bottom: 48, left: 54 };
    const w = W - m.left - m.right, h = H - m.top - m.bottom;
    const svg = d3.select(this.sel).append("svg").attr("viewBox", `0 0 ${W} ${H}`);
    const g = svg.append("g").attr("transform", `translate(${m.left},${m.top})`);
    const data = this.data;

    const x = d3.scaleLog().domain([15, d3.max(data, d => d.crowd_tracks_600k) * 1.4]).range([0, w]);
    const y = d3.scaleLinear().domain([0, 75]).range([h, 0]);
    const r = d3.scaleSqrt().domain([0, d3.max(data, d => d.share_hits)]).range([2, 26]);
    const xMed = d3.median(data, d => d.crowd_tracks_600k), yMed = d3.median(data, d => d.median_pop);

    g.append("g").attr("class", "grid").call(d3.axisLeft(y).ticks(5).tickSize(-w).tickFormat(""));
    g.append("g").attr("class", "axis").attr("transform", `translate(0,${h})`)
      .call(d3.axisBottom(x).ticks(6, "~s"));
    g.append("g").attr("class", "axis").call(d3.axisLeft(y).ticks(5));
    g.append("text").attr("class", "axis-title").attr("x", w / 2).attr("y", h + 40).attr("text-anchor", "middle")
      .text("how crowded: tracks released 2015–2021 (log scale) →");
    g.append("text").attr("class", "axis-title").attr("transform", "rotate(-90)")
      .attr("x", -h / 2).attr("y", -40).attr("text-anchor", "middle").text("median popularity →");

    // quadrant lines + labels
    g.append("line").attr("class", "annot-line").attr("x1", x(xMed)).attr("x2", x(xMed)).attr("y1", 0).attr("y2", h);
    g.append("line").attr("class", "annot-line").attr("x1", 0).attr("x2", w).attr("y1", y(yMed)).attr("y2", y(yMed));
    [["niche & loved", 8, 14, "start"], ["crowded & loved", w - 8, 14, "end"],
     ["niche & ignored", 8, h - 8, "start"], ["crowded & ignored", w - 8, h - 8, "end"]]
      .forEach(([t, tx, ty, a]) => g.append("text").attr("class", "annot").attr("x", tx).attr("y", ty)
        .attr("text-anchor", a).text(t));

    this.dots = g.selectAll(".bubble").data(data, d => d.track_genre).join("circle")
      .attr("class", "bubble")
      .attr("cx", d => x(d.crowd_tracks_600k)).attr("cy", d => y(d.median_pop))
      .attr("r", 0)
      .attr("fill", d => d.median_pop >= yMed ? "var(--accent)" : "#6b7280")
      .attr("fill-opacity", 0.35).attr("stroke", d => d.median_pop >= yMed ? "var(--accent)" : "#8a8f99")
      .on("mouseover", (e, d) => Tooltip.show(
        `<strong>${d.track_genre}</strong><br>Median popularity: ${d.median_pop}<br>
         Hits (popularity ≥ 70): ${d3.format(".0%")(d.share_hits)}<br>
         Tracks 2015–2021: ${d3.format(",")(d.crowd_tracks_600k)}` +
        (d.track_genre === "latin" ? "<br><em>Low value is likely a data artefact in the 2022 set</em>" : ""), e))
      .on("mousemove", e => Tooltip.move(e))
      .on("mouseout", () => Tooltip.hide());
    this.dots.transition().duration(800).delay((d, i) => i * 6).attr("r", d => r(d.share_hits));

    // labels for the most notable genres
    const named = new Set(["pop", "hip-hop", "dance", "rock", "house", "edm", "indie", "grunge",
                           "british", "piano", "metal", "k-pop", "country", "jazz"]);
    this.labels = g.selectAll(".blabel").data(data.filter(d => named.has(d.track_genre)), d => d.track_genre)
      .join("text").attr("class", "blabel")
      .attr("x", d => x(d.crowd_tracks_600k) + r(d.share_hits) + 3)
      .attr("y", d => y(d.median_pop) + 4).text(d => d.track_genre);

    // "find your genre" dropdown
    const select = d3.select(this.selectSel);
    select.selectAll("option").data(["(all genres)"].concat(data.map(d => d.track_genre).sort()))
      .join("option").attr("value", d => d).text(d => d);
    select.on("change", () => this.highlight(select.property("value"), g, x, y, r));
  }

  highlight(name, g, x, y, r) {
    const all = name === "(all genres)";
    this.dots.transition().duration(300)
      .attr("fill-opacity", d => all ? 0.35 : d.track_genre === name ? 0.9 : 0.08)
      .attr("stroke-opacity", d => all || d.track_genre === name ? 1 : 0.2);
    this.labels.attr("opacity", all ? 1 : 0.15);
    g.selectAll(".focus-label").remove();
    if (!all) {
      const d = this.data.find(v => v.track_genre === name);
      g.append("text").attr("class", "focus-label")
        .attr("x", x(d.crowd_tracks_600k)).attr("y", y(d.median_pop) - r(d.share_hits) - 8)
        .attr("text-anchor", "middle").text(`${name}: popularity ${d.median_pop}`);
    }
  }
}
