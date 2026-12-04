import pandas as pd

from src.temporal_features import TemporalFeatures


def create_dataset():
    return pd.DataFrame({
        "created_at": ["2026-01-01T00:00:00Z"],
        "updated_at": ["2026-01-10T00:00:00Z"],
        "closed_at": [None],
        "state": ["open"]
    })


def generate_features(dataframe):
    return TemporalFeatures().generate_features(
        dataframe,
        reference_time="2026-02-01T00:00:00Z"
    )


def test_issue_age():
    result = generate_features(create_dataset())

    assert result.iloc[0]["issue_age_days"] == 31


def test_days_since_update():
    result = generate_features(create_dataset())

    assert result.iloc[0]["days_since_update"] == 22


def test_open_issue_resolution_time():
    result = generate_features(create_dataset())

    assert pd.isna(
        result.iloc[0]["resolution_time_days"]
    )


def test_closed_issue_resolution_time():
    dataframe = create_dataset()

    dataframe["closed_at"] = "2026-01-05T00:00:00Z"
    dataframe["state"] = "closed"

    result = generate_features(dataframe)

    assert result.iloc[0]["resolution_time_days"] == 4


def test_stale_issue():
    dataframe = create_dataset()

    dataframe["updated_at"] = "2026-01-01T00:00:00Z"

    result = generate_features(dataframe)

    assert result.iloc[0]["is_stale"] == 1


def test_active_issue():
    result = generate_features(create_dataset())

    assert result.iloc[0]["is_stale"] == 0


def test_closed_issue_not_stale():
    dataframe = create_dataset()

    dataframe["state"] = "closed"
    dataframe["updated_at"] = "2026-01-01T00:00:00Z"

    result = generate_features(dataframe)

    assert result.iloc[0]["is_stale"] == 0