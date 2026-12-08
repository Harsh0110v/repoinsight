import pandas as pd
import pytest

from src.dataset_splitter import DatasetSplitter


@pytest.fixture
def dataset():
    records = []

    priorities = [
        "Low",
        "Medium",
        "High",
        "Critical"
    ]

    for priority in priorities:
        for index in range(20):
            records.append({
                "issue_id": len(records) + 1,
                "combined_text": (
                    f"{priority} example issue {index}"
                ),
                "ground_truth_priority": priority
            })

    return pd.DataFrame(records)


def test_split_preserves_records(dataset):
    train, test = DatasetSplitter().split_dataset(
        dataset
    )

    assert len(train) + len(test) == len(dataset)


def test_no_overlapping_ids(dataset):
    train, test = DatasetSplitter().split_dataset(
        dataset
    )

    assert set(train["issue_id"]).isdisjoint(
        test["issue_id"]
    )


def test_all_classes_present(dataset):
    train, test = DatasetSplitter().split_dataset(
        dataset
    )

    expected = {
        "Low", "Medium", "High", "Critical"
    }

    assert set(
        train["ground_truth_priority"]
    ) == expected

    assert set(
        test["ground_truth_priority"]
    ) == expected


def test_reproducible_split(dataset):
    splitter = DatasetSplitter()

    train_one, test_one = splitter.split_dataset(
        dataset
    )

    train_two, test_two = splitter.split_dataset(
        dataset
    )

    assert train_one.equals(train_two)
    assert test_one.equals(test_two)


def test_duplicate_text_grouping(dataset):
    dataset.loc[1, "combined_text"] = (
        dataset.loc[0, "combined_text"].upper()
    )

    train, test = DatasetSplitter().split_dataset(
        dataset
    )

    train_texts = set(
        train["combined_text"].str.lower()
    )

    test_texts = set(
        test["combined_text"].str.lower()
    )

    assert train_texts.isdisjoint(test_texts)


def test_duplicate_ids_rejected(dataset):
    dataset.loc[1, "issue_id"] = (
        dataset.loc[0, "issue_id"]
    )

    with pytest.raises(ValueError):
        DatasetSplitter().split_dataset(dataset)


def test_invalid_priority_rejected(dataset):
    dataset.loc[0, "ground_truth_priority"] = (
        "Unknown"
    )

    with pytest.raises(ValueError):
        DatasetSplitter().split_dataset(dataset)


def test_empty_dataset_rejected():
    with pytest.raises(ValueError):
        DatasetSplitter().split_dataset(
            pd.DataFrame()
        )