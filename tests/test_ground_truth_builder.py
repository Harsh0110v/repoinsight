import pandas as pd
import pytest

from src.ground_truth_builder import GroundTruthBuilder


@pytest.fixture
def builder():
    return GroundTruthBuilder()


@pytest.mark.parametrize(
    "label,expected",
    [
        ("P0", "Critical"),
        ("P1", "High"),
        ("P2", "Medium"),
        ("P3", "Low")
    ]
)
def test_flutter_priorities(builder, label, expected):
    assert builder.extract_priority(
        [label], "flutter/flutter"
    ) == expected


def test_angular_p4(builder):
    assert builder.extract_priority(
        ["P4"], "angular/angular"
    ) == "Low"


@pytest.mark.parametrize(
    "label,expected",
    [
        ("priority/critical-urgent", "Critical"),
        ("priority/important-soon", "High"),
        ("priority/important-longterm", "Medium"),
        ("priority/backlog", "Low"),
        ("priority/awaiting-more-evidence", "Low")
    ]
)
def test_kubernetes_priorities(
    builder, label, expected
):
    assert builder.extract_priority(
        [label], "kubernetes/kubernetes"
    ) == expected


def test_case_insensitive_label(builder):
    assert builder.extract_priority(
        ["p0"], "flutter/flutter"
    ) == "Critical"


def test_unlabeled_issue(builder):
    assert builder.extract_priority(
        ["bug"], "flutter/flutter"
    ) == "Unlabeled"


def test_empty_labels(builder):
    assert builder.extract_priority([]) == "Unlabeled"


def test_invalid_labels(builder):
    assert builder.extract_priority(None) == "Unlabeled"


def test_conflicting_labels(builder):
    assert builder.extract_priority(
        ["P0", "P1"], "flutter/flutter"
    ) == "Conflicting"


def test_equivalent_labels(builder):
    assert builder.extract_priority(
        ["P3", "P4"], "angular/angular"
    ) == "Low"


def test_filter_valid_issues(builder):
    dataframe = pd.DataFrame({
        "repository_owner": ["flutter"] * 3,
        "repository": ["flutter"] * 3,
        "labels": [
            ["P0"],
            ["bug"],
            ["P0", "P1"]
        ]
    })

    result = builder.get_labeled_dataset(dataframe)

    assert len(result) == 1
    assert result.iloc[0][
        "ground_truth_priority"
    ] == "Critical"