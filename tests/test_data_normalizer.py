import pandas as pd

from src.data_normalizer import DataNormalizer


def test_normalize_labels():
    result = DataNormalizer().normalize_labels(
        ["Bug", " SECURITY ", "Docs"]
    )

    assert result == ["bug", "security", "docs"]


def test_duplicate_labels():
    result = DataNormalizer().normalize_labels(
        ["bug", "Bug", "BUG"]
    )

    assert result == ["bug"]


def test_invalid_labels():
    assert DataNormalizer().normalize_labels(None) == []


def test_empty_labels():
    result = DataNormalizer().normalize_labels(
        ["", " ", None]
    )

    assert result == []


def test_negative_counts():
    dataframe = pd.DataFrame({
        "comments_count": [-5],
        "reactions_count": [-2],
        "labels_count": [-1],
        "assignees_count": [-3]
    })

    result = DataNormalizer().normalize_numerical_columns(
        dataframe
    )

    assert result.iloc[0].sum() == 0


def test_missing_counts():
    dataframe = pd.DataFrame({
        "comments_count": [None],
        "reactions_count": [None],
        "labels_count": [None],
        "assignees_count": [None]
    })

    result = DataNormalizer().normalize_numerical_columns(
        dataframe
    )

    assert result.iloc[0].sum() == 0


def test_normalize_dataset():
    dataframe = pd.DataFrame({
        "labels": [["Bug", "bug", "Security"]],
        "labels_count": [3],
        "state": [" OPEN "],
        "author_association": ["member"],
        "comments_count": ["5"],
        "reactions_count": ["2"],
        "assignees_count": ["1"]
    })

    result = DataNormalizer().normalize_dataset(dataframe)

    assert result.iloc[0]["labels"] == ["bug", "security"]
    assert result.iloc[0]["labels_count"] == 2
    assert result.iloc[0]["state"] == "open"
    assert result.iloc[0]["author_association"] == "MEMBER"
    assert result.iloc[0]["comments_count"] == 5