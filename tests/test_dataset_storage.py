import pandas as pd
import pytest

from src.dataset_storage import DatasetStorage


@pytest.fixture
def sample_dataset():
    return pd.DataFrame([
        {
            "issue_id": 1,
            "title": "Application crashes",
            "state": "open",
            "labels": ["bug", "security"]
        },
        {
            "issue_id": 2,
            "title": "Update documentation",
            "state": "closed",
            "labels": ["docs"]
        }
    ])


def test_create_storage_directory(tmp_path):
    directory = tmp_path / "datasets"

    DatasetStorage(directory)

    assert directory.exists()


def test_generate_csv_filename(tmp_path):
    storage = DatasetStorage(tmp_path)

    filename = storage.generate_filename(
        "pallets", "flask", "csv"
    )

    assert filename == "pallets_flask_issues.csv"


def test_generate_json_filename(tmp_path):
    storage = DatasetStorage(tmp_path)

    filename = storage.generate_filename(
        "pallets", "flask", "json"
    )

    assert filename == "pallets_flask_issues.json"


def test_invalid_extension(tmp_path):
    storage = DatasetStorage(tmp_path)

    with pytest.raises(ValueError):
        storage.generate_filename(
            "pallets", "flask", "xml"
        )


def test_save_csv(tmp_path, sample_dataset):
    storage = DatasetStorage(tmp_path)

    file_path = storage.save_csv(
        sample_dataset, "test", "repo"
    )

    assert file_path.exists()
    assert file_path.suffix == ".csv"


def test_save_json(tmp_path, sample_dataset):
    storage = DatasetStorage(tmp_path)

    file_path = storage.save_json(
        sample_dataset, "test", "repo"
    )

    assert file_path.exists()
    assert file_path.suffix == ".json"


def test_load_csv(tmp_path, sample_dataset):
    storage = DatasetStorage(tmp_path)

    storage.save_csv(sample_dataset, "test", "repo")

    result = storage.load_csv("test", "repo")

    pd.testing.assert_frame_equal(
        result,
        sample_dataset,
        check_dtype=False
    )


def test_load_json(tmp_path, sample_dataset):
    storage = DatasetStorage(tmp_path)

    storage.save_json(sample_dataset, "test", "repo")

    result = storage.load_json("test", "repo")

    pd.testing.assert_frame_equal(
        result,
        sample_dataset,
        check_dtype=False
    )


def test_missing_csv_file(tmp_path):
    storage = DatasetStorage(tmp_path)

    with pytest.raises(FileNotFoundError):
        storage.load_csv("missing", "repo")


def test_missing_json_file(tmp_path):
    storage = DatasetStorage(tmp_path)

    with pytest.raises(FileNotFoundError):
        storage.load_json("missing", "repo")


def test_labels_preserved(tmp_path, sample_dataset):
    storage = DatasetStorage(tmp_path)

    storage.save_csv(sample_dataset, "test", "repo")

    result = storage.load_csv("test", "repo")

    assert isinstance(result.iloc[0]["labels"], list)
    assert result.iloc[0]["labels"] == ["bug", "security"]


def test_original_dataset_unchanged(tmp_path, sample_dataset):
    storage = DatasetStorage(tmp_path)

    storage.save_csv(sample_dataset, "test", "repo")

    assert isinstance(
        sample_dataset.iloc[0]["labels"],
        list
    )