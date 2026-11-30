# Drop It Right — CSC316 Prototype V2 (Svelte)

Team: Duain Chhabra, Amina Enkhbayar

The story site is a Svelte 5 + Vite app in `site/`. D3 v7 is installed from npm and used for scales,
shapes and axes; Svelte renders the SVG marks, handles state (toggles, dropdowns, hover) and runs the
animations. After `npm install` no internet connection is needed.

## Run the website
Requires Node 20+.
```
cd site
npm install
npm run dev        # dev server with hot reload, http://localhost:5173
npm run build      # static build in site/dist/
npm run preview    # serve the build, http://localhost:4173
npm run check      # svelte-check (type / a11y / compiler warnings)
```
`site/dist/` uses relative paths, so it can be hosted from any folder (e.g. GitHub Pages). It still has
to be served over HTTP; opening `dist/index.html` from `file://` won't load the module script.

## Folder layout
```
site/
  index.html                 Vite entry (mounts the app)
  src/main.js                mounts App.svelte
  src/App.svelte             story page (hook → insights → main message → checklist)
  src/app.css                global styles (also styles the d3-axis output)
  src/lib/data.js            imports data/*.json at build time
  src/lib/charts/
    HookWall.svelte          hook: wall of 1,500 real tracks
    GenreBubbles.svelte      ① Crowded vs Loved bubble chart
    HitFeatures.svelte       ② What hits sound like (raw / genre-adjusted)
    VocalsBars.svelte        ③ Vocals carry songs
    LoudnessWave.svelte      The Loudness War waveform (novel view)
    LengthLine.svelte        ④ Songs are shrinking: length by year
    LengthBars.svelte        ④ Songs are shrinking: popularity by length
    ExplicitDumbbell.svelte  ⑤ Explicit vs Clean dumbbell (novel view)
    FridayLine.svelte        ⑥ Friday is release day
  src/lib/Tooltip.svelte, tooltip.svelte.js   shared tooltip (state + `use:tooltip` action)
  src/lib/axis.js            `use:axis` action: lets d3-axis draw into a Svelte-owned <g>
  src/lib/transitions.js     grow / pop intro transitions (replace the old D3 enter animations)
  src/lib/Toggle.svelte      pill toggle buttons
  data/*.json                pre-aggregated outputs of the pipeline
data_pipeline/
  clean_data.py              full cleaning + aggregation pipeline
  draft_mockups.py           renders the draft views (D1–D3) for the process book
```

## Rebuild the data
Download the two Kaggle datasets and put the raw files in `data_pipeline/raw/` with these names: `tracks.csv` and `artists.csv` (Spotify Dataset 1921–2020, 600k+ Tracks) and `dataset.csv` (Spotify Tracks Dataset 2022). Then run:
```
cd data_pipeline
python clean_data.py --raw raw --out ../site/data
python draft_mockups.py ../site/data <figures-folder>
```
Requires pandas, numpy and matplotlib. The raw files (about 500 MB) are not included in the repo.
The JSON is bundled into the app, so run `npm run build` again after regenerating it.
