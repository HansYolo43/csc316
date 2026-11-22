// ⑤ Explicit vs Clean: dumbbell plot per genre (novel view #2).
// Hollow dot = clean median popularity, filled dot = explicit. Line colour shows which wins.
// Buttons switch between the biggest gaps and all genres; a dropdown highlights one genre.
class ExplicitDumbbell {
  constructor(selector, selectSel, data) {
    this.sel = selector;
    this.all = data.map(d => ({ ...d, gap: d.explicit - d.clean })).sort((a, b) => b.gap - a.gap);
    this.mode = "top";
    this.focus = null;
    this.W = 960; this.m = { top: 30, right: 40, bottom: 40, left: 120 };
    this.svg = d3.select(selector).append("svg");
    this.g = this.svg.append("g").attr("transform", `translate(${this.m.left},${this.m.top})`);
    this.xAxisG = this.g.append("g").attr("class", "axis");
    this.gridG = this.g.append("g").attr("class", "grid");

    const select = d3.select(selectSel);
    select.selectAll("option")
      .data(["(none)"].concat(this.all.map(d => d.genre).sort()))
      .join("option").attr("value", d => d).text(d => d);
    select.on("change", () => {
      const v = select.property("value");
      this.focus = v === "(none)" ? null : v;
      // a highlighted genre outside the top gaps forces the full list
      if (this.focus && this.mode === "top" && !this.rows().some(d => d.genre === this.focus)) {
        this.setMode("all");
        d3.selectAll("#explicit .toggle").classed("active", function () { return this.dataset.mode === "all"; });
      } else this.update();
    });
    this.update();
  }

  rows() {
    return this.mode === "top" ? this.all.slice(0, 8).concat(this.all.slice(-8)) : this.all;
  }

  setMode(mode) { this.mode = mode; this.update(); }

  update() {
    const data = this.rows(), m = this.m;
    const rowH = 22, h = data.length * rowH, w = this.W - m.left - m.right;
    this.svg.attr("viewBox", `0 0 ${this.W} ${h + m.top + m.bottom}`);

    const x = d3.scaleLinear().domain([0, 85]).range([0, w]);
    const y = d3.scaleBand().domain(data.map(d => d.genre)).range([0, h]).padding(0.4);
    this.xAxisG.attr("transform", `translate(0,${h})`).call(d3.axisBottom(x).ticks(8));
    this.gridG.attr("transform", `translate(0,${h})`).call(d3.axisBottom(x).ticks(8).tickSize(-h).tickFormat(""));

    const t = this.svg.transition().duration(600);
    const focus = this.focus;
    const op = d => !focus || d.genre === focus ? 1 : 0.18;

    const rows = this.g.selectAll(".drow").data(data, d => d.genre).join(
      enter => {
        const r = enter.append("g").attr("class", "drow").attr("opacity", 0)
          .attr("transform", d => `translate(0,${y(d.genre) + y.bandwidth() / 2})`);
        r.append("text").attr("class", "dlabel").attr("x", -10).attr("y", 4).attr("text-anchor", "end");
        r.append("line").attr("class", "dline").attr("stroke-width", 3);
        r.append("circle").attr("class", "dclean").attr("r", 5.5).attr("fill", "var(--bg)").attr("stroke", "var(--ink)").attr("stroke-width", 1.5);
        r.append("circle").attr("class", "dexp").attr("r", 5.5).attr("fill", "var(--ink)");
        r.append("rect").attr("class", "dhit").attr("x", -m.left).attr("y", -rowH / 2)
          .attr("width", this.W).attr("height", rowH).attr("fill", "transparent");
        return r;
      },
      update => update,
      exit => exit.transition(t).attr("opacity", 0).remove()
    );

    rows.transition(t).attr("opacity", op)
      .attr("transform", d => `translate(0,${y(d.genre) + y.bandwidth() / 2})`);
    rows.select(".dlabel").text(d => d.gap === 0 ? `${d.genre} (tie)` : d.genre).attr("font-weight", d => d.genre === focus ? 700 : 400);
    rows.select(".dline").attr("x1", d => x(d.clean)).attr("x2", d => x(d.explicit))
      .attr("stroke", d => d.gap >= 0 ? "var(--accent)" : "#f5b942").attr("stroke-opacity", 0.7);
    rows.select(".dclean").attr("cx", d => x(d.clean));
    rows.select(".dexp").attr("cx", d => x(d.explicit));
    rows.select(".dhit")
      .on("mouseover", (e, d) => Tooltip.show(
        `<strong>${d.genre}</strong><br>Explicit: ${d.explicit} (${d.n_explicit} tracks)<br>
         Clean: ${d.clean} (${d.n_clean} tracks)<br>
         ${d.gap >= 0 ? "Explicit" : "Clean"} ahead by ${Math.abs(d.gap).toFixed(1)}`, e))
      .on("mousemove", e => Tooltip.move(e))
      .on("mouseout", () => Tooltip.hide());

    // divider between "explicit ahead" and "clean ahead"
    this.g.selectAll(".divider").remove();
    const firstClean = data.find(d => d.gap < 0);
    if (firstClean) {
      const yy = y(firstClean.genre) - (y.step() * y.paddingInner()) / 2 - 2;
      this.g.append("line").attr("class", "divider annot-line").attr("x1", -m.left + 10).attr("x2", w)
        .attr("y1", yy).attr("y2", yy);
      this.g.append("text").attr("class", "divider annot").attr("x", w).attr("y", yy - 6)
        .attr("text-anchor", "end").attr("fill", "var(--accent)").text("▲ explicit ahead");
      this.g.append("text").attr("class", "divider annot").attr("x", w).attr("y", yy + 16)
        .attr("text-anchor", "end").text("▼ clean ahead");
    }
  }
}
