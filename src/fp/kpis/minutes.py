"""Minutes played per player and normalisation helpers."""

import json
from pathlib import Path

import numpy as np
import pandas as pd


def load_match(path: str | Path) -> dict:
    """Read a SkillCorner {id}_match.json file."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def player_minutes(match: dict) -> pd.DataFrame:
    """One row per player who played."""
    rows = []
    for player in match["players"]:
        total = player["playing_time"]["total"]
        if total is None:  # unused substitute: never entered the pitch
            continue
        rows.append(
            {
                "player_id": player["id"],
                "short_name": player["short_name"],
                "team_id": player["team_id"],
                "number": player["number"],
                "position_group": player["player_role"]["position_group"],
                "birthday": player["birthday"],
                "minutes_played": total["minutes_played"],
                "minutes_tip": total["minutes_tip"],
                "minutes_otip": total["minutes_otip"],
            }
        )
    return pd.DataFrame(rows)


def per_30_tip(value: pd.Series, minutes_tip: pd.Series) -> pd.Series:
    """Normalise a count to 30 minutes of team possession (NaN if no possession time)."""
    minutes = minutes_tip.replace(0, np.nan)
    return (value / minutes * 30).round(2)


if __name__ == "__main__":
    import sys

    from fp.kpis.passing import pass_stats

    match = load_match(sys.argv[1])
    events = pd.read_csv(sys.argv[2], low_memory=False)

    minutes = player_minutes(match)
    passes = pass_stats(events)

    profile = minutes.merge(passes, on="player_id", how="left")
    profile["passes"] = profile["passes"].fillna(0).astype(int)
    profile["passes_p30tip"] = per_30_tip(profile["passes"], profile["minutes_tip"])

    cols = ["short_name", "position_group", "minutes_played", "minutes_tip", "passes", "passes_p30tip"]
    print(len(minutes), "players who played")
    print(profile.sort_values("passes_p30tip", ascending=False)[cols].head(10).to_string(index=False))