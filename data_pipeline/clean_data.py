"""
CSC316 Final Project - Prototype V1 data pipeline
Team: Duain Chhabra, Amina Enkhbayar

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
    df["first_artist_id"] = df["id_artists"].map(
        lambda s: ast.literal_eval(s)[0] if s.startswith("[") else None)
    return df, log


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


def vocals(t):
    """Amina A4 - vocals carry songs: median popularity by instrumentalness band (2015-2021)."""
    d = t[t["year"].between(2015, 2021)].copy()
    bins = [0, 0.001, 0.1, 0.5, 0.9, 1.0001]
    labels = ["fully vocal", "mostly vocal", "mixed", "mostly instrumental", "instrumental"]
    d["band"] = pd.cut(d["instrumentalness"], bins=bins, labels=labels, right=False)
    out = (d.groupby("band", observed=False)["popularity"]
             .agg(median="median", n="size").reset_index())
    out["band"] = out["band"].astype(str)
    return out.round(1).to_dict("records")


def friday_share(t):
    """Amina A1 - Friday became release day (draft for V2)."""
    d = t[(t["date_precision"] == "day") & t["year"].between(2005, 2021)].copy()
    # Jan 1 is a common placeholder date for back-catalogue uploads; 2010-01-01 was a
    # Friday, which creates a fake 39% spike in 2010. Exclude Jan 1 from day-of-week stats.
    d = d[~((d["date"].dt.month == 1) & (d["date"].dt.day == 1))]
    d["is_friday"] = d["date"].dt.dayofweek == 4
    out = d.groupby("year")["is_friday"].agg(share="mean", n="size").reset_index()
    return out.round(3).to_dict("records")


def hook_stats(t, a):
    """Hook - attention inequality across artists."""
    f = a["followers"].sort_values(ascending=False).to_numpy()
    top1 = f[: max(1, len(f) // 100)].sum() / f.sum()
    return {"n_artists": int(len(f)),
            "top1pct_follower_share": round(float(top1), 3),
            "median_followers": float(np.median(f)),
            "n_tracks_clean": int(len(t))}


def hook_sample(t, n=1500, seed=316):
    """A random sample of real tracks for the hook's 'wall of dots'."""
    s = t[t["year"] >= 2015].sample(n, random_state=seed)
    s = s.assign(hit=s["popularity"] >= 70)
    return s[["name", "popularity", "duration_min", "year", "hit"]].round(2).to_dict("records")


def genre_landscape(g, t, a):
    """Sketch 1 - Crowded vs Loved (draft data).
    NOTE: the 2022 dataset samples ~1,000 tracks per genre, so its row counts can NOT measure
    how crowded a genre is. Crowdedness is instead estimated from the 600k set: number of
    2015-2021 tracks whose first artist carries a Spotify genre tag containing the genre name
    (e.g. 'k-pop' matches 'k-pop', 'k-pop girl group'). Popularity still comes from 2022."""
    g = g[g["popularity"] > 0]  # 0 = re-listed duplicate / never played (14% of rows)
    out = (g.groupby("track_genre")
             .agg(sample_rows=("track_id", "size"),
                  median_pop=("popularity", "median"),
                  share_hits=("popularity", lambda x: (x >= 70).mean()))
             .reset_index())
    genres_by_artist = a.set_index("id")["genres"].map(
        lambda s: " | ".join(ast.literal_eval(s)) if isinstance(s, str) and s.startswith("[") else "")
    recent = t[t["year"].between(2015, 2021)]
    tags = recent["first_artist_id"].map(genres_by_artist).fillna("")
    out["crowd_tracks_600k"] = [
        int(tags.str.contains(gname.replace("-", "[- ]"), regex=True).sum())
        for gname in out["track_genre"]]
    return out.round(3).to_dict("records")


def hit_features(g):
    """Sketch 2 - audio features of hits (raw + genre-adjusted), 2022 dataset.
    Very High = popularity >= 70, Low = popularity < 30 (excluding 0 = unplayed/duplicate)."""
    feats = ["danceability", "energy", "valence", "acousticness", "speechiness", "instrumentalness"]
    g = g[g["popularity"] > 0].copy()
    g["tier"] = np.where(g["popularity"] >= 70, "hit",
                 np.where(g["popularity"] < 30, "low", "mid"))
    raw = g[g.tier == "hit"][feats].mean() - g[g.tier == "low"][feats].mean()
    # genre-adjusted: subtract each genre's mean, then compare tiers
    centred = g[feats] - g.groupby("track_genre")[feats].transform("mean")
    centred["tier"] = g["tier"]
    adj = centred[centred.tier == "hit"][feats].mean() - centred[centred.tier == "low"][feats].mean()
    return [{"feature": f, "raw": round(float(raw[f]), 3), "adjusted": round(float(adj[f]), 3)}
            for f in feats]


def explicit_by_genre(g, min_each=40):
    """Sketch 5 - explicit vs clean per genre (median popularity; 2022 data has no stream counts)."""
    rows = []
    for genre, d in g[g.popularity > 0].groupby("track_genre"):
        e, c = d[d.explicit], d[~d.explicit]
        if len(e) >= min_each and len(c) >= min_each:
            rows.append({"genre": genre, "explicit": float(e.popularity.median()),
                         "clean": float(c.popularity.median()),
                         "n_explicit": int(len(e)), "n_clean": int(len(c))})
    return rows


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

    outputs = {
        "loudness.json": loudness_by_decade(tracks),
        "length.json": length_story(tracks),
        "friday.json": friday_share(tracks),
        "vocals.json": vocals(tracks),
        "hook.json": {"stats": hook_stats(tracks, artists), "sample": hook_sample(tracks)},
        "genres.json": genre_landscape(g2022, tracks, artists),
        "hit_features.json": hit_features(g2022),
        "explicit.json": explicit_by_genre(g2022),
        "cleaning_log.json": {**log1, **log2},
    }
    for name, obj in outputs.items():
        with open(out / name, "w") as f:
            json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
        print(f"wrote {name}")
    print(json.dumps({**log1, **log2}, indent=2))


if __name__ == "__main__":
    main()
