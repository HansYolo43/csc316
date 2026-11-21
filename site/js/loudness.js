// Novel view: "The Loudness War" as an audio waveform.
// Each bar is mirrored around a centre line, so louder periods look like a "fatter" signal.
// Inner bar = median loudness; faint outer envelope = 75th percentile (the loudest quarter of tracks).
class LoudnessWave {
  constructor(selector, data) {
    this.sel = selector;
    this.decades = data.decades;
    this.years = data.years;
    this.mode = "decades";
    this.init();
  }

  init() {
    const m = this.margin = { top: 46, right: 20, bottom: 34, left: 52 };
    this.W = 960; this.H = 380;
    this.w = this.W - m.left - m.right;
    this.h = this.H - m.top - m.bottom;

    const svg = d3.select(this.sel).append("svg").attr("viewBox", `0 0 ${this.W} ${this.H}`);
    this.g = svg.append("g").attr("transform", `translate(${m.left},${m.top})`);

    // dB is a relative scale with no natural zero; -16 dB is used as the "silence" reference
    // so the centre line = -16 dB and the edges = -4 dB (close to 0 dBFS, the digital ceiling).
    this.floor = -16; this.ceil = -4;
    this.amp = d3.scaleLinear().domain([this.floor, this.ceil]).range([0, this.h / 2]).clamp(true);
    this.color = d3.scaleSequential()
      .domain([-13.5, -6.5])
      .interpolator(d3.interpolateRgb("#4b5263", "#f5b942"))
      .clamp(true);

    this.mid = this.h / 2;

    // y-axis: dB values on the top half (bottom is the mirror image)
    const yTop = d3.scaleLinear().domain([this.floor, this.ceil]).range([this.mid, 0]);
    this.g.append("g").attr("class", "axis")
      .call(d3.axisLeft(yTop).ticks(4).tickFormat(d => `${d} dB`));
    this.g.append("g").attr("class", "grid")
      .call(d3.axisLeft(yTop).ticks(4).tickSize(-this.w).tickFormat(""));
    this.g.append("line").attr("x1", 0).attr("x2", this.w)
      .attr("y1", this.mid).attr("y2", this.mid).attr("stroke", "#5b616e");

    this.xAxisG = this.g.append("g").attr("class", "axis")
      .attr("transform", `translate(0,${this.h})`);
    this.envG = this.g.append("g");
    this.barG = this.g.append("g");
    this.labelG = this.g.append("g");
    this.annotG = this.g.append("g");

    this.update();
  }

  setMode(mode) { this.mode = mode; this.update(); }

  update() {
    const isDec = this.mode === "decades";
    const data = isDec ? this.decades : this.years;
    const key = isDec ? "decade" : "year";

    const x = d3.scaleBand().domain(data.map(d => d[key])).range([0, this.w])
      .padding(isDec ? 0.28 : 0.25);
    const xAxis = d3.axisBottom(x)
      .tickFormat(d => isDec ? `${d}s` : d)
      .tickValues(isDec ? null : x.domain().filter(y => y % 10 === 0));
    this.xAxisG.transition().duration(600).call(xAxis);

    const t = this.g.transition().duration(700);
    const amp = this.amp, mid = this.mid;

    // outer envelope (75th percentile), decades only
    this.envG.selectAll("rect")
      .data(isDec ? data : [], d => d[key])
      .join(
        enter => enter.append("rect").attr("y", mid).attr("height", 0),
        update => update,
        exit => exit.transition(t).attr("y", mid).attr("height", 0).remove()
      )
      .attr("x", d => x(d[key]) - x.bandwidth() * 0.12)
      .attr("width", x.bandwidth() * 1.24)
      .attr("rx", 6).attr("fill", "#f5b942").attr("opacity", 0.12)
      .transition(t)
      .attr("y", d => mid - amp(d.q75)).attr("height", d => 2 * amp(d.q75));

    // main waveform bars (median)
    this.barG.selectAll("rect")
      .data(data, d => `${this.mode}-${d[key]}`)
      .join(
        enter => enter.append("rect").attr("y", mid).attr("height", 0),
        update => update,
        exit => exit.transition(t).attr("y", mid).attr("height", 0).remove()
      )
      .attr("x", d => x(d[key])).attr("width", x.bandwidth())
      .attr("rx", isDec ? 5 : 1.5)
      .attr("fill", d => this.color(d.median))
      .on("mouseover", (e, d) => Tooltip.show(
        `<strong>${isDec ? d.decade + "s" : d.year}</strong><br>
         Median loudness: ${d.median.toFixed(1)} dB` +
        (isDec ? `<br>Loudest quarter: ${d.q75.toFixed(1)} dB or louder<br>${d3.format(",")(d.n)} tracks` : ""), e))
      .on("mousemove", e => Tooltip.move(e))
      .on("mouseout", () => Tooltip.hide())
      .transition(t)
      .attr("y", d => mid - amp(d.median)).attr("height", d => 2 * amp(d.median));

    // dB labels (decades only)
    this.labelG.selectAll("text")
      .data(isDec ? data : [], d => d[key])
      .join("text")
      .attr("class", "value-label")
      .attr("x", d => x(d[key]) + x.bandwidth() / 2)
      .attr("y", d => mid - amp(d.q75) - 7)
      .text(d => `${d.median.toFixed(1)} dB`);

    // annotation: plateau
    this.annotG.selectAll("*").remove();
    const first = data[0], peak = d3.max(data, d => d.median);
    const plateauStart = isDec ? 2000 : 2005;
    const px = x(plateauStart);
    if (px !== undefined) {
      this.annotG.append("line").attr("class", "annot-line")
        .attr("x1", px - 4).attr("x2", this.w).attr("y1", -18).attr("y2", -18);
      this.annotG.append("text").attr("class", "annot")
        .attr("x", this.w).attr("y", -24).attr("text-anchor", "end")
        .text("plateau: no louder since the 2000s");
    }
    this.annotG.append("text").attr("class", "annot")
      .attr("x", 0).attr("y", this.h - 8)
      .text(`${isDec ? first.decade + "s" : first.year}: ${first.median.toFixed(1)} dB → peak ${peak.toFixed(1)} dB (+${(peak - first.median).toFixed(1)} dB)`);
  }
}
