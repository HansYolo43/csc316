# Data dictionary

All files are in `site/data/` and are bundled into the website at build time.

**Sources.** "600k" = Spotify Dataset 1921–2020, 600k+ Tracks (`tracks.csv`, `artists.csv`, Kaggle, yamaerenay).
"2022" = Spotify Tracks Dataset 2022 (`dataset.csv`, Kaggle). Cleaning steps are listed on the site under
"About the data" and in `cleaning_log.json`.

**Common terms**
- **popularity**: Spotify's 0–100 score, based mostly on how many plays a track has had and how recent they are.
  Neither dataset has stream counts.
- **hit**: popularity ≥ 70 (our cutoff; the robustness check tests 60 and 80).
- **median**: median popularity of the group unless stated otherwise.
- **n**: number of tracks in the group.
- **hit_rate / share_hits**: share of tracks in the group that are hits (0–1).
- **instrumentalness**: Spotify's 0–1 confidence that a track has no vocals. "Vocal-led" = below 0.1.
- **weekday**: 0 = Monday … 6 = Sunday. 1 January dates are treated as placeholders and excluded.

---

## cleaning_log.json — row counts after each cleaning step
| Field | Meaning |
|---|---|
| tracks_raw_rows | rows in the raw 600k `tracks.csv` |
| tracks_after_dedup_id | after removing duplicate track ids |
| tracks_after_validity_filters | after keeping years 1921–2021, length 30 s–20 min, valid loudness and tempo |
| tracks_after_removing_spoken_word | after removing speechiness > 0.66 (audiobooks, podcasts) |
| g2022_raw_rows | rows in the raw 2022 `dataset.csv` |
| g2022_track_genre_rows | rows with a genre label |
| g2022_unique_tracks | distinct track ids |
| g2022_after_collapsing_duplicate_uploads | after keeping the most popular copy of each repeated upload |
| g2022_rows_popularity_zero | rows with popularity 0 (left out of popularity views) |

## hook.json — opening wall of dots
`stats`
| Field | Meaning |
|---|---|
| n_artists | artists in `artists.csv` |
| top1pct_follower_share | share of all followers held by the top 1% of artists |
| median_followers | median followers per artist |
| n_tracks_clean | tracks after cleaning (600k) |
| n_recent | cleaned tracks released 2015–2021 |
| recent_hit_share | share of those that are hits |

`sample` — 1,500 tracks drawn at random (fixed seed) from 2015–2021
| Field | Meaning |
|---|---|
| name | track title |
| popularity | 0–100 |
| duration_min | length in minutes |
| year | release year |
| hit | popularity ≥ 70 |
| instr | instrumentalness (0–1) |
| weekday | release weekday (0 = Mon), or null without an exact date / on 1 January |

## genres.json — 01 Who wins? (one row per 2022 genre label)
| Field | Meaning |
|---|---|
| track_genre | genre label from the 2022 dataset |
| sample_rows | usable rows for that genre after cleaning |
| median_pop | median popularity of the genre's tracks |
| share_hits | share of the genre's tracks that are hits |
| crowd_tracks_600k | 2015–2021 tracks in the 600k set whose lead artist carries a matching genre tag ("how crowded"); null if no tag matches |
| mapping | how the label was matched to artist tags |
| reliable | false for samples we don't trust (e.g. "latin", mostly duplicate uploads) |

## hit_features.json — 02 Do hits sound different?
`features` (one row per audio feature, all scored 0–1 by Spotify)
| Field | Meaning |
|---|---|
| feature | danceability, energy, valence, speechiness, acousticness, instrumentalness |
| hit_mean | average for hits (popularity ≥ 70) |
| low_mean | average for low-popularity tracks (1–29) |
| raw | hit_mean − low_mean |
| adjusted | the same difference after subtracting each genre's own average (within-genre comparison) |

`n_hit`, `n_low`: number of hit and low-popularity tracks compared.

## vocals.json — 03 Sing or lose (2015–2021)
| Field | Meaning |
|---|---|
| band | instrumentalness band: fully vocal (< 0.001), mostly vocal, mixed, mostly instrumental, instrumental (≥ 0.9) |
| median | median popularity |
| n | tracks |

## loudness.json — side note: the loudness war
`decades`: decade, median loudness (dB), q25 / q75 (quartiles, dB), n.
`years`: year, median loudness (dB). Closer to 0 dB = louder. 1950–2021, spoken word removed.

## length.json — 04 Shorter wins
`by_year`: year, median length (minutes), n (1960–2021).
`by_length`: bin (length group in minutes, e.g. "2.5–3"), median popularity, n (2015–2021).
`n_recent`: tracks used for `by_length`.

## explicit.json — 05 Explicit or clean (2022, genres with ≥ 40 of each)
| Field | Meaning |
|---|---|
| genre | genre label |
| explicit / clean | median popularity of explicit / clean tracks |
| n_explicit / n_clean | number of explicit / clean tracks |

## friday.json — 06 Friday share by year (2005–2021, exact dates only)
year, share (share of releases on a Friday, 0–1), n.

## friday_extras.json — 06 release day details (2016–2021)
`weekday`: day (Mon–Sun), median popularity, n.
`by_genre`: genre, share released on a Friday, n (genres with ≥ 60 tracks found in both datasets).
`n_merged`: rows matched between the two datasets; `n_tracks`: distinct tracks used.

## hit_profile.json — 08 The mainstream formula (2016–2021, exact dates)
| Field | Meaning |
|---|---|
| overall | n, median, hit_rate for all tracks |
| years | first and last release year used |
| per_rule.{friday, length, vocal}.{yes, no} | n, median, hit_rate for tracks that meet / don't meet each trait (Friday release; 2:30–3:29 long; instrumentalness < 0.1) |
| by_count | met (0–3 traits), n, median, hit_rate |
| combos | every yes/no combination of the three traits with n, median, hit_rate |
| robustness | param (hit, length or vocal), value tested, default (our choice?), overall hit rate, rates and n by traits met (0–3), rises (does the hit rate rise with every extra trait?) |
| within_genre | the same staircase per genre: genres[] (genre, n, by_count), comparable_genres, all3_beats_fewest, min_tracks |

## niche.json — 07 How niche is your artist?
Built by `data_pipeline/make_new_views_data.py` from `artists.csv`.

| Field | Meaning |
|---|---|
| n_artists | artists in `artists.csv` (1,162,095) |
| median_followers | median followers per artist (57) |
| quantiles | 1,001 follower cut-offs at every 0.1 percentile (0%, 0.1%, … 100%), used to say "bigger than X% of artists" |
| artists | the 50,000 most-followed artists as [name, followers], sorted by followers |

Niche score = position of the artist's followers between the biggest artist (0%) and the median artist (100%), on a log scale.

## song_graph.json — 07 Find your sound neighbours (5,000 songs from the 2022 dataset)
Built by `data_pipeline/make_new_views_data.py` from `dataset.csv`: the 5,000 most popular unique songs, 8 style families, a t-SNE map layout, and two neighbour lists.

| Field | Meaning |
|---|---|
| families | the 8 style families used for colour: Pop, Rock & indie, Metal & hard, Hip-hop & R&B, Electronic & dance, Latin, Acoustic & roots, Chill & world |
| features | the 9 audio features used to compare songs |
| labels | position (x, y, 0–1) of each family's label on the map |
| songs | one row per song: [title, artists, genre label, popularity, x, y, family index, feature values] — x and y are map positions (0–1), feature values are scaled 0–1 in the order of `features` |
| nbrs_same | for each song, the 6 closest songs in the same family (audio scores plus style family), as indices into `songs` |
| nbrs_other | the 6 closest songs from other families only (audio scores only) |
