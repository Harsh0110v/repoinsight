import pandas as pd

from src.feature_pipeline import FeaturePipeline


def create_dataset():
    return pd.DataFrame([
        {
            "repository_owner": "test",
            "repository": "repo",
            "issue_id": 1,
            "issue_number": 10,
            "title": "Application crashes",
            "body": "Unexpected error during startup",
            "state": "open",
            "author": "user",
            "created_at": "2026-01-01T00:00:00Z",
            "updated_at": "2026-01-10T00:00:00Z",
            "closed_at": None,
            "comments_count": 5,
            "reactions_count": 2,
            "labels": ["bug"],
            "labels_count": 1,
            "assignees_count": 1,
            "author_association": "NONE",
            "locked": False,
            "url": "https://github.com/test/repo/issues/10",
            "clean_title": "Application crashes",
            "clean_body": "Unexpected error during startup",
            "combined_text": (
                "Application crashes Unexpected error during startup"
            )
        }
    ])


def run_pipeline(dataframe):
    return FeaturePipeline().run(
        dataframe,
        reference_time="2026-02-01T00:00:00Z"
    )


def test_pipeline_dimensions():
    result = run_pipeline(create_dataset())

    assert result.shape == (1, 51)


def test_generated_feature_count():
    dataframe = create_dataset()
    result = run_pipeline(dataframe)

    new_features = set(result.columns) - set(dataframe.columns)

    assert len(new_features) == 29


def test_temporal_features():
    result = run_pipeline(create_dataset())

    assert result.iloc[0]["issue_age_days"] == 31
    assert result.iloc[0]["days_since_update"] == 22


def test_engagement_features():
    result = run_pipeline(create_dataset())

    assert result.iloc[0]["total_engagement"] == 7
    assert result.iloc[0]["weighted_engagement"] == 9


def test_text_features():
    result = run_pipeline(create_dataset())

    assert result.iloc[0]["title_word_count"] == 2
    assert result.iloc[0]["body_word_count"] == 4
    assert result.iloc[0]["contains_error"] == 1


def test_severity_features():
    result = run_pipeline(create_dataset())

    assert result.iloc[0]["severity_score"] == 3
    assert result.iloc[0]["is_bug"] == 1


def test_repository_features():
    result = run_pipeline(create_dataset())

    assert result.iloc[0]["repo_issue_count"] == 1
    assert result.iloc[0]["repo_open_issue_ratio"] == 1


def test_missing_resolution_time():
    result = run_pipeline(create_dataset())

    assert pd.isna(
        result.iloc[0]["resolution_time_days"]
    )


def test_original_dataset_unchanged():
    dataframe = create_dataset()

    run_pipeline(dataframe)

    assert dataframe.shape == (1, 22)
    assert "severity_score" not in dataframe.columns


def test_reproducible_features():
    dataframe = create_dataset()

    first = run_pipeline(dataframe)
    second = run_pipeline(dataframe)

    pd.testing.assert_frame_equal(first, second)