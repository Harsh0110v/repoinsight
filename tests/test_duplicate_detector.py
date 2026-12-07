import pandas as pd
import pytest

from src.duplicate_detector import DuplicateDetector


def create_dataset():
    return pd.DataFrame({
        "repository_owner": ["test"] * 5,
        "repository": ["app", "app", "app", "app", "other"],
        "issue_id": [1, 2, 3, 4, 5],
        "issue_number": [101, 102, 103, 104, 105],
        "title": [
            "Application crashes during login",
            "Application crashes during login",
            "Update installation documentation",
            "Application crashes during login",
            "Application crashes during login"
        ],
        "combined_text": [
            "Application crashes during login",
            "Application crashes during login",
            "Update installation documentation",
            "Application crashes during login",
            "Application crashes during login"
        ],
        "state": [
            "open", "closed", "open", "closed", "open"
        ],
        "url": [
            f"https://github.com/test/app/issues/{i}"
            for i in range(101, 106)
        ]
    })


def test_duplicate_detection():
    result = DuplicateDetector().detect_duplicates(
        create_dataset()
    )

    assert len(result) == 2


def test_identical_text_similarity():
    result = DuplicateDetector().detect_duplicates(
        create_dataset()
    )

    assert result.iloc[0]["similarity_score"] == (
        pytest.approx(1)
    )


def test_no_self_matches():
    result = DuplicateDetector().detect_duplicates(
        create_dataset()
    )

    assert (
        result["issue_id"] != result["matched_issue_id"]
    ).all()


def test_no_repeated_pairs():
    result = DuplicateDetector().detect_duplicates(
        create_dataset()
    )

    pairs = [
        tuple(sorted([first, second]))
        for first, second in zip(
            result["issue_id"],
            result["matched_issue_id"]
        )
    ]

    assert len(pairs) == len(set(pairs))


def test_no_cross_repository_matches():
    result = DuplicateDetector().detect_duplicates(
        create_dataset()
    )

    assert 5 not in result["issue_id"].tolist()
    assert 5 not in result["matched_issue_id"].tolist()


def test_closed_pairs_excluded():
    dataframe = create_dataset()
    dataframe["state"] = "closed"

    result = DuplicateDetector().detect_duplicates(
        dataframe
    )

    assert result.empty


def test_open_issue_is_primary():
    dataframe = create_dataset().iloc[::-1]

    result = DuplicateDetector().detect_duplicates(
        dataframe
    )

    assert result["issue_id"].eq(1).all()


def test_single_issue():
    dataframe = create_dataset().head(1)

    result = DuplicateDetector().detect_duplicates(
        dataframe
    )

    assert result.empty


def test_empty_dataset():
    dataframe = create_dataset().head(0)

    result = DuplicateDetector().detect_duplicates(
        dataframe
    )

    assert result.empty
    assert result.shape[1] == 12


def test_empty_vocabulary():
    dataframe = create_dataset()
    dataframe["combined_text"] = ""

    result = DuplicateDetector().detect_duplicates(
        dataframe
    )

    assert result.empty


@pytest.mark.parametrize("threshold", [0, -0.5, 1.5])
def test_invalid_threshold(threshold):
    with pytest.raises(ValueError):
        DuplicateDetector().detect_duplicates(
            create_dataset(),
            threshold=threshold
        )


def test_similarity_threshold():
    result = DuplicateDetector().detect_duplicates(
        create_dataset(),
        threshold=0.85
    )

    assert result["similarity_score"].ge(0.85).all()


def test_original_dataset_unchanged():
    dataframe = create_dataset()
    original = dataframe.copy(deep=True)

    DuplicateDetector().detect_duplicates(dataframe)

    pd.testing.assert_frame_equal(dataframe, original)