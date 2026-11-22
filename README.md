# Drop It Right — CSC316 Prototype V2

Team: Duain Chhabra, Amina Enkhbayar

## View the website
Browsers block `d3.json` on `file://` pages, so serve the folder locally:

```
cd site
python -m http.server 8000
```
Then open http://localhost:8000. D3 v7 is bundled in `site/lib/`, so no internet connection is needed.

## Folder layout
```
site/
  index.html          story page (hook → insights → main message → checklist)
  css/style.css
  js/main.js          loads data, starts the charts
  js/hook.js          hook: wall of 1,500 real tracks
  js/loudness.js      The Loudness War waveform (novel view)
  js/length.js        Songs are shrinking (line + bars)
  js/genres.js        Crowded vs Loved bubble chart
  js/features.js      What hits sound like (raw / genre-adjusted)
  js/vocals.js        Vocals carry songs
  js/explicit.js      Explicit vs Clean dumbbell
  js/friday.js        Friday is release day
  js/util.js          tooltip and formatting helpers
  data/*.json         pre-aggregated outputs of the pipeline
  lib/d3.v7.min.js
data_pipeline/
  clean_data.py       full cleaning + aggregation pipeline
  draft_mockups.py    renders the draft views (D1–D3) for the process book
```

## Rebuild the data
Download the two Kaggle datasets and put the raw files in `data_pipeline/raw/` with these names: `tracks.csv` and `artists.csv` (Spotify Dataset 1921–2020, 600k+ Tracks) and `dataset.csv` (Spotify Tracks Dataset 2022). Then run:
```
cd data_pipeline
python clean_data.py --raw raw --out ../site/data
python draft_mockups.py ../site/data <figures-folder>
```
Requires pandas, numpy and matplotlib. The raw files (about 500 MB) are not included in this zip.
