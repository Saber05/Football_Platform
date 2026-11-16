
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
| `MAX_SPEED_KMH` | 40 | Ceiling to remove tracking artefacts |
| Parameter | Default | Reason |
|---|---|---|
| `EFFORT_MIN_DURATION_S` (HSR, sprint) | 1.0 s | Not found in glossary; common rule in the literature |
| `MIN_MINUTES_PERFORMANCE` | 60 | Same filter as SkillCorner |

## 4. Open questions
- Exact definition of `count_match_failed`
- Speed smoothing method before computing distance and acceleration
- Sections still to write: dynamic events, phases of play, OBR, passing

## 5. Tracking (`{id}_tracking_extrapolated.jsonl`)

One JSON line per frame, 10 fps (~60,000 frames per match).

| Key | Type | Example | Meaning |
|---|---|---|---|
| `frame` | int | 10 | Frame number |
| `timestamp` | str | "00:00:00.00" | Clock within the period |
| `period` | int / null | 1 | Half; null before kick-off and between halves |
| `ball_data.x/y/z` | float (m) | -0.75, 0.13, 0.25 | Ball position; z = height |
| `ball_data.is_detected` | bool | false | Seen by the camera or estimated |
| `possession.player_id/group` | int / str | null | Player and team in possession |
| `image_corners_projection` | 8 floats | null | Pitch area visible on camera |
| `player_data[].x/y` | float (m) | -37.96, -0.09 | Player position |
| `player_data[].player_id` | int | 50999 | Joins with `match.json.players[].id` |
| `player_data[].is_detected` | bool | false | Seen or extrapolated |

Coordinates: metres, origin at pitch centre, x = long side, y = short side.
**No speed and no team in the tracking**: speed is computed, team comes from `match.json`.

Observed on match 1874553, player 50999 (GK):
- 60,301 frames; player present in 44,244 (~16k frames without data: replays, close-ups)
- Detected only 14.2 % (goalkeepers are rarely in the shot)
- Raw max speed 3,336 km/h = artefact at the period change → compute only between consecutive frames
- Raw p99 12.8 km/h, distance 4.28 km: plausible

Cleaning order for physical KPIs:
1. Keep frames with `period` not null
2. Speed only between consecutive frames of the same period
3. Remove outliers (ceiling `MAX_SPEED_KMH`, default 40)
4. Smooth speed
5. Apply speed / acceleration thresholds
6. Detect efforts (minimum duration)

## 6. Match (`{id}_match.json`)

| Key | Use |
|---|---|
| `id`, `date_time`, `stadium`, `competition_*` | `dim_match` |
| `home_team`, `away_team`, `*_score`, `*_coach` | `dim_team`, match result |
| `home_team_side` | Attack direction per period → normalisation |
| `pitch_length`, `pitch_width` | Real pitch size |
| `match_periods` | Frame ranges per period |
| `players[]` | `dim_player` + appearance per match |
| `players[].player_role` | Position (e.g. GK) and `position_group` |
| `players[].playing_time.total` | `minutes_played`, `minutes_tip`, `minutes_otip`, `start_frame`, `end_frame` |
| `players[].playing_time.by_period` | Same per half |
| `players[].id` vs `trackable_object` | Tracking uses `id`; do not mix |

Rules:
- **Minutes come from `match.json`, never from frame counts.**
- Ball in play ≈ 55 % of the time (`tip + otip` ≈ 54.7 of 100.5 min).

## 7. Data quality
| Indicator | Definition |
|---|---|
| `pct_detected` | % of a player's frames with `is_detected = true` |
| `pct_frames_present` | Frames with the player ÷ frames between his start and end frame |

Every KPI will carry these reliability columns.
