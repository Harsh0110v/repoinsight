import pandas as pd
import pytest

from src.priority_classifier import PriorityClassifier


@pytest.mark.parametrize(
    "score, expected",
    [
        (0, "Low"),
        (34.99, "Low"),
        (35, "Medium"),
        (59.99, "Medium"),
        (60, "High"),
        (79.99, "High"),
        (80, "Critical"),
        (100, "Critical")
    ]
)
def test_priority_boundaries(score, expected):
    classifier = PriorityClassifier()

    assert classifier.classify_score(score) == expected


def test_missing_score():
    classifier = PriorityClassifier()

    assert classifier.classify_score(None) == "Unknown"


def test_negative_score():
    with pytest.raises(ValueError):
        PriorityClassifier().classify_score(-1)


def test_score_above_maximum():
    with pytest.raises(ValueError):
        PriorityClassifier().classify_score(101)


def test_dataset_classification():
    dataframe = pd.DataFrame({
        "priority_score": [20, 45, 70, 90]
    })

    result = PriorityClassifier().classify_dataset(
        dataframe
    )

    assert result["priority_level"].tolist() == [
        "Low",
        "Medium",
        "High",
        "Critical"
    ]