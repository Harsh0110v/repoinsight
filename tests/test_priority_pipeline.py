import pandas as pd
import pytest

from src.priority_pipeline import PriorityPipeline


def create_dataset():
    return pd.DataFrame({
        "issue_id": [1, 2, 3],
        "state": ["open", "open", "closed"],
        "severity_score": [4, 2, 3],
        "is_security": [1, 0, 0],
        "weighted_engagement": [50, 10, 20],
        "issue_age_days": [365, 30, 180],
        "days_since_update": [90, 10, 45],
        "repo_open_issue_ratio": [0.5, 0.5, 0.5],
        "repo_avg_engagement": [10, 10, 10]
    })


def test_pipeline_preserves_rows():
    result = PriorityPipeline().run(
        create_dataset()
    )

    assert len(result) == 3


def test_pipeline_generated_columns():
    dataframe = create_dataset()

    result = PriorityPipeline().run(dataframe)

    assert result.shape[1] == dataframe.shape[1] + 16


def test_priority_score_range():
    result = PriorityPipeline().run(
        create_dataset()
    )

    assert result["priority_score"].between(
        0, 100
    ).all()


def test_priority_classification():
    result = PriorityPipeline().run(
        create_dataset()
    )

    assert result.iloc[0]["priority_level"] == "Critical"


def test_critical_review_flag():
    result = PriorityPipeline().run(
        create_dataset()
    )

    assert result.iloc[0]["requires_critical_review"] == 1


def test_score_contributions():
    result = PriorityPipeline().run(
        create_dataset()
    )

    columns = [
        "severity_contribution",
        "engagement_contribution",
        "age_contribution",
        "inactivity_contribution",
        "repository_contribution"
    ]

    expected_scores = (
        result[columns].sum(axis=1).round(2)
    )

    assert result["priority_score"].tolist() == (
        pytest.approx(expected_scores.tolist())
    )


def test_priority_explanation():
    result = PriorityPipeline().run(
        create_dataset()
    )

    assert "Priority score:" in (
        result.iloc[0]["priority_explanation"]
    )


def test_recommended_action():
    result = PriorityPipeline().run(
        create_dataset()
    )

    assert "Review immediately" in (
        result.iloc[0]["recommended_action"]
    )


def test_closed_issue_action():
    result = PriorityPipeline().run(
        create_dataset()
    )

    assert result.iloc[2]["recommended_action"] == (
        "Retain for historical analysis."
    )


def test_rank_open_issues():
    result = PriorityPipeline().rank_open_issues(
        create_dataset()
    )

    assert len(result) == 2
    assert result["state"].eq("open").all()


def test_ranking_order():
    result = PriorityPipeline().rank_open_issues(
        create_dataset()
    )

    assert result["issue_id"].tolist() == [1, 2]
    assert result["priority_rank"].tolist() == [1, 2]


def test_missing_feature_handling():
    dataframe = create_dataset()
    dataframe.loc[0, "issue_age_days"] = None

    result = PriorityPipeline().run(dataframe)

    assert pd.isna(result.iloc[0]["priority_score"])
    assert result.iloc[0]["priority_level"] == "Unknown"


def test_original_dataset_unchanged():
    dataframe = create_dataset()
    original = dataframe.copy(deep=True)

    PriorityPipeline().run(dataframe)

    pd.testing.assert_frame_equal(dataframe, original)


def test_reproducible_results():
    dataframe = create_dataset()

    first = PriorityPipeline().run(dataframe)
    second = PriorityPipeline().run(dataframe)

    pd.testing.assert_frame_equal(first, second)