import pandas as pd
import pytest

from src.duplicate_classifier import DuplicateClassifier


@pytest.mark.parametrize(
    "score, expected",
    [
        (0.00, "Not a Candidate"),
        (0.49, "Not a Candidate"),
        (0.50, "Possible Duplicate"),
        (0.69, "Possible Duplicate"),
        (0.70, "Strong Match"),
        (0.84, "Strong Match"),
        (0.85, "Very Strong Match"),
        (1.00, "Very Strong Match")
    ]
)
def test_classification_boundaries(score, expected):
    classifier = DuplicateClassifier()

    assert classifier.classify_similarity(score) == expected


@pytest.mark.parametrize(
    "score",
    [-0.1, 1.1, float("nan"), float("inf")]
)
def test_invalid_similarity(score):
    with pytest.raises(ValueError):
        DuplicateClassifier().classify_similarity(score)


def test_dataset_classification():
    dataframe = pd.DataFrame({
        "similarity_score": [0.20, 0.55, 0.75, 0.95]
    })

    result = DuplicateClassifier().classify_dataset(
        dataframe
    )

    assert result["duplicate_level"].tolist() == [
        "Not a Candidate",
        "Possible Duplicate",
        "Strong Match",
        "Very Strong Match"
    ]


def test_empty_dataset():
    dataframe = pd.DataFrame({
        "similarity_score": []
    })

    result = DuplicateClassifier().classify_dataset(
        dataframe
    )

    assert result.empty
    assert "duplicate_level" in result.columns


def test_original_dataset_unchanged():
    dataframe = pd.DataFrame({
        "similarity_score": [0.85]
    })

    DuplicateClassifier().classify_dataset(dataframe)

    assert "duplicate_level" not in dataframe.columns