import pandas as pd

from src.timestamp_processor import TimestampProcessor


def test_valid_timestamps():
    dataframe = pd.DataFrame({
        "created_at": ["2026-01-01T10:00:00Z"],
        "updated_at": ["2026-01-02T10:00:00Z"],
        "closed_at": ["2026-01-03T10:00:00Z"]
    })

    result = TimestampProcessor().process_timestamps(
        dataframe
    )

    assert isinstance(
        result.iloc[0]["created_at"],
        pd.Timestamp
    )


def test_missing_closure_timestamp():
    dataframe = pd.DataFrame({
        "created_at": ["2026-01-01T10:00:00Z"],
        "updated_at": ["2026-01-02T10:00:00Z"],
        "closed_at": [None]
    })

    result = TimestampProcessor().process_timestamps(
        dataframe
    )

    assert pd.isna(result.iloc[0]["closed_at"])


def test_invalid_timestamp():
    dataframe = pd.DataFrame({
        "created_at": ["invalid"],
        "updated_at": ["invalid"],
        "closed_at": ["invalid"]
    })

    result = TimestampProcessor().process_timestamps(
        dataframe
    )

    assert result.isna().all().all()


def test_utc_timezone():
    dataframe = pd.DataFrame({
        "created_at": ["2026-01-01T10:00:00Z"],
        "updated_at": ["2026-01-02T10:00:00Z"],
        "closed_at": [None]
    })

    result = TimestampProcessor().process_timestamps(
        dataframe
    )

    assert str(result["created_at"].dt.tz) == "UTC"