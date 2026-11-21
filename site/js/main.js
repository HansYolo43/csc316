// Entry point: load pre-aggregated data (produced by data_pipeline/clean_data.py) and draw.
Promise.all([
  d3.json("data/hook.json"),
  d3.json("data/loudness.json"),
  d3.json("data/length.json")
]).then(([hook, loudness, length]) => {
  new HookWall("#hook-viz", hook);

  const wave = new LoudnessWave("#loudness-viz", loudness);
  d3.select("#loud-n").text(d3.format(",")(d3.sum(loudness.decades, d => d.n)));
  d3.selectAll("#loudness .toggle").on("click", function () {
    d3.selectAll("#loudness .toggle").classed("active", false);
    d3.select(this).classed("active", true);
    wave.setMode(this.dataset.mode);
  });

  new LengthStory("#length-line", "#length-bars", length);
}).catch(err => {
  console.error(err);
  document.body.insertAdjacentHTML("afterbegin",
    `<p style="background:#a33;color:#fff;padding:1rem;margin:0">Could not load data. Run a local server
     (e.g. <code>python -m http.server</code>) from the site folder instead of opening the file directly.</p>`);
});
