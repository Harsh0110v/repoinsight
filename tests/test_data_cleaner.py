import pandas as pd

from src.data_cleaner import DataCleaner


def test_remove_invalid_ids():
    dataframe = pd.DataFrame({
        "issue_id": [1, None, "invalid"],
        "title": ["Valid issue", "Missing ID", "Invalid ID"]
    })

    result = DataCleaner().remove_invalid_issues(dataframe)

    assert len(result) == 1


def test_remove_empty_titles():
    dataframe = pd.DataFrame({
        "issue_id": [1, 2, 3],
        "title": ["Valid title", "", None]
    })

    result = DataCleaner().remove_invalid_issues(dataframe)

    assert len(result) == 1


def test_remove_duplicates():
    dataframe = pd.DataFrame({
        "issue_id": [1, 1, 2],
        "title": ["First", "Duplicate", "Second"]
    })

    result = DataCleaner().remove_duplicates(dataframe)

    assert len(result) == 2


def test_missing_body():
    dataframe = pd.DataFrame({
        "body": [None],
        "author": ["user"],
        "author_association": ["NONE"],
        "labels": [[]]
    })

    result = DataCleaner().handle_missing_values(dataframe)

    assert result.iloc[0]["body"] == ""


def test_missing_author():
    dataframe = pd.DataFrame({
        "body": [""],
        "author": [None],
        "author_association": [None],
        "labels": [[]]
    })

    result = DataCleaner().handle_missing_values(dataframe)

    assert result.iloc[0]["author"] == "unknown"
    assert result.iloc[0]["author_association"] == "NONE"


def test_invalid_labels():
    dataframe = pd.DataFrame({
        "body": [""],
        "author": ["user"],
        "author_association": ["NONE"],
        "labels": [None]
    })

    result = DataCleaner().handle_missing_values(dataframe)

    assert result.iloc[0]["labels"] == []