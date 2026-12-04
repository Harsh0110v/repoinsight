import pandas as pd
import pytest

from src.repository_features import RepositoryFeatures


def create_dataset():
    return pd.DataFrame({
        "issue_id": [1, 2, 3, 4],
        "repository_owner": ["test", "test", "test", "other"],
        "repository": ["repo", "repo", "repo", "repo"],
        "state": ["open", "closed", "open", "closed"],
        "comments_count": [2, 4, 6, 8],
        "reactions_count": [1, 2, 3, 4],
        "total_engagement": [3, 6, 9, 12]
    })


def generate_features():
    return RepositoryFeatures().generate_features(
        create_dataset()
    )


def test_repository_issue_count():
    result = generate_features()

    assert result.iloc[0]["repo_issue_count"] == 3


def test_open_issue_count():
    result = generate_features()

    assert result.iloc[0]["repo_open_issue_count"] == 2


def test_closed_issue_count():
    result = generate_features()

    assert result.iloc[0]["repo_closed_issue_count"] == 1


def test_open_issue_ratio():
    result = generate_features()

    assert result.iloc[0]["repo_open_issue_ratio"] == (
        pytest.approx(0.6667)
    )


def test_average_comments():
    result = generate_features()

    assert result.iloc[0]["repo_avg_comments"] == 4


def test_average_reactions():
    result = generate_features()

    assert result.iloc[0]["repo_avg_reactions"] == 2


def test_average_engagement():
    result = generate_features()

    assert result.iloc[0]["repo_avg_engagement"] == 6


def test_repository_separation():
    result = generate_features()

    assert result.iloc[3]["repo_issue_count"] == 1
    assert result.iloc[3]["repo_open_issue_count"] == 0
    assert result.iloc[3]["repo_avg_engagement"] == 12


def test_original_dataset_unchanged():
    dataframe = create_dataset()

    RepositoryFeatures().generate_features(dataframe)

    assert "repo_issue_count" not in dataframe.columns