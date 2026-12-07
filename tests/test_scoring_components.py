import pandas as pd
import pytest

from src.severity_scorer import SeverityScorer
from src.engagement_scorer import EngagementScorer
from src.temporal_scorer import TemporalScorer
from src.repository_scorer import RepositoryScorer


def test_severity_normalization():
    dataframe = pd.DataFrame({
        "severity_score": [1, 4],
        "is_security": [0, 0]
    })

    result = SeverityScorer().calculate_score(
        dataframe
    )

    assert result["normalized_severity"].tolist() == [
        0, 1
    ]


def test_critical_review_flag():
    dataframe = pd.DataFrame({
        "severity_score": [1, 4],
        "is_security": [0, 0]
    })

    result = SeverityScorer().calculate_score(
        dataframe
    )

    assert result["requires_critical_review"].tolist() == [
        0, 1
    ]


def test_security_review_flag():
    dataframe = pd.DataFrame({
        "severity_score": [2],
        "is_security": [1]
    })

    result = SeverityScorer().calculate_score(
        dataframe
    )

    assert result.iloc[0]["requires_critical_review"] == 1


def test_engagement_scoring():
    dataframe = pd.DataFrame({
        "weighted_engagement": [0, 50, 100]
    })

    result = EngagementScorer().calculate_score(
        dataframe
    )

    assert result["normalized_engagement"].tolist() == [
        0, 1, 1
    ]


def test_age_scoring():
    dataframe = pd.DataFrame({
        "issue_age_days": [0, 365, 500],
        "days_since_update": [0, 0, 0]
    })

    result = TemporalScorer().calculate_score(
        dataframe
    )

    assert result["normalized_age"].tolist() == [
        0, 1, 1
    ]


def test_inactivity_scoring():
    dataframe = pd.DataFrame({
        "issue_age_days": [100, 100, 100],
        "days_since_update": [0, 45, 90]
    })

    result = TemporalScorer().calculate_score(
        dataframe
    )

    assert result["normalized_inactivity"].tolist() == [
        0, 0.5, 1
    ]


def test_repository_scoring():
    dataframe = pd.DataFrame({
        "repo_open_issue_ratio": [0, 1],
        "repo_avg_engagement": [0, 50]
    })

    result = RepositoryScorer().calculate_score(
        dataframe
    )

    assert result["normalized_repository"].tolist() == (
        pytest.approx([0, 1])
    )


def test_repository_backlog_contribution():
    dataframe = pd.DataFrame({
        "repo_open_issue_ratio": [1],
        "repo_avg_engagement": [0]
    })

    result = RepositoryScorer().calculate_score(
        dataframe
    )

    assert result.iloc[0]["normalized_repository"] == (
        pytest.approx(0.6)
    )