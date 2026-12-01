# What Makes a Song Mainstream? And how far from it is your taste?

CSC316 final project (University of Toronto, Fall 2026) · Team: **Duain Chhabra, Amina Enkhbayar**

**Live site:** https://hansyolo43.github.io/csc316/

A web-based data story for music enthusiasts who love finding niche songs. Side A explains what the rare
songs that become hits have in common (genre, sound, vocals, length, explicit lyrics, release day). Side B
lets readers check how niche their favourite artists are and find "sound neighbours": songs that sound
alike but fewer people know. The story ends with the mainstream formula: short, sung, released on a Friday.

## Libraries
| Part | Library | Version | Used for |
|---|---|---|---|
| Website | [Svelte](https://svelte.dev) | 5 | components, state (toggles, menus, hover), transitions |
| Website | [D3](https://d3js.org) | 7 | scales, axes, shapes, quadtree, zoom |
| Website | [Vite](https://vite.dev) | 8 | dev server and production build |
| Pipeline | pandas, numpy | – | cleaning and aggregating the raw CSVs |
| Pipeline | scikit-learn | – | t-SNE map layout and nearest neighbours for the song map |
| Pipeline | matplotlib | – | draft mock-ups for the process book |

## Run the website
Requires Node 20+.
```
cd site
npm install
npm run dev        # dev server with hot reload, http://localhost:5173
npm run build      # static build in site/dist/
npm run preview    # serve the build, http://localhost:4173
```
`site/dist/` uses relative paths, so it can be hosted from any folder. It has to be served over HTTP;
opening `dist/index.html` from `file://` won't load the module script.

**Deployment:** every push to `main` runs `.github/workflows/deploy.yml`, which builds `site/` and
publishes `site/dist/` to GitHub Pages (Settings → Pages → Source must be "GitHub Actions").

## Data
Sources (Kaggle):
- **Spotify Dataset 1921–2020, 600k+ Tracks** (yamaerenay): `tracks.csv`, `artists.csv`
- **Spotify Tracks Dataset 2022** (114k tracks, 114 genres): `dataset.csv`

The raw files (about 500 MB) are not in the repo. The processed data the site uses is in `site/data/`.
Every field is described in **[DATA_DICTIONARY.md](DATA_DICTIONARY.md)**.

### Rebuild the data
Put the raw files in `data_pipeline/raw/` under the names above, then:
```
cd data_pipeline
pip install pandas numpy scikit-learn matplotlib
python clean_data.py --raw raw --out ../site/data            # every story chart
python make_new_views_data.py --raw raw --out ../site/data   # niche.json + song_graph.json
python draft_mockups.py ../site/data <figures-folder>        # optional: draft views for the process book
```
Run `npm run build` again afterwards: the JSON is bundled into the app at build time.

## Folder layout
```
site/
  index.html                 Vite entry
  src/main.js                mounts App.svelte
  src/App.svelte             the story page, section by section, with all text
  src/app.css                global styles (also styles the d3-axis output)
  src/lib/data.js            imports data/*.json at build time
  src/lib/charts/
    HookWall.svelte          hook: wall of 1,500 real tracks, regroupable
    GenreBubbles.svelte      01 Who wins? genres: how crowded vs how popular, colour = share of hits
    HitFeatures.svelte       02 Do hits sound different? raw vs within-genre differences
    VocalsBars.svelte        03 Sing or lose: popularity by instrumentalness band
    LoudnessWave.svelte      side note: the loudness war, drawn as a waveform
    LengthLine.svelte        04 Shorter wins: median length by year
    LengthBars.svelte        04 Shorter wins: popularity by length
    ExplicitDumbbell.svelte  05 Explicit vs clean by genre
    FridayLine.svelte        06 Release day matters: Friday share by year
    FridayDays.svelte        06 popularity by weekday
    FridayGenres.svelte      06 Friday share by genre
    NicheSearch.svelte       07 How niche is your artist? (follower-based niche score)
    SongGraph.svelte         07 Find your sound neighbours (canvas map of 5,000 songs)
    HitProfile.svelte        08 The mainstream formula (scrollytelling dot grids)
    RobustnessCheck.svelte   08 do the results depend on our cutoffs?
    CheckTrack.svelte        08 compare your own track to the formula
  src/lib/*.svelte, *.js     shared pieces: tooltip, legend, toggle, genre picker, "Why" notes, axis action
  data/*.json                processed data (see DATA_DICTIONARY.md)
data_pipeline/
  clean_data.py              cleaning + aggregation pipeline (all story charts)
  make_new_views_data.py     niche.json (artist search) and song_graph.json (sound neighbours map)
  draft_mockups.py           draft views for the process book
.github/workflows/deploy.yml build and publish to GitHub Pages
```
