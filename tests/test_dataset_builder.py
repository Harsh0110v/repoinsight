from unittest.mock import patch

import pandas as pd

from src.dataset_builder import DatasetBuilder


def test_build_dataset():
    builder = DatasetBuilder()

    issues = [
        {"id": 1, "title": "First issue"},
        {"id": 2, "title": "Second issue"}
    ]

    with patch.object(
        builder.collector,
        "collect_issues",
        return_value=issues
    ):
        dataframe = builder.build_dataset("test", "repo")

    assert isinstance(dataframe, pd.DataFrame)
    assert dataframe.shape == (2, 19)


def test_repository_information():
    builder = DatasetBuilder()

    with patch.object(
        builder.collector,
        "collect_issues",
        return_value=[{"id": 1}]
    ):
        dataframe = builder.build_dataset("pallets", "flask")

    assert dataframe.iloc[0]["repository_owner"] == "pallets"
    assert dataframe.iloc[0]["repository"] == "flask"


def test_empty_dataset():
    builder = DatasetBuilder()

    with patch.object(
        builder.collector,
        "collect_issues",
        return_value=[]
    ):
        dataframe = builder.build_dataset("test", "repo")

    assert dataframe.empty
    assert dataframe.shape == (0, 19)


def test_dataset_columns():
    builder = DatasetBuilder()

    with patch.object(
        builder.collector,
        "collect_issues",
        return_value=[{"id": 1}]
    ):
        dataframe = builder.build_dataset("test", "repo")

    assert "title" in dataframe.columns
    assert "body" in dataframe.columns
    assert "labels" in dataframe.columns
    assert "comments_count" in dataframe.columns
    assert "reactions_count" in dataframe.columns


def test_collection_parameters():
    builder = DatasetBuilder()

    with patch.object(
        builder.collector,
        "collect_issues",
        return_value=[]
    ) as mock_collect:
        builder.build_dataset(
            "test",
            "repo",
            state="open",
            max_pages=3
        )

    mock_collect.assert_called_once_with(
        "test",
        "repo",
        state="open",
        max_pages=3
    )