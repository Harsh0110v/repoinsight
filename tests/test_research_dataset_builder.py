import pandas as pd
import pytest

from src.research_dataset_builder import ResearchDatasetBuilder


@pytest.fixture
def builder():
    return ResearchDatasetBuilder()


def test_remove_flutter_priority(builder):
    issue = {
        "repository_owner": "flutter",
        "repository": "flutter",
        "labels": ["P0", "bug", "framework"]
    }

    assert builder.remove_priority_labels(issue) == [
        "bug", "framework"
    ]


def test_remove_angular_priority(builder):
    issue = {
        "repository_owner": "angular",
        "repository": "angular",
        "labels": ["P4", "documentation"]
    }

    assert builder.remove_priority_labels(issue) == [
        "documentation"
    ]


def test_remove_kubernetes_priority(builder):
    issue = {
        "repository_owner": "kubernetes",
        "repository": "kubernetes",
        "labels": [
            "priority/critical-urgent",
            "kind/bug"
        ]
    }

    assert builder.remove_priority_labels(issue) == [
        "kind/bug"
    ]


def test_case_insensitive_removal(builder):
    issue = {
        "repository_owner": "flutter",
        "repository": "flutter",
        "labels": ["p0", "bug"]
    }

    assert builder.remove_priority_labels(issue) == [
        "bug"
    ]


def test_empty_labels(builder):
    issue = {
        "repository_owner": "flutter",
        "repository": "flutter",
        "labels": []
    }

    assert builder.remove_priority_labels(issue) == []


def test_multiple_priority_labels(builder):
    issue = {
        "repository_owner": "flutter",
        "repository": "flutter",
        "labels": ["P0", "P1", "bug"]
    }

    assert builder.remove_priority_labels(issue) == [
        "bug"
    ]


def test_original_labels_unchanged(builder):
    issue = {
        "repository_owner": "flutter",
        "repository": "flutter",
        "labels": ["P0", "bug"]
    }

    builder.remove_priority_labels(issue)

    assert issue["labels"] == ["P0", "bug"]


def test_research_dataset_preparation(builder, monkeypatch):
    dataframe = pd.DataFrame({
        "issue_id": [1, 2, 3, 4],
        "repository_owner": ["flutter"] * 4,
        "repository": ["flutter"] * 4,
        "combined_text": [
            "Application crashes",
            "Conflicting issue",
            "Unlabeled issue",
            ""
        ],
        "labels": [
            ["P0", "bug"],
            ["P0", "P1"],
            ["bug"],
            ["P2"]
        ]
    })

    monkeypatch.setattr(
        builder.cleaner,
        "run",
        lambda data: data.copy()
    )

    result = builder.build_dataset(dataframe)

    assert len(result) == 1
    assert result.iloc[0]["issue_id"] == 1
    assert result.iloc[0]["ground_truth_priority"] == "Critical"
    assert result.iloc[0]["labels"] == ["bug"]
    assert result.iloc[0]["labels_count"] == 1