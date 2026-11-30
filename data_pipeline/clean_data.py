"""
CSC316 Final Project - data pipeline
Team: Duain Chhabra, Amina Enkhbayar

V2 changes:
  - 2022 set: duplicate uploads of the same song (same artists + title within a genre) are
    collapsed to the most popular copy; the "latin" genre sample is flagged as unreliable.
  - Crowdedness: genre-tag matching rewritten (exact / head-noun / alias / nationality rules)
    instead of substring search, which matched e.g. "reggaeton" for "reggae".
  - New outputs for the Svelte app: vocals, Friday by genre and weekday, hit profile, check tool.

Inputs (Kaggle, place in data_pipeline/raw/):
  tracks.csv   - Spotify Dataset 1921-2020, 600k+ Tracks (yamaerenay)
  artists.csv  - artist followers / popularity / genres (same source)
  dataset.csv  - Spotify Tracks Dataset 2022 (114k rows, 113 genres)

Outputs (small, pre-aggregated JSON the website loads with d3.json):
  ../site/data/*.json

Usage:
  python clean_data.py --raw raw --out ../site/data
"""
import argparse
import ast
import json
from pathlib import Path

import numpy as np
import pandas as pd

AUDIO = ["danceability", "energy", "speechiness", "acousticness",
         "instrumentalness", "liveness", "valence", "tempo", "loudness"]


