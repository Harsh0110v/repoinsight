import pytest

from src.model_evaluator import ModelEvaluator


@pytest.fixture
def evaluator():
    return ModelEvaluator()


@pytest.fixture
def actual():
    return [
        "Low",
        "Medium",
        "High",
        "Critical"
    ]


def test_perfect_predictions(evaluator, actual):
    metrics = evaluator.evaluate(actual, actual)

    assert metrics["accuracy"] == 1.0
    assert metrics["macro_f1"] == 1.0
    assert metrics["balanced_accuracy"] == 1.0


def test_incorrect_predictions(evaluator, actual):
    predictions = [
        "Medium",
        "High",
        "Critical",
        "Low"
    ]

    metrics = evaluator.evaluate(
        actual, predictions
    )

    assert metrics["accuracy"] == 0.0
    assert metrics["macro_f1"] == 0.0


def test_partial_accuracy(evaluator, actual):
    predictions = [
        "Low",
        "Medium",
        "Low",
        "Low"
    ]

    metrics = evaluator.evaluate(
        actual, predictions
    )

    assert metrics["accuracy"] == 0.5


def test_metric_names(evaluator, actual):
    metrics = evaluator.evaluate(actual, actual)

    assert set(metrics.keys()) == {
        "accuracy",
        "balanced_accuracy",
        "macro_precision",
        "macro_recall",
        "macro_f1",
        "weighted_f1"
    }


def test_metric_ranges(evaluator, actual):
    metrics = evaluator.evaluate(
        actual,
        ["Low"] * 4
    )

    for value in metrics.values():
        assert 0 <= value <= 1


def test_classification_report(evaluator, actual):
    report = evaluator.get_classification_report(
        actual, actual
    )

    for priority in actual:
        assert priority in report


def test_confusion_matrix_shape(evaluator, actual):
    matrix = evaluator.get_confusion_matrix(
        actual, actual
    )

    assert matrix.shape == (4, 4)


def test_confusion_matrix_total(evaluator, actual):
    matrix = evaluator.get_confusion_matrix(
        actual, actual
    )

    assert matrix.sum() == len(actual)


def test_confusion_matrix_diagonal(evaluator, actual):
    matrix = evaluator.get_confusion_matrix(
        actual, actual
    )

    assert list(matrix.diagonal()) == [1, 1, 1, 1]


def test_mismatched_prediction_length(evaluator, actual):
    with pytest.raises(ValueError):
        evaluator.evaluate(actual, ["Low"])