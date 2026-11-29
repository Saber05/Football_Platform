import numpy as np
import pandas as pd

from fp.kpis.minutes import per_30_tip, player_minutes


def fake_player(pid, total):
    return {
        "id": pid,
        "short_name": f"P{pid}",
        "team_id": 1,
        "number": pid,
        "player_role": {"position_group": "Midfield"},
        "birthday": "2000-01-01",
        "playing_time": {"total": total},
    }


def test_unused_sub_is_excluded():
    match = {
        "players": [
            fake_player(1, {"minutes_played": 90.0, "minutes_tip": 40.0, "minutes_otip": 45.0}),
            fake_player(2, None),  # unused substitute
        ]
    }
    df = player_minutes(match)
    assert list(df["player_id"]) == [1]
    assert df.loc[0, "minutes_tip"] == 40.0


def test_per_30_tip():
    result = per_30_tip(pd.Series([20, 5]), pd.Series([40.0, 0.0]))
    assert result[0] == 15.0  # 20 passes in 40 min of possession -> 15 per 30 min
    assert np.isnan(result[1])  # no possession time -> NaN, not a crash
