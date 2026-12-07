import pandas as pd
import pytest

from src.priority_scorer import PriorityScorer


def create_dataset():
    return pd.DataFrame({
        "severity_score": [4],
        "is_security": [1],
        "weighted_engagement": [50],
        "issue_age_days": [365],
        "days_since_update": [90],
        "repo_open_issue_ratio": [1],
        "repo_avg_engagement": [50]
    })


def test_maximum_priority_score():
    result = PriorityScorer().calculate_score(
        create_dataset()
    )

    assert result.iloc[0]["priority_score"] == 100


def test_minimum_priority_score():
    dataframe = create_dataset()

    dataframe["severity_score"] = 1
    dataframe["is_security"] = 0
    dataframe["weighted_engagement"] = 0
    dataframe["issue_age_days"] = 0
    dataframe["days_since_update"] = 0
    dataframe["repo_open_issue_ratio"] = 0
    dataframe["repo_avg_engagement"] = 0

    result = PriorityScorer().calculate_score(
        dataframe
    )

    assert result.iloc[0]["priority_score"] == 0


def test_severity_contribution():
    result = PriorityScorer().calculate_score(
        create_dataset()
    )

    assert result.iloc[0]["severity_contribution"] == 40


def test_engagement_contribution():
    result = PriorityScorer().calculate_score(
        create_dataset()
    )

    assert result.iloc[0]["engagement_contribution"] == 25


def test_age_contribution():
    result = PriorityScorer().calculate_score(
        create_dataset()
    )

    assert result.iloc[0]["age_contribution"] == 15


def test_inactivity_contribution():
    result = PriorityScorer().calculate_score(
        create_dataset()
    )

    assert result.iloc[0]["inactivity_contribution"] == 10


def test_repository_contribution():
    result = PriorityScorer().calculate_score(
        create_dataset()
    )

    assert result.iloc[0]["repository_contribution"] == 10


def test_missing_feature():
    dataframe = create_dataset()
    dataframe["issue_age_days"] = None

    result = PriorityScorer().calculate_score(
        dataframe
    )

    assert pd.isna(result.iloc[0]["priority_score"])


def test_invalid_weights():
    scorer = PriorityScorer()
    scorer.weights["severity"] = 0.9

    with pytest.raises(ValueError):
        scorer.validate_weights()


def test_negative_weights():
    scorer = PriorityScorer()
    scorer.weights["severity"] = -0.4

    with pytest.raises(ValueError):
        scorer.validate_weights()


def test_original_dataset_unchanged():
    dataframe = create_dataset()

    PriorityScorer().calculate_score(dataframe)

    assert "priority_score" not in dataframe.columns