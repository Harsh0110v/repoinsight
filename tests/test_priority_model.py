import numpy as np
import pandas as pd
import pytest

from src.priority_model import PriorityModel


@pytest.fixture
def training_dataset():
    return pd.DataFrame({
        "combined_text": [
            "documentation spelling typo",
            "minor documentation improvement",
            "add configuration option",
            "implement requested feature",
            "application crashes during startup",
            "application crashes repeatedly",
            "security vulnerability data loss",
            "critical production outage"
        ],
        "ground_truth_priority": [
            "Low",
            "Low",
            "Medium",
            "Medium",
            "High",
            "High",
            "Critical",
            "Critical"
        ]
    })


@pytest.fixture
def trained_model(training_dataset):
    model = PriorityModel()
    model.train(training_dataset)

    return model


def test_initial_model_state():
    assert not PriorityModel().is_trained


def test_model_training(trained_model):
    assert trained_model.is_trained


def test_prediction_before_training():
    with pytest.raises(ValueError):
        PriorityModel().predict(["Example issue"])


def test_probabilities_before_training():
    with pytest.raises(ValueError):
        PriorityModel().predict_probabilities(
            ["Example issue"]
        )


def test_classes_before_training():
    with pytest.raises(ValueError):
        PriorityModel().get_classes()


def test_prediction_count(trained_model):
    predictions = trained_model.predict([
        "Application crashes",
        "Documentation typo"
    ])

    assert len(predictions) == 2


def test_valid_prediction(trained_model):
    predictions = trained_model.predict([
        "Application crashes"
    ])

    assert predictions[0] in {
        "Low", "Medium", "High", "Critical"
    }


def test_probability_shape(trained_model):
    probabilities = (
        trained_model.predict_probabilities([
            "Application crashes",
            "Documentation typo"
        ])
    )

    assert probabilities.shape == (2, 4)


def test_probability_sum(trained_model):
    probabilities = (
        trained_model.predict_probabilities([
            "Application crashes"
        ])
    )

    assert np.allclose(
        probabilities.sum(axis=1), 1.0
    )


def test_model_classes(trained_model):
    assert set(trained_model.get_classes()) == {
        "Low", "Medium", "High", "Critical"
    }