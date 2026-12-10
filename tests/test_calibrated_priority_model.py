import numpy as np
import pandas as pd
import pytest

from src.calibrated_config import CALIBRATED_FEATURES
from src.calibrated_priority_model import (
    CalibratedPriorityModel
)


@pytest.fixture
def dataset():
    dataframe = pd.DataFrame({
        "normalized_severity": [
            0.1, 0.2, 0.3, 0.4,
            0.6, 0.7, 0.9, 1.0
        ],
        "normalized_engagement": [
            0.2, 0.1, 0.3, 0.4,
            0.5, 0.6, 0.8, 0.9
        ],
        "normalized_age": [
            0.9, 0.8, 0.6, 0.5,
            0.4, 0.3, 0.2, 0.1
        ],
        "normalized_inactivity": [
            0.8, 0.9, 0.5, 0.6,
            0.3, 0.4, 0.1, 0.2
        ],
        "normalized_repository": [
            0.2, 0.3, 0.4, 0.5,
            0.6, 0.7, 0.8, 0.9
        ],
        "ground_truth_priority": [
            "Low", "Low",
            "Medium", "Medium",
            "High", "High",
            "Critical", "Critical"
        ]
    })

    return dataframe


@pytest.fixture
def trained_model(dataset):
    model = CalibratedPriorityModel()
    model.train(dataset)

    return model


def test_initial_state():
    assert not CalibratedPriorityModel().is_trained


def test_training(trained_model):
    assert trained_model.is_trained


def test_prediction_before_training(dataset):
    with pytest.raises(ValueError):
        CalibratedPriorityModel().predict(dataset)


def test_missing_feature(dataset):
    dataset = dataset.drop(
        columns=["normalized_age"]
    )

    with pytest.raises(ValueError):
        CalibratedPriorityModel().train(dataset)


def test_missing_values(dataset):
    dataset.loc[0, "normalized_age"] = np.nan

    with pytest.raises(ValueError):
        CalibratedPriorityModel().train(dataset)


def test_invalid_feature_range(dataset):
    dataset.loc[0, "normalized_age"] = 1.5

    with pytest.raises(ValueError):
        CalibratedPriorityModel().train(dataset)


def test_missing_priority_class(dataset):
    dataset = dataset[
        dataset["ground_truth_priority"] != "Critical"
    ]

    with pytest.raises(ValueError):
        CalibratedPriorityModel().train(dataset)


def test_prediction_count(trained_model, dataset):
    predictions = trained_model.predict(dataset)

    assert len(predictions) == len(dataset)


def test_probability_shape(trained_model, dataset):
    probabilities = trained_model.predict_probabilities(
        dataset
    )

    assert probabilities.shape == (len(dataset), 4)


def test_probability_sum(trained_model, dataset):
    probabilities = trained_model.predict_probabilities(
        dataset
    )

    assert np.allclose(
        probabilities.sum(axis=1),
        1.0
    )


def test_priority_score_range(trained_model, dataset):
    scores = trained_model.calculate_priority_scores(
        dataset
    )

    assert np.all(scores >= 0)
    assert np.all(scores <= 100)


def test_coefficients(trained_model):
    coefficients = trained_model.get_coefficients()

    assert coefficients.shape == (4, 5)

    assert list(coefficients.columns) == (
        CALIBRATED_FEATURES
    )


def test_scored_dataset(trained_model, dataset):
    result = trained_model.score_dataset(dataset)

    assert len(result) == len(dataset)

    assert "calibrated_priority" in result.columns

    assert "calibrated_priority_score" in result.columns

    assert "probability_critical" in result.columns


def test_target_not_required_for_prediction(
    trained_model, dataset
):
    features = dataset.drop(
        columns=["ground_truth_priority"]
    )

    predictions = trained_model.predict(features)

    assert len(predictions) == len(dataset)