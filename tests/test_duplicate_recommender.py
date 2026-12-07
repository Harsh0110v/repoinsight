import pandas as pd
import pytest

from src.duplicate_recommender import DuplicateRecommender


def create_issue():
    return {
        "issue_number": 101,
        "matched_issue_number": 102,
        "similarity_score": 0.90,
        "duplicate_level": "Very Strong Match",
        "matched_issue_state": "open"
    }


def test_closed_issue_recommendation():
    issue = create_issue()
    issue["matched_issue_state"] = "closed"

    result = DuplicateRecommender().recommend_action(
        issue
    )

    assert "Review the closed issue" in result


@pytest.mark.parametrize(
    "level, expected",
    [
        ("Very Strong Match", "consolidating"),
        ("Strong Match", "overlapping problems"),
        ("Possible Duplicate", "related issue"),
        ("Not a Candidate", "No duplicate action")
    ]
)
def test_recommendation_levels(level, expected):
    issue = create_issue()
    issue["duplicate_level"] = level

    result = DuplicateRecommender().recommend_action(
        issue
    )

    assert expected in result


def test_explanation_similarity():
    result = DuplicateRecommender().generate_explanation(
        create_issue()
    )

    assert "90.00%" in result


def test_explanation_issue_numbers():
    result = DuplicateRecommender().generate_explanation(
        create_issue()
    )

    assert "#101" in result
    assert "#102" in result


def test_explanation_classification():
    result = DuplicateRecommender().generate_explanation(
        create_issue()
    )

    assert "Very Strong Match" in result


def test_dataset_recommendations():
    dataframe = pd.DataFrame([create_issue()])

    result = DuplicateRecommender().recommend_dataset(
        dataframe
    )

    assert "duplicate_explanation" in result.columns
    assert "duplicate_recommendation" in result.columns


def test_empty_dataset():
    dataframe = pd.DataFrame([create_issue()]).head(0)

    result = DuplicateRecommender().recommend_dataset(
        dataframe
    )

    assert result.empty
    assert "duplicate_explanation" in result.columns
    assert "duplicate_recommendation" in result.columns


def test_original_dataset_unchanged():
    dataframe = pd.DataFrame([create_issue()])
    original = dataframe.copy(deep=True)

    DuplicateRecommender().recommend_dataset(dataframe)

    pd.testing.assert_frame_equal(dataframe, original)