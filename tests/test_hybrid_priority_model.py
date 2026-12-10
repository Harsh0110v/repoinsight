import numpy as np
import pandas as pd
import pytest

from src.hybrid_priority_model import HybridPriorityModel
from src.calibrated_config import CALIBRATED_FEATURES


@pytest.fixture
def dataset():
    return pd.DataFrame({
        "combined_text": [
            "Documentation typo",
            "Update installation guide",
            "Add configuration feature",
            "Improve logging support",
            "Application crashes",
            "Memory leak detected",
            "Critical security vulnerability",
            "Production data loss"
        ],
        "normalized_severity": [
            0.1, 0.1, 0.3, 0.4,
            0.7, 0.8, 1.0, 1.0
        ],
        "normalized_engagement": [
            0.1, 0.2, 0.3, 0.4,
            0.5, 0.6, 0.8, 0.9
        ],
        "normalized_age": [
            0.8, 0.9, 0.5, 0.6,
            0.3, 0.4, 0.1, 0.2
        ],
        "normalized_inactivity": [
            0.8, 0.9, 0.6, 0.5,
            0.4, 0.3, 0.2, 0.1
        ],
        "normalized_repository": [
            0.3, 0.3, 0.4, 0.4,
            0.5, 0.5, 0.6, 0.6
        ],
        "ground_truth_priority": [
            "Low", "Low",
            "Medium", "Medium",
            "High", "High",
            "Critical", "Critical"
        ]
    })


@pytest.fixture
def trained_model(dataset):
    model = HybridPriorityModel()

    model.train(dataset)

    return model


def test_initial_state():
    assert not HybridPriorityModel().is_trained


def test_training(trained_model):
    assert trained_model.is_trained


def test_prediction_before_training(dataset):
    with pytest.raises(ValueError):
        HybridPriorityModel().predict(dataset)


def test_probability_before_training(dataset):
    with pytest.raises(ValueError):
        HybridPriorityModel().predict_probabilities(
            dataset
        )


def test_classes_before_training():
    with pytest.raises(ValueError):
        HybridPriorityModel().get_classes()


def test_missing_text_column(dataset):
    dataset = dataset.drop(
        columns=["combined_text"]
    )

    with pytest.raises(ValueError):
        HybridPriorityModel().train(dataset)


def test_missing_numerical_column(dataset):
    dataset = dataset.drop(
        columns=["normalized_age"]
    )

    with pytest.raises(ValueError):
        HybridPriorityModel().train(dataset)


def test_invalid_numerical_value(dataset):
    dataset.loc[0, "normalized_age"] = np.nan

    with pytest.raises(ValueError):
        HybridPriorityModel().train(dataset)


def test_invalid_numerical_range(dataset):
    dataset.loc[0, "normalized_age"] = 1.5

    with pytest.raises(ValueError):
        HybridPriorityModel().train(dataset)


def test_missing_priority_class(dataset):
    dataset = dataset[
        dataset["ground_truth_priority"] != "Critical"
    ]

    with pytest.raises(ValueError):
        HybridPriorityModel().train(dataset)


def test_prediction_count(trained_model, dataset):
    predictions = trained_model.predict(dataset)

    assert len(predictions) == len(dataset)


def test_valid_predictions(trained_model, dataset):
    predictions = trained_model.predict(dataset)

    assert set(predictions).issubset({
        "Low", "Medium", "High", "Critical"
    })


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


def test_model_classes(trained_model):
    assert set(trained_model.get_classes()) == {
        "Low", "Medium", "High", "Critical"
    }


def test_target_not_required(trained_model, dataset):
    features = dataset.drop(
        columns=["ground_truth_priority"]
    )

    predictions = trained_model.predict(features)

    assert len(predictions) == len(dataset)


def test_feature_columns(dataset):
    model = HybridPriorityModel()

    features = model.prepare_features(dataset)

    assert list(features.columns) == [
        "combined_text",
        *CALIBRATED_FEATURES
    ]


def test_original_dataset_unchanged(dataset):
    original = dataset.copy(deep=True)

    model = HybridPriorityModel()

    model.train(dataset)

    pd.testing.assert_frame_equal(
        dataset,
        original
    )