import pandas as pd

from src.data_quality import DataQuality


def create_dataset():
    return pd.DataFrame([
        {
            "issue_id": 1,
            "title": "Application crashes",
            "body": "",
            "state": "open",
            "labels": ["bug"],
            "repository_owner": "test",
            "repository": "repo"
        },
        {
            "issue_id": 1,
            "title": "Application crashes",
            "body": None,
            "state": "closed",
            "labels": [],
            "repository_owner": "test",
            "repository": "repo"
        }
    ])


def test_dataset_dimensions():
    report = DataQuality().analyze(create_dataset())

    assert report["total_rows"] == 2
    assert report["total_columns"] == 7


def test_duplicate_detection():
    report = DataQuality().analyze(create_dataset())

    assert report["duplicate_issues"] == 1


def test_missing_values():
    report = DataQuality().analyze(create_dataset())

    assert report["missing_values"]["body"] == 2


def test_empty_labels():
    report = DataQuality().analyze(create_dataset())

    assert report["empty_labels"] == 1


def test_state_distribution():
    report = DataQuality().analyze(create_dataset())

    assert report["state_distribution"]["open"] == 1
    assert report["state_distribution"]["closed"] == 1


def test_repository_distribution():
    report = DataQuality().analyze(create_dataset())

    assert report["repository_distribution"][("test", "repo")] == 2