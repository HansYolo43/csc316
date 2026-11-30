"""Data-driven mockups of the not-yet-implemented views (for the process book)."""
import json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
D = sys.argv[1]; OUT = sys.argv[2]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
GREY, GREEN, ORANGE = "#8a8f99", "#14a44d", "#d9901a"

# D1 Crowded vs Loved
g = [r for r in json.load(open(f"{D}/genres.json"))
     if r.get("reliable", True) and r["crowd_tracks_600k"] is not None and r["crowd_tracks_600k"] >= 20]
x = np.array([r["crowd_tracks_600k"] for r in g]); y = np.array([r["median_pop"] for r in g])
s = np.array([r["share_hits"] for r in g])
fig, ax = plt.subplots(figsize=(7.5, 4.6))
ax.scatter(x, y, s=20 + s * 900, color=GREY, alpha=.45, edgecolor="white", linewidth=.6)
xm, ym = np.median(x), np.median(y)
ax.axvline(xm, ls="--", c="#bbb", lw=.8); ax.axhline(ym, ls="--", c="#bbb", lw=.8)
ax.set_xscale("log")
lab = sorted(g, key=lambda r: -r["median_pop"])[:7] + sorted(g, key=lambda r: -r["crowd_tracks_600k"])[:4] + [r for r in g if r["track_genre"] == "latin"]
for r in {r["track_genre"]: r for r in lab}.values():
    ax.annotate(r["track_genre"], (r["crowd_tracks_600k"], r["median_pop"]), fontsize=7.5, xytext=(4, 3), textcoords="offset points")
for tx, ty, t in [(.02, .96, "niche & loved"), (.98, .84, "crowded & loved"), (.02, .03, "niche & ignored"), (.98, .03, "crowded & ignored")]:
    ax.text(tx, ty, t, transform=ax.transAxes, ha="left" if tx < .5 else "right", va="top" if ty > .5 else "bottom", color=ORANGE, fontsize=8)
ax.set_xlabel("how crowded: tracks released 2015–2021 (600k set, log scale)"); ax.set_ylabel("median popularity (2022 set)")
ax.set_title("Draft D1 · Crowded vs Loved (Sketch 1, updated)", loc="left", fontsize=10, weight="bold")
fig.text(.01, .005, "Circle size = share of tracks with popularity ≥ 70. Dashed lines = medians.", fontsize=7, color="#666")
fig.tight_layout(); fig.savefig(f"{OUT}/draft_D1_crowded_vs_loved.png", dpi=170); plt.close()

# D2 Audio features of hits
hf = json.load(open(f"{D}/hit_features.json"))
h = sorted(hf["features"] if isinstance(hf, dict) else hf, key=lambda r: r["raw"])
fig, ax = plt.subplots(figsize=(7.5, 3.6)); yy = np.arange(len(h))
ax.barh(yy + .19, [r["raw"] for r in h], height=.36, color=GREY, label="raw difference")
ax.barh(yy - .19, [r["adjusted"] for r in h], height=.36, color="white", edgecolor=GREY, hatch="////", label="genre-adjusted")
ax.axvline(0, c="#333", lw=.8); ax.set_yticks(yy, [r["feature"] for r in h])
for i, r in enumerate(h):
    inside = r["raw"] < -0.15
    ax.text(r["raw"] + (.004 if r["raw"] > 0 or inside else -.004), i + .19, f'{r["raw"]:+.3f}', va="center",
            ha="left" if r["raw"] > 0 or inside else "right", fontsize=7, color="white" if inside else "black")
ax.set_xlabel("mean(Very High, pop ≥ 70) − mean(Low, pop < 30)   ←  lower in hits  |  higher in hits  →")
ax.legend(frameon=False, fontsize=8, loc="lower right")
ax.set_title("Draft D2 · What separates hits (Sketch 2, updated)", loc="left", fontsize=10, weight="bold")
fig.tight_layout(); fig.savefig(f"{OUT}/draft_D2_hit_features.png", dpi=170); plt.close()

# D3 Explicit vs clean dumbbell
e = json.load(open(f"{D}/explicit.json"))
e = sorted(e, key=lambda r: r["explicit"] - r["clean"]); sel = e[:7] + e[-7:]
fig, ax = plt.subplots(figsize=(7.5, 4.8))
for i, r in enumerate(sel):
    c = GREEN if r["explicit"] > r["clean"] else ORANGE
    ax.plot([r["clean"], r["explicit"]], [i, i], c=c, lw=2, alpha=.7)
    ax.scatter(r["clean"], i, s=40, facecolor="white", edgecolor="#333", zorder=3)
    ax.scatter(r["explicit"], i, s=40, color="#333", zorder=3)
ax.set_yticks(range(len(sel)), [r["genre"] for r in sel]); ax.axhline(6.5, c="#ddd", lw=.8)
ax.text(1, 3, "clean ahead", color=ORANGE, fontsize=8); ax.text(1, 10.5, "explicit ahead", color=GREEN, fontsize=8)
ax.set_xlabel("median popularity (2022 set; no stream counts available)")
ax.set_title("Draft D3 · Explicit vs Clean, 7 biggest gaps each way (Sketch 5, updated)", loc="left", fontsize=10, weight="bold")
fig.text(.01, .005, "○ clean   ● explicit. Genres with ≥ 40 explicit and ≥ 40 clean tracks.", fontsize=7, color="#666")
fig.tight_layout(); fig.savefig(f"{OUT}/draft_D3_explicit_clean.png", dpi=170); plt.close()
print("ok")
