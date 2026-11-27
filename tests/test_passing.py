import pandas as pd
from fp.kpis.passing import pass_stats


def make_events():
    """Tiny fake match: we know the right answer by hand."""
    rows = [
        ("1", "player_possession", "pass", "successful", 1, "A"),
        ("2", "player_possession", "pass", "successful", 1, "A"),
        ("3", "player_possession", "pass", "offside", 1, "A"),
        ("4", "player_possession", "pass", "unsuccessful", 2, "B"),
        ("5", "player_possession", "shot", None, 2, "B"),      # must be ignored
        ("6", "passing_option", None, None, 2, "B"),           # must be ignored
    ]
    cols = ["event_id", "event_type", "end_type", "pass_outcome", "player_id", "player_name"]
    df = pd.DataFrame(rows, columns=cols)
    df["team_shortname"] = "Team"
    return df

def test_pass_stats_counts():
    stats = pass_stats(make_events()).set_index("player_name")
    assert stats.loc["A", "passes"] == 3
    assert stats.loc["A", "completed"] == 2
    assert stats.loc["A", "completion_pct"] == 66.7
    assert stats.loc["B", "passes"] == 1
    assert stats.loc["B", "completed"] == 0

def test_sorted_by_passes():
    assert list(pass_stats(make_events())["player_name"]) == ["A", "B"]