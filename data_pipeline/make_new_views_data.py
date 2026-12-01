"""Data for the two "Your turn" views of "What Makes a Song Mainstream?" (CSC316; formerly Drop It Right).

Writes:
  site/data/niche.json       -> "How niche is your artist?"   (NicheSearch.svelte)
  site/data/song_graph.json  -> "Find your sound neighbours"  (SongGraph.svelte; has nbrs_same and nbrs_other)

Inputs: the raw Kaggle files used by the rest of the project
  raw/artists.csv  (Spotify Dataset 1921-2020, 600k+ Tracks)
  raw/dataset.csv  (Spotify Tracks Dataset 2022)

Run from data_pipeline/:
    python make_new_views_data.py --raw raw --out ../site/data
Needs pandas, numpy, scikit-learn. Takes about half a minute (t-SNE).
"""
import argparse
import ast
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.manifold import TSNE


# =========================== 1. niche.json ===========================

def first_genre(s):
    """artists.csv stores genres as a stringified list, e.g. "['pop', 'dance pop']"."""
    try:
        g = ast.literal_eval(s)
        return g[0] if g else ""
    except (ValueError, SyntaxError, TypeError):
        return ""


def niche_lookup(a, n_named=50000):
    f = np.sort(a["followers"].to_numpy())
    # 1001 follower cut-offs (every 0.1 percentile) so the page can place ANY follower count,
    # including artists who aren't in the dataset (most new releasers won't be).
    quantiles = np.quantile(f, np.linspace(0, 1, 1001)).round().astype(int).tolist()
    # Only the most-followed artists are kept as searchable names, to keep the bundle small.
    top = a.dropna(subset=["name"]).nlargest(n_named, "followers")
    named = [[str(r.name), int(r.followers)] for r in top.itertuples()]
    return {
        "n_artists": int(len(f)),
        "median_followers": float(np.median(f)),
        "quantiles": quantiles,
        "artists": named,
    }


def niche_main(args):

    a = pd.read_csv(args.artists)
    a["followers"] = pd.to_numeric(a["followers"], errors="coerce").fillna(0)

    out = niche_lookup(a, args.n_named)
    with open(args.niche_out, "w") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    print(f"wrote {args.niche_out}: {out['n_artists']:,} artists, {len(out['artists']):,} searchable names")


# ======================== 2. song_graph.json ========================

# Feature: weight. Heavier = matters more for "sounds similar". Liveness (was it recorded
# live?) and loudness (mostly mastering) matter little to the ear, so they count less.
WEIGHTS = {"energy": 1.5, "acousticness": 1.3, "valence": 1.2, "danceability": 1.2,
           "speechiness": 1.0, "instrumentalness": 1.0, "tempo": 0.7, "loudness": 0.5, "liveness": 0.3}
FEATURES = list(WEIGHTS)
FAMILY_WEIGHT = 1.6   # how strongly songs from different style families are pushed apart

# 114 Spotify genre tags -> 8 broad style families (one colour each)
FAMILIES = {
    "Pop": ["pop", "indie-pop", "power-pop", "synth-pop", "k-pop", "j-pop", "j-idol", "cantopop",
            "mandopop", "pop-film", "anime", "disney", "kids", "children", "show-tunes", "happy",
            "sad", "romance", "malay", "party"],
    "Rock & indie": ["rock", "alt-rock", "alternative", "indie", "grunge", "psych-rock", "j-rock",
                     "garage", "rock-n-roll", "rockabilly", "emo", "punk", "punk-rock", "ska", "goth"],
    "Metal & hard": ["metal", "heavy-metal", "black-metal", "death-metal", "metalcore", "grindcore",
                     "hardcore", "hard-rock", "industrial"],
    "Hip-hop & R&B": ["hip-hop", "r-n-b", "soul", "funk", "groove", "gospel", "trip-hop", "dub", "reggae", "dancehall"],
    "Electronic & dance": ["edm", "electro", "electronic", "house", "deep-house", "chicago-house",
                           "progressive-house", "techno", "detroit-techno", "minimal-techno", "trance",
                           "dubstep", "drum-and-bass", "breakbeat", "hardstyle", "club", "dance", "disco",
                           "j-dance", "idm"],
    "Latin": ["latin", "latino", "reggaeton", "salsa", "samba", "sertanejo", "pagode", "forro",
              "mpb", "brazil", "tango", "spanish"],
    "Acoustic & roots": ["acoustic", "folk", "country", "bluegrass", "honky-tonk", "singer-songwriter",
                         "songwriter", "guitar", "blues", "jazz"],
    "Chill & world": ["ambient", "chill", "classical", "piano", "new-age", "sleep", "study", "opera",
                      "afrobeat", "indian", "iranian", "turkish", "world-music", "comedy"],
}
FAMILY_OF = {g: f for f, gs in FAMILIES.items() for g in gs}
# These 2022 tags describe a country, not a style, so the style comes from the artist's Spotify genres.
COUNTRY_TAGS = {"british", "swedish", "german", "french"}
ARTIST_KEYWORDS = [("Metal & hard", ["metal", "hardcore", "hard rock"]),
                   ("Hip-hop & R&B", ["hip hop", "rap", "r&b", "soul", "funk", "reggae"]),
                   ("Electronic & dance", ["house", "edm", "electro", "techno", "trance", "dance", "disco", "dubstep"]),
                   ("Latin", ["latin", "reggaeton"]),
                   ("Rock & indie", ["rock", "indie", "punk", "invasion", "grunge", "britpop", "alternative"]),
                   ("Acoustic & roots", ["folk", "country", "acoustic", "singer-songwriter", "jazz", "blues"]),
                   ("Chill & world", ["ambient", "classical", "chill"]),
                   ("Pop", ["pop"])]


def family_from_artist_genres(genres):
    for fam, words in ARTIST_KEYWORDS:
        if any(w in g for g in genres for w in words):
            return fam
    return "Pop"
FAMILY_NAMES = list(FAMILIES)


def song_map_main(args):

    g = pd.read_csv(args.dataset).dropna(subset=["track_name", "artists", "track_genre"] + FEATURES)
    g = g.sort_values("popularity", ascending=False)
    key = g["artists"].str.lower().str.strip() + "|" + g["track_name"].str.lower().str.strip()
    g = g.loc[~key.duplicated()].head(args.n).reset_index(drop=True)
    a = pd.read_csv(args.artists, usecols=["name", "followers", "genres"]).dropna(subset=["name"])
    a = a.sort_values("followers", ascending=False).drop_duplicates("name")
    artist_genres = dict(zip(a["name"], a["genres"].map(lambda x: ast.literal_eval(x) if isinstance(x, str) else [])))
    main_artist = g["artists"].str.split(";").str[0].str.strip()
    fam_names = [family_from_artist_genres(artist_genres.get(m, [])) if t in COUNTRY_TAGS else FAMILY_OF.get(t, "Chill & world")
                 for t, m in zip(g["track_genre"], main_artist)]
    fam = np.array([FAMILY_NAMES.index(f) for f in fam_names])

    X = g[FEATURES].to_numpy(dtype=np.float64)
    Z = (X - X.mean(0)) / X.std(0) * np.array([WEIGHTS[f] for f in FEATURES])
    onehot = np.eye(len(FAMILY_NAMES))[fam] * FAMILY_WEIGHT
    V = np.hstack([Z, onehot])

    def nearest(M, block_mask=None):
        """k nearest rows of M for every row (Euclidean), optionally forbidding some pairs."""
        sq = (M ** 2).sum(1)
        res = []
        for s in range(0, len(M), 1000):
            b = M[s:s + 1000]
            d2 = sq[s:s + 1000, None] + sq[None, :] - 2 * b @ M.T
            r = np.arange(len(b))
            d2[r, s + r] = np.inf
            if block_mask is not None:
                d2[block_mask(s, s + len(b))] = np.inf
            k = np.argpartition(d2, args.k, axis=1)[:, :args.k]
            o = np.take_along_axis(d2, k, axis=1).argsort(axis=1)
            res.extend(np.take_along_axis(k, o, axis=1).tolist())
        return res

    # "Same style": audio scores + style family, so matches stay in your family
    nbrs_same = nearest(V)
    # "Other styles": audio scores only, and only songs from a DIFFERENT family
    nbrs_other = nearest(Z, lambda a0, a1: fam[a0:a1, None] == fam[None, :])

    # each trait as a percentile (0 = lowest of these songs, 1 = highest), used for the "why" text
    raw01 = g[FEATURES].rank(pct=True).to_numpy()

    xy = TSNE(n_components=2, perplexity=40, init="pca", random_state=316).fit_transform(V)
    xy = (xy - xy.min(0)) / (xy.max(0) - xy.min(0))

    # one label per family, placed on its biggest clump
    labels = []
    for f, name in enumerate(FAMILY_NAMES):
        pts = xy[fam == f]
        if len(pts) < 10:
            continue
        km = KMeans(n_clusters=min(3, len(pts)), n_init=10, random_state=316).fit(pts)
        big = np.bincount(km.labels_).argmax()
        cx, cy = np.median(pts[km.labels_ == big], axis=0)
        labels.append({"family": f, "x": round(float(cx), 4), "y": round(float(cy), 4)})

    songs = [[str(r.track_name), str(r.artists).replace(";", ", "), str(r.track_genre), int(r.popularity),
              round(float(xy[i, 0]), 4), round(float(xy[i, 1]), 4), int(fam[i]),
              [round(float(v), 2) for v in raw01[i]]]
             for i, r in enumerate(g.itertuples())]

    out = {"families": FAMILY_NAMES, "features": FEATURES, "labels": labels, "songs": songs, "nbrs_same": nbrs_same, "nbrs_other": nbrs_other}
    with open(args.song_out, "w") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    print(f"wrote {args.song_out}: {len(songs):,} songs")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="raw", help="folder with artists.csv and dataset.csv")
    ap.add_argument("--out", default="../site/data", help="folder to write the JSON into")
    ap.add_argument("--n-named", type=int, default=50000, help="searchable artist names in niche.json")
    ap.add_argument("--n", type=int, default=5000, help="songs on the map (most popular unique songs)")
    ap.add_argument("--k", type=int, default=6, help="neighbours stored per song")
    a = ap.parse_args()
    raw, out = Path(a.raw), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    niche_main(argparse.Namespace(artists=raw / "artists.csv", niche_out=out / "niche.json", n_named=a.n_named))
    song_map_main(argparse.Namespace(dataset=raw / "dataset.csv", artists=raw / "artists.csv",
                                     song_out=out / "song_graph.json", n=a.n, k=a.k))


if __name__ == "__main__":
    main()
