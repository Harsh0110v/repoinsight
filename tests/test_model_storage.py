import numpy as np
import pandas as pd
import pytest

from src.priority_model import PriorityModel
from src.model_storage import ModelStorage


@pytest.fixture
def trained_model():
    dataframe = pd.DataFrame({
        "combined_text": [
            "documentation typo",
            "new configuration feature",
            "application crash",
            "security vulnerability"
        ],
        "ground_truth_priority": [
            "Low",
            "Medium",
            "High",
            "Critical"
        ]
    })

    model = PriorityModel()
    model.train(dataframe)

    return model


def test_storage_directory_creation(tmp_path):
    directory = tmp_path / "models"

    ModelStorage(directory)

    assert directory.exists()


def test_save_model(tmp_path, trained_model):
    storage = ModelStorage(tmp_path)

    path = storage.save_model(trained_model)

    assert path.exists()
    assert path.name == "priority_model.joblib"


def test_load_model(tmp_path, trained_model):
    storage = ModelStorage(tmp_path)

    storage.save_model(trained_model)

    loaded = storage.load_model()

    assert loaded.is_trained


def test_untrained_model_rejected(tmp_path):
    storage = ModelStorage(tmp_path)

    with pytest.raises(ValueError):
        storage.save_model(PriorityModel())


def test_missing_model(tmp_path):
    storage = ModelStorage(tmp_path)

    with pytest.raises(FileNotFoundError):
        storage.load_model()


def test_prediction_consistency(tmp_path, trained_model):
    storage = ModelStorage(tmp_path)

    texts = [
        "Application crash",
        "Documentation typo"
    ]

    original = trained_model.predict(texts)

    storage.save_model(trained_model)

    loaded = storage.load_model()

    predictions = loaded.predict(texts)

    assert np.array_equal(original, predictions)


def test_probability_consistency(tmp_path, trained_model):
    storage = ModelStorage(tmp_path)

    texts = ["Application crash"]

    original = trained_model.predict_probabilities(
        texts
    )

    storage.save_model(trained_model)

    loaded = storage.load_model()

    probabilities = loaded.predict_probabilities(
        texts
    )

    assert np.allclose(original, probabilities)


def test_class_consistency(tmp_path, trained_model):
    storage = ModelStorage(tmp_path)

    storage.save_model(trained_model)

    loaded = storage.load_model()

    assert np.array_equal(
        trained_model.get_classes(),
        loaded.get_classes()
    )