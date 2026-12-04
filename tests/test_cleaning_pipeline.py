import pandas as pd

from src.cleaning_pipeline import CleaningPipeline


def create_dataset():
    return pd.DataFrame([
        {
            "issue_id": 1,
            "title": "Application crashes",
            "body": "Error   during startup",
            "author": None,
            "author_association": "member",
            "labels": ["Bug", "bug"],
            "labels_count": 2,
            "comments_count": 5,
            "reactions_count": 2,
            "assignees_count": 0,
            "state": "OPEN",
            "created_at": "2026-01-01T10:00:00Z",
            "updated_at": "2026-01-02T10:00:00Z",
            "closed_at": None
        }
    ])


def test_complete_pipeline():
    result = CleaningPipeline().run(create_dataset())

    assert len(result) == 1
    assert result.iloc[0]["author"] == "unknown"
    assert result.iloc[0]["labels"] == ["bug"]
    assert result.iloc[0]["labels_count"] == 1
    assert result.iloc[0]["state"] == "open"


def test_pipeline_text_columns():
    result = CleaningPipeline().run(create_dataset())

    assert "clean_title" in result.columns
    assert "clean_body" in result.columns
    assert "combined_text" in result.columns

    assert result.iloc[0]["clean_body"] == (
        "Error during startup"
    )


def test_pipeline_timestamps():
    result = CleaningPipeline().run(create_dataset())

    assert isinstance(
        result.iloc[0]["created_at"],
        pd.Timestamp
    )

    assert pd.isna(result.iloc[0]["closed_at"])


def test_original_dataset_unchanged():
    dataframe = create_dataset()

    CleaningPipeline().run(dataframe)

    assert dataframe.iloc[0]["labels"] == ["Bug", "bug"]
    assert dataframe.iloc[0]["state"] == "OPEN"
    assert "combined_text" not in dataframe.columns