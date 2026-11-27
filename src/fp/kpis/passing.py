
"""Passing KPIs computed from SkillCorner dynamic events."""

import pandas as pd

PLAYER_KEYS = ["player_id", "player_name", "team_shortname"]


def get_passes(events: pd.DataFrame) -> pd.DataFrame:
    """Keep only player possessions that end with a pass."""
    is_possession = events["event_type"] == "player_possession"
    is_pass = events["end_type"] == "pass"
    return events.loc[is_possession & is_pass].copy()


def pass_stats(events: pd.DataFrame) -> pd.DataFrame:
    """One row per player: passes, completed, completion_pct."""
    passes = get_passes(events)

    # 1 if completed, else 0 (unsuccessful AND offside count as failed)
    passes["is_completed"] = (passes["pass_outcome"] == "successful").astype(int)

    stats = passes.groupby(PLAYER_KEYS, as_index=False).agg(
        passes=("event_id", "count"),
        completed=("is_completed", "sum"),
    )
    stats["completion_pct"] = (stats["completed"] / stats["passes"] * 100).round(1)

    return stats.sort_values("passes", ascending=False, ignore_index=True)


if __name__ == "__main__":
    import sys

    df = pd.read_csv(sys.argv[1], low_memory=False)
    print(get_passes(df)["pass_outcome"].value_counts(dropna=False))
    print(pass_stats(df).head(10).to_string(index=False))
