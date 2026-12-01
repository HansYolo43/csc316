// Pre-aggregated outputs of data_pipeline/clean_data.py (written to site/data/).
// Imported at build time, so the page needs no fetch and no loading state.
// After regenerating the data, the dev server reloads; re-run `npm run build` for dist/.
import hook from "../../data/hook.json";
import loudness from "../../data/loudness.json";
import length from "../../data/length.json";
import genres from "../../data/genres.json";
import hitFeatures from "../../data/hit_features.json";
import vocals from "../../data/vocals.json";
import explicit from "../../data/explicit.json";
import friday from "../../data/friday.json";
import fridayExtras from "../../data/friday_extras.json";
import hitProfile from "../../data/hit_profile.json";
import cleaningLog from "../../data/cleaning_log.json";
import niche from "../../data/niche.json";
import songGraph from "../../data/song_graph.json";

export { hook, loudness, length, genres, hitFeatures, vocals, explicit, friday, fridayExtras, hitProfile, cleaningLog, niche, songGraph };
