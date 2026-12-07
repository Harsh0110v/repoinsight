import pandas as pd
import pytest

from src.issue_ranker import IssueRanker


def create_dataset():
    return pd.DataFrame({
        "issue_id": [1, 2, 3, 4, 5],
        "state": [
            "open",
            "open",
            "closed",
            "open",
            "open"
        ],
        "priority_score": [90, 50, 100, 70, 70],
        "requires_critical_review": [0, 1, 1, 0, 0]
    })


def test_only_open_issues():
    result = IssueRanker().rank_issues(
        create_dataset()
    )

    assert len(result) == 4
    assert result["state"].eq("open").all()


def test_include_closed_issues():
    result = IssueRanker().rank_issues(
        create_dataset(),
        open_only=False
    )

    assert len(result) == 5


def test_critical_review_precedence():
    result = IssueRanker().rank_issues(
        create_dataset()
    )

    assert result.iloc[0]["issue_id"] == 2


def test_priority_score_order():
    result = IssueRanker().rank_issues(
        create_dataset()
    )

    assert result["issue_id"].tolist() == [
        2, 1, 4, 5
    ]


def test_sequential_ranks():
    result = IssueRanker().rank_issues(
        create_dataset()
    )

    assert result["priority_rank"].tolist() == [
        1, 2, 3, 4
    ]


def test_top_issues_limit():
    result = IssueRanker().get_top_issues(
        create_dataset(),
        limit=2
    )

    assert len(result) == 2


def test_invalid_limit():
    with pytest.raises(ValueError):
        IssueRanker().get_top_issues(
            create_dataset(),
            limit=0
        )


def test_original_dataset_unchanged():
    dataframe = create_dataset()

    IssueRanker().rank_issues(dataframe)

    assert "priority_rank" not in dataframe.columns


def test_missing_score_ranked_last():
    dataframe = create_dataset()

    dataframe.loc[
        dataframe["issue_id"] == 1,
        "priority_score"
    ] = None

    result = IssueRanker().rank_issues(dataframe)

    assert result.iloc[-1]["issue_id"] == 1