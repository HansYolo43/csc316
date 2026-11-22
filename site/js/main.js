// Entry point: load pre-aggregated data (produced by data_pipeline/clean_data.py) and draw.
function wireToggle(sectionId, chart) {
  d3.selectAll(`#${sectionId} .toggle`).on("click", function () {
    d3.selectAll(`#${sectionId} .toggle`).classed("active", false);
    d3.select(this).classed("active", true);
    chart.setMode(this.dataset.mode);
  });
}

Promise.all([
  d3.json("data/hook.json"),
  d3.json("data/loudness.json"),
  d3.json("data/length.json"),
  d3.json("data/genres.json"),
  d3.json("data/hit_features.json"),
  d3.json("data/vocals.json"),
  d3.json("data/explicit.json"),
  d3.json("data/friday.json")
]).then(([hook, loudness, length, genres, features, vocals, explicit, friday]) => {
  new HookWall("#hook-viz", hook);

  new GenreBubbles("#genres-viz", "#genre-select", genres);
  wireToggle("sound", new HitFeatures("#features-viz", features));
  new VocalsBars("#vocals-viz", vocals);

  const wave = new LoudnessWave("#loudness-viz", loudness);
  d3.select("#loud-n").text(d3.format(",")(d3.sum(loudness.decades, d => d.n)));
  wireToggle("loudness", wave);

  new LengthStory("#length-line", "#length-bars", length);
  wireToggle("explicit", new ExplicitDumbbell("#explicit-viz", "#explicit-select", explicit));
  new FridayLine("#friday-viz", friday);
}).catch(err => {
  console.error(err);
  document.body.insertAdjacentHTML("afterbegin",
    `<p style="background:#a33;color:#fff;padding:1rem;margin:0">Could not load data. Run a local server
     (e.g. <code>python -m http.server</code>) from the site folder instead of opening the file directly.</p>`);
});
