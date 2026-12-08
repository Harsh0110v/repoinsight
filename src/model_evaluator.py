from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from src.ml_config import PRIORITY_CLASSES


class ModelEvaluator:

    def evaluate(self, actual, predictions):
        return {
            "accuracy": accuracy_score(
                actual, predictions
            ),
            "balanced_accuracy": balanced_accuracy_score(
                actual, predictions
            ),
            "macro_precision": precision_score(
                actual,
                predictions,
                average="macro",
                zero_division=0
            ),
            "macro_recall": recall_score(
                actual,
                predictions,
                average="macro",
                zero_division=0
            ),
            "macro_f1": f1_score(
                actual,
                predictions,
                average="macro",
                zero_division=0
            ),
            "weighted_f1": f1_score(
                actual,
                predictions,
                average="weighted",
                zero_division=0
            )
        }

    def get_classification_report(
        self, actual, predictions
    ):
        return classification_report(
            actual,
            predictions,
            labels=PRIORITY_CLASSES,
            zero_division=0
        )

    def get_confusion_matrix(
        self, actual, predictions
    ):
        return confusion_matrix(
            actual,
            predictions,
            labels=PRIORITY_CLASSES
        )