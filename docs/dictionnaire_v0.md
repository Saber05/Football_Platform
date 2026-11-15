
# Data dictionary v0 – SkillCorner open data

Source: SkillCorner opendata (A-League 2024/25, MIT licence – thanks to SkillCorner and PySport).

## 1. Files

| File | Grain | Role |
|---|---|---|
| `matches.json` | 1 row per match | Match catalogue (10 matches) |
| `{id}_match.json` | 1 match | Teams, players, pitch, periods, referee |
| `{id}_tracking_extrapolated.jsonl` | 1 line per frame (10 fps) | Raw positions of players and ball – the only raw input |
| `{id}_dynamic_events.csv` | 1 row per event | Events derived from tracking |
| `{id}_phases_of_play.csv` | 1 row per phase | Game phases derived from tracking |
| `aggregates/*physical*.csv` | player × season | Physical KPIs (averages per match, performances > 60 min) |
| `aggregates/*obr*.csv` | player × season | Off-ball run KPIs |
| `aggregates/*passing*.csv` | player × season | Passing KPIs |

## 2. Physical aggregates (65 columns)

Column pattern: `<metric>_<unit>_full_<phase>`
- `all`: whole match · `tip`: team in possession · `otip`: opponent in possession
- `tip + otip < all` (ball out of play)
- Values are **averages per match** over the season, only for performances > 60 min.

### 2.1 Identity and exposure
| Column | Meaning |
|---|---|
| `player_*`, `team_*`, `competition_*`, `season_*`, `position_group` | Dimensions |
| `minutes_full_all/tip/otip` | Minutes played by phase |
| `count_match` | Matches included in the averages |
| `count_match_failed` | Matches excluded (to confirm: tracking quality) |

### 2.2 Speed bands
| Band | Threshold | Status |
|---|---|---|
| Running | 15–20 km/h | Verified (glossary) |
| HSR | 20–25 km/h | Verified |
| Sprint | > 25 km/h | Verified |
| HI (high intensity) | > 20 km/h (HSR + sprint) | Verified |

### 2.3 Acceleration bands
| Band | Threshold | Status |
|---|---|---|
| Medium accel / decel | 1.5–3 m/s² | Verified (glossary) |
| High accel / decel | > 3 m/s² for > 0.7 s | Verified |
| Explosive accel | High accel starting < 9 km/h and reaching HSR (20) or sprint (25) | Verified |

### 2.4 Metrics (× 3 phases)
| Metric | Calculation from tracking |
|---|---|
| `total_distance` | Sum of distances between consecutive frames |
| `total_metersperminute` | total_distance ÷ minutes |
| `running/hsr/sprint/hi_distance` | Same sum, restricted to the speed band |
| `hsr/sprint/hi_count` | Number of efforts in the band |
| `med/high accel/decel_count` | Number of acceleration / braking efforts |
| `explacceltohsr/sprint_count` | Number of explosive accelerations |

### 2.5 Peak metrics (`all` only)
| Column | Meaning |
|---|---|
| `psv99` | 99th percentile of speeds during activities > 15 km/h (verified) |
| `psv99_top5` | Average of the 5 best match PSV-99 (to confirm) |
| `timetohsr_top3`, `timetosprint_top3` | Average of the 3 fastest times to reach HSR / sprint |

## 3. Assumptions (configurable parameters)
| Parameter | Default | Reason |
|---|---|---|
| `EFFORT_MIN_DURATION_S` (HSR, sprint) | 1.0 s | Not found in glossary; common rule in the literature |
| `MIN_MINUTES_PERFORMANCE` | 60 | Same filter as SkillCorner |

## 4. Open questions
- Exact definition of `count_match_failed`
- Speed smoothing method before computing distance and acceleration
- Sections still to write: match.json, tracking, dynamic events, phases of play, OBR, passing