# --------------------------------------------------------------------------
# 1. Load + clean
# --------------------------------------------------------------------------
def clean_tracks(path):
    df = pd.read_csv(path)
    n0 = len(df)
    log = {"tracks_raw_rows": n0}

    df = df.drop_duplicates(subset="id")
    log["tracks_after_dedup_id"] = len(df)

    # release_date comes in three precisions: YYYY, YYYY-MM, YYYY-MM-DD
    df["release_date"] = df["release_date"].astype(str)
    df["date_precision"] = df["release_date"].str.len().map(
        {4: "year", 7: "month", 10: "day"})
    df["year"] = pd.to_numeric(df["release_date"].str[:4], errors="coerce")
    df["date"] = pd.to_datetime(
        df["release_date"].where(df["date_precision"] == "day"),
        format="%Y-%m-%d", errors="coerce")

    # Spotify placeholder dates ("1900-01-01") and impossible values
    df = df[df["year"].between(1921, 2021)]
    df = df[df["duration_ms"].between(30_000, 20 * 60_000)]  # 30s - 20min
    df = df[df["loudness"] <= 0]
    df = df[df["tempo"] > 0]
    df = df.dropna(subset=["popularity", "duration_ms", "loudness"])
    log["tracks_after_validity_filters"] = len(df)

    # Drop non-music: audiobooks / spoken word (speechiness > 0.66 per Spotify docs)
    df = df[df["speechiness"] <= 0.66]
    log["tracks_after_removing_spoken_word"] = len(df)

    df["decade"] = (df["year"] // 10 * 10).astype(int)
    df["duration_min"] = df["duration_ms"] / 60_000
    df["explicit"] = df["explicit"].astype(bool)
    df["first_artist_id"] = df["id_artists"].map(first_artist)
    df["n_artists"] = df["id_artists"].map(
        lambda s: len(ast.literal_eval(s)) if isinstance(s, str) and s.startswith("[") else 1)
    return df, log


def first_artist(s):
    """First artist id from a stringified list; None for empty or malformed lists."""
    if not isinstance(s, str) or not s.startswith("["):
        return None
    ids = ast.literal_eval(s)
    return ids[0] if ids else None


def clean_artists(path):
    a = pd.read_csv(path)
    a = a.drop_duplicates(subset="id")
    a["followers"] = pd.to_numeric(a["followers"], errors="coerce").fillna(0)
    return a[["id", "name", "followers", "popularity", "genres"]]


def clean_2022(path):
    g = pd.read_csv(path, index_col=0)
    log = {"g2022_raw_rows": len(g)}
    g = g.dropna(subset=["track_name", "artists"])
    # same track appears under several genres -> keep one row per (track, genre)
    g = g.drop_duplicates(subset=["track_id", "track_genre"])
    log["g2022_track_genre_rows"] = len(g)
    log["g2022_unique_tracks"] = g["track_id"].nunique()
    # The same song is often uploaded several times (re-releases, compilations) under different
    # track IDs; most copies have popularity 0-5 and drag genre medians down. Keep the most
    # popular copy of each (artists, title) within a genre.
    key = g["artists"].str.lower().str.strip() + "|" + g["track_name"].str.lower().str.strip()
    g = (g.assign(_k=key).sort_values("popularity", ascending=False)
           .drop_duplicates(subset=["_k", "track_genre"]).drop(columns="_k"))
    log["g2022_after_collapsing_duplicate_uploads"] = len(g)
    g = g[g["duration_ms"].between(30_000, 20 * 60_000)]
    g["explicit"] = g["explicit"].astype(bool)
    log["g2022_rows_popularity_zero"] = int((g["popularity"] == 0).sum())
    return g, log


# --------------------------------------------------------------------------
# 2. Aggregates for each visualization
# --------------------------------------------------------------------------
def loudness_by_decade(t):
    """Sketch 3 - The Loudness War (implemented, novel view)."""
    d = t[t["decade"] >= 1950]
    out = (d.groupby("decade")["loudness"]
             .agg(median="median", q25=lambda x: x.quantile(.25),
                  q75=lambda x: x.quantile(.75), n="size")
             .reset_index())
    # per-year medians too, for the fine-grained "waveform" ripple
    yearly = (d.groupby("year")["loudness"].median().reset_index()
                .rename(columns={"loudness": "median"}))
    return {"decades": out.round(2).to_dict("records"),
            "years": yearly.round(2).to_dict("records")}


def length_story(t):
    """Amina A2 + A3 - songs are getting shorter / the 2.5-3.5 min sweet spot (implemented)."""
    by_year = (t[t["year"] >= 1960].groupby("year")["duration_min"]
                 .agg(median="median", n="size").reset_index())
    recent = t[t["year"].between(2015, 2021)].copy()
    bins = [0, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6, 20]
    labels = ["<2", "2–2.5", "2.5–3", "3–3.5", "3.5–4", "4–4.5", "4.5–5", "5–6", "6+"]
    recent["len_bin"] = pd.cut(recent["duration_min"], bins=bins, labels=labels, right=False)
    by_bin = (recent.groupby("len_bin", observed=False)["popularity"]
                .agg(median="median", n="size").reset_index()
                .rename(columns={"len_bin": "bin"}))
    by_bin["bin"] = by_bin["bin"].astype(str)
    return {"by_year": by_year.round(3).to_dict("records"),
            "by_length": by_bin.round(1).to_dict("records"),
            "n_recent": int(len(recent))}


def friday_share(t):
    """Amina A1 - Friday became release day (draft for V2)."""
    d = t[(t["date_precision"] == "day") & t["year"].between(2005, 2021)].copy()
    # Jan 1 is a common placeholder date for back-catalogue uploads; 2010-01-01 was a
    # Friday, which creates a fake 39% spike in 2010. Exclude Jan 1 from day-of-week stats.
    d = d[~((d["date"].dt.month == 1) & (d["date"].dt.day == 1))]
    d["is_friday"] = d["date"].dt.day_of_week == 4
    out = d.groupby("year")["is_friday"].agg(share="mean", n="size").reset_index()
    return out.round(3).to_dict("records")


def hook_stats(t, a):
    """Hook - attention inequality across artists."""
    f = a["followers"].sort_values(ascending=False).to_numpy()
    top1 = f[: max(1, len(f) // 100)].sum() / f.sum()
    return {"n_artists": int(len(f)),
            "top1pct_follower_share": round(float(top1), 3),
            "median_followers": float(np.median(f)),
            "n_tracks_clean": int(len(t)),
            # population the hook sample is drawn from, so the page can show the sample is representative
            "n_recent": int((t["year"] >= 2015).sum()),
            "recent_hit_share": round(float((t.loc[t["year"] >= 2015, "popularity"] >= 70).mean()), 4)}


def hook_sample(t, n=1500, seed=316):
    """A random sample of real tracks for the hook's 'wall of dots'."""
    s = t[t["year"] >= 2015].sample(n, random_state=seed)  # same rows as V1: extra columns don't change the draw
    s = s.assign(hit=s["popularity"] >= 70)
    # V2: fields for regrouping the wall. weekday is null without an exact date or on the Jan 1 placeholder.
    exact = (s["date_precision"] == "day") & ~((s["date"].dt.month == 1) & (s["date"].dt.day == 1))
    s = s.assign(instr=s["instrumentalness"].round(3),
                 weekday=s["date"].dt.day_of_week.where(exact).astype("Int64"))
    out = s[["name", "popularity", "duration_min", "year", "hit", "instr", "weekday"]].round(2)
    return [{k: (None if pd.isna(v) else v) for k, v in r.items()} for r in out.to_dict("records")]


# ---- genre-tag matching for crowdedness -----------------------------------
# The 2022 set's genre labels (e.g. "r-n-b", "alt-rock") don't always match Spotify's artist
# tags (e.g. "r&b", "alternative rock"). A tag counts for a genre when, after normalising
# (lower case, "-" -> " ", "&" -> "n"):
#   1. it equals the genre name or one of its aliases, or
#   2. it ends with " <name or alias>" (the last word of a tag is its main genre: "dance pop"
#      is pop, "deep house" is house), or
#   3. for nationality/language genres, it starts with one of the listed prefixes
#      ("german hip hop" counts for german).
# Mood/activity labels have no artist-tag equivalent and are left unmapped.
TAG_ALIASES = {
    "r-n-b": ["rnb"], "alt-rock": ["alternative rock"], "synth-pop": ["synthpop"],
    "psych-rock": ["psychedelic rock", "neo psychedelic"], "rock-n-roll": ["rock and roll"],
    "pop-film": ["filmi"], "children": ["children's music"], "kids": ["children's music"],
    "anime": ["anime rock", "anime score"], "world-music": ["world", "world fusion"],
    "honky-tonk": ["honky tonk"], "singer-songwriter": ["singer songwriter"],
}
TAG_PREFIXES = {
    "brazil": ["brazilian"], "british": ["british", "uk"], "french": ["french"],
    "german": ["german"], "indian": ["indian"], "iranian": ["iranian", "persian"],
    "malay": ["malay", "malaysian"], "spanish": ["spanish"], "swedish": ["swedish"],
    "turkish": ["turkish"],
}
UNMAPPED = {"chill", "club", "comedy", "groove", "guitar", "happy", "party", "piano",
            "romance", "sad", "sleep", "study"}
# The 2022 set's "latin" sample is mostly duplicate uploads with popularity 0-5 even after
# collapsing duplicates (median 3, vs 46 for "latino"), so it is left out of genre views.
UNRELIABLE = {"latin"}
GENRES_2022 = []  # filled in main() from the 2022 set's genre labels


def _norm(s):
    return s.lower().replace("-", " ").replace("&", "n").strip()


def tag_matches(genre, tag):
    t = _norm(tag)
    if genre in TAG_PREFIXES:
        return any(t == p or t.startswith(p + " ") for p in TAG_PREFIXES[genre])
    keys = {_norm(genre)} | {_norm(x) for x in TAG_ALIASES.get(genre, [])}
    return any(t == k or t.endswith(" " + k) for k in keys)


def genre_mapping_rule(genre):
    if genre in UNMAPPED:
        return "unmapped"
    if genre in TAG_PREFIXES:
        return "nationality prefix"
    return "alias" if genre in TAG_ALIASES else "tag"


def genre_landscape(g, t, a):
    """Sketch 1 - Crowded vs Loved.
    Popularity comes from the 2022 set (popularity 0 removed). Crowdedness is estimated from the
    600k set: number of 2015-2021 tracks whose first artist carries a matching Spotify genre tag."""
    g = g[g["popularity"] > 0]
    out = (g.groupby("track_genre")
             .agg(sample_rows=("track_id", "size"),
                  median_pop=("popularity", "median"),
                  share_hits=("popularity", lambda x: (x >= 70).mean()))
             .reset_index())
    tags_by_artist = a.set_index("id")["genres"].map(
        lambda s: ast.literal_eval(s) if isinstance(s, str) and s.startswith("[") else [])
    recent = t[t["year"].between(2015, 2021)]
    track_tags = recent["first_artist_id"].map(tags_by_artist).dropna()
    track_tags = track_tags[track_tags.map(len) > 0]
    # count each distinct tag once, then sum tag counts per genre via the tags each track has
    crowd = {}
    for gname in out["track_genre"]:
        if gname in UNMAPPED:
            crowd[gname] = None
            continue
        crowd[gname] = int(track_tags.map(lambda tags: any(tag_matches(gname, x) for x in tags)).sum())
    out["crowd_tracks_600k"] = out["track_genre"].map(crowd)
    out["mapping"] = out["track_genre"].map(genre_mapping_rule)
    out["reliable"] = ~out["track_genre"].isin(UNRELIABLE)
    records = out.round(3).to_dict("records")
    for r in records:  # unmapped genres have no crowdedness -> null in JSON, not NaN
        c = r["crowd_tracks_600k"]
        r["crowd_tracks_600k"] = None if c is None or c != c else int(c)
    return records


def hit_features(g):
    """Sketch 2 - audio features of hits (raw + genre-adjusted), 2022 dataset.
    Very High = popularity >= 70, Low = popularity < 30 (excluding 0 = unplayed/duplicate)."""
    feats = ["danceability", "energy", "valence", "acousticness", "speechiness", "instrumentalness"]
    g = g[(g["popularity"] > 0) & ~g["track_genre"].isin(UNRELIABLE)].copy()
    g["tier"] = np.where(g["popularity"] >= 70, "hit",
                 np.where(g["popularity"] < 30, "low", "mid"))
    raw = g[g.tier == "hit"][feats].mean() - g[g.tier == "low"][feats].mean()
    # genre-adjusted: subtract each genre's mean, then compare tiers
    centred = g[feats] - g.groupby("track_genre")[feats].transform("mean")
    centred["tier"] = g["tier"]
    adj = centred[centred.tier == "hit"][feats].mean() - centred[centred.tier == "low"][feats].mean()
    hit_mean = g[g.tier == "hit"][feats].mean()
    low_mean = g[g.tier == "low"][feats].mean()
    # typical (average) scores for hits and for low-popularity tracks, so readers see levels,
    # not only differences
    return {"features": [{"feature": f, "raw": round(float(raw[f]), 3), "adjusted": round(float(adj[f]), 3),
                          "hit_mean": round(float(hit_mean[f]), 3), "low_mean": round(float(low_mean[f]), 3)}
                         for f in feats],
            "n_hit": int((g.tier == "hit").sum()), "n_low": int((g.tier == "low").sum())}


def explicit_by_genre(g, min_each=40):
    """Sketch 5 - explicit vs clean per genre (median popularity; 2022 data has no stream counts)."""
    rows = []
    for genre, d in g[g.popularity > 0].groupby("track_genre"):
        e, c = d[d.explicit], d[~d.explicit]
        if len(e) >= min_each and len(c) >= min_each:
            if genre in UNRELIABLE:
                continue
            rows.append({"genre": genre, "explicit": float(e.popularity.median()),
                         "clean": float(c.popularity.median()),
                         "n_explicit": int(len(e)), "n_clean": int(len(c))})
    return rows


def vocals(t):
    """Amina A4 - vocals carry songs: median popularity by instrumentalness band (2015-2021).
    """
    d = t[t["year"].between(2015, 2021)].copy()
    bins = [0, 0.001, 0.1, 0.5, 0.9, 1.0001]
    labels = ["fully vocal", "mostly vocal", "mixed", "mostly instrumental", "instrumental"]
    d["band"] = pd.cut(d["instrumentalness"], bins=bins, labels=labels, right=False)
    out = (d.groupby("band", observed=False)["popularity"]
             .agg(median="median", n="size").reset_index())
    out["band"] = out["band"].astype(str)
    return out.round(1).to_dict("records")


def dated_recent(t, y0=2016, y1=2021):
    """Tracks with an exact release date in the Friday era, Jan 1 placeholders removed."""
    d = t[(t["date_precision"] == "day") & t["year"].between(y0, y1)].copy()
    d = d[~((d["date"].dt.month == 1) & (d["date"].dt.day == 1))]
    d["weekday"] = d["date"].dt.day_of_week  # 0 = Monday, 4 = Friday
    return d


def friday_extras(t, g, min_tracks=60):
    """Amina A1 + Figure M1 - median popularity by weekday and Friday share by genre.
    Genre comes from the 2022 set, release date from the 600k set (joined on Spotify track ID)."""
    d = dated_recent(t)
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    wd = (d.groupby("weekday")["popularity"].agg(median="median", n="size").reset_index())
    wd["day"] = wd["weekday"].map(lambda i: days[i])
    merged = d[["id", "weekday"]].merge(
        g[~g["track_genre"].isin(UNRELIABLE)][["track_id", "track_genre"]],
        left_on="id", right_on="track_id")
    by_genre = (merged.groupby("track_genre")["weekday"]
                  .agg(share=lambda x: (x == 4).mean(), n="size").reset_index())
    by_genre = by_genre[by_genre["n"] >= min_tracks].rename(columns={"track_genre": "genre"})
    return {"weekday": wd[["day", "median", "n"]].round(1).to_dict("records"),
            "by_genre": by_genre.sort_values("share", ascending=False).round(3).to_dict("records"),
            "n_merged": int(len(merged)), "n_tracks": int(merged["id"].nunique())}


def hit_profile(t, a=None, min_genre=300):
    """Main message - the 'hit profile': released on a Friday, 2.5-3.5 min, vocal-led
    (instrumentalness < 0.1, i.e. fully or mostly vocal). Tracks 2016-2021 with exact dates."""
    d = dated_recent(t)
    rules = {
        "friday": d["weekday"] == 4,
        "length": d["duration_min"].between(2.5, 3.5, inclusive="left"),
        "vocal": d["instrumentalness"] < 0.1,
    }
    hit = d["popularity"] >= 70

    def stats(mask):
        return {"n": int(mask.sum()), "median": float(d.loc[mask, "popularity"].median()),
                "hit_rate": round(float(hit[mask].mean()), 4)}

    per_rule = {k: {"yes": stats(m), "no": stats(~m)} for k, m in rules.items()}
    met = sum(m.astype(int) for m in rules.values())
    by_count = [{"met": k, **stats(met == k)} for k in range(4)]
    combos = []
    for f in (True, False):
        for l in (True, False):
            for v in (True, False):
                mask = (rules["friday"] == f) & (rules["length"] == l) & (rules["vocal"] == v)
                combos.append({"friday": f, "length": l, "vocal": v, **stats(mask)})
    out = {"per_rule": per_rule, "by_count": by_count, "combos": combos,
           "overall": stats(pd.Series(True, index=d.index)), "years": [2016, 2021]}
    out["robustness"] = profile_robustness(d)
    if a is not None:
        out["within_genre"] = profile_within_genre(d, rules, hit, met, a, min_genre)
    return out


def profile_robustness(d):
    """'Magic values' check: recompute the staircase (hit rate by number of profile traits) with
    each threshold moved, one at a time. Defaults: hit = popularity >= 70, length 2.5-3.5 min,
    vocal-led = instrumentalness < 0.1. If the staircase only rose at our chosen values, the
    finding would be an artefact of the cutoffs."""
    friday = d["weekday"] == 4
    base = {"hit": 70, "length": (2.5, 3.5), "vocal": 0.1}
    variants = ([("hit", v) for v in (60, 70, 80)] + [("length", v) for v in ((2.0, 3.0), (2.5, 3.5), (3.0, 4.0))]
                + [("vocal", v) for v in (0.01, 0.1, 0.5)])
    rows = []
    for param, value in variants:
        p = {**base, param: value}
        hit = d["popularity"] >= p["hit"]
        met = (friday.astype(int) + d["duration_min"].between(*p["length"], inclusive="left").astype(int)
               + (d["instrumentalness"] < p["vocal"]).astype(int))
        rates = [round(float(hit[met == k].mean()), 4) for k in range(4)]
        rows.append({"param": param, "value": list(value) if isinstance(value, tuple) else value,
                     "default": value == base[param], "overall": round(float(hit.mean()), 4),
                     "rates": rates, "n": [int((met == k).sum()) for k in range(4)],
                     "rises": all(a < b for a, b in zip(rates, rates[1:]))})
    return rows


def profile_within_genre(d, rules, hit, met, a, min_genre):
    """Does the profile still help when the genre is held fixed? Genre comes from the lead
    artist's Spotify tags (same rule as crowdedness), so a track can belong to several genres.
    Returns per-genre staircases (genres with >= min_genre tracks) and the average within-genre
    difference per rule, weighted by genre size."""
    tags = a.set_index("id")["genres"].map(
        lambda s: ast.literal_eval(s) if isinstance(s, str) and s.startswith("[") else [])
    track_tags = d["first_artist_id"].map(tags)
    genres = sorted(set(GENRES_2022) - UNMAPPED - UNRELIABLE)
    per_genre, rule_diffs, seen = [], {k: [] for k in rules}, set()
    for gn in genres:
        m = track_tags.map(lambda L: isinstance(L, list) and any(tag_matches(gn, x) for x in L))
        key = hash(m.to_numpy().tobytes())
        if m.sum() < min_genre or key in seen:  # skip labels with identical tracks (songwriter = singer-songwriter)
            continue
        seen.add(key)
        steps = []
        for k in range(4):
            mk = m & (met == k)
            steps.append({"met": k, "n": int(mk.sum()),
                          "hit_rate": round(float(hit[mk].mean()), 4) if mk.sum() else None})
        per_genre.append({"genre": gn, "n": int(m.sum()), "hit_rate": round(float(hit[m].mean()), 4),
                          "by_count": steps})
        for k, r in rules.items():
            y, n = m & r, m & ~r
            if y.sum() >= 30 and n.sum() >= 30:
                rule_diffs[k].append((float(hit[y].mean() - hit[n].mean()), int(m.sum())))

    def wavg(v):
        return round(sum(x * w for x, w in v) / sum(w for _, w in v), 4) if v else None

    def fewest(g):  # the fewest-choices group with 20+ tracks (often almost nobody follows none)
        return next(s for s in g["by_count"] if s["n"] >= 20)

    comparable = [g for g in per_genre if g["by_count"][3]["n"] >= 20 and fewest(g)["met"] < 3]
    return {"genres": per_genre, "min_tracks": min_genre,
            "rule_lift": {k: {"within": wavg(v), "genres_up": sum(x > 0 for x, _ in v), "genres": len(v)}
                          for k, v in rule_diffs.items()},
            "all3_beats_fewest": sum(g["by_count"][3]["hit_rate"] > fewest(g)["hit_rate"] for g in comparable),
            "comparable_genres": len(comparable)}


# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="raw")
    ap.add_argument("--out", default="../site/data")
    args = ap.parse_args()
    raw, out = Path(args.raw), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    tracks, log1 = clean_tracks(raw / "tracks.csv")
    artists = clean_artists(raw / "artists.csv")
    g2022, log2 = clean_2022(raw / "dataset.csv")
    GENRES_2022.extend(sorted(g2022["track_genre"].unique()))

    outputs = {
        "loudness.json": loudness_by_decade(tracks),
        "length.json": length_story(tracks),
        "friday.json": friday_share(tracks),
        "friday_extras.json": friday_extras(tracks, g2022),
        "vocals.json": vocals(tracks),
        "hit_profile.json": hit_profile(tracks, artists),
        "hook.json": {"stats": hook_stats(tracks, artists), "sample": hook_sample(tracks)},
        "genres.json": genre_landscape(g2022, tracks, artists),
        "hit_features.json": hit_features(g2022),
        "explicit.json": explicit_by_genre(g2022),
        "cleaning_log.json": {**log1, **log2},
    }
    for name, obj in outputs.items():
        with open(out / name, "w") as f:
            # allow_nan=False: NaN is not valid JSON and breaks the browser's JSON parser
            json.dump(obj, f, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        print(f"wrote {name}")
    print(json.dumps({**log1, **log2}, indent=2))


if __name__ == "__main__":
    main()
