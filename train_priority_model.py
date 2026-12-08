from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    f1_score,
    confusion_matrix
)

from src.dataset_storage import DatasetStorage
from src.priority_model import PriorityModel
from src.ml_config import PRIORITY_CLASSES


def main():
    storage = DatasetStorage("data/processed")

    train = storage.load_csv(
        "research", "train"
    )

    test = storage.load_csv(
        "research", "test"
    )

    model = PriorityModel()

    print("\nTraining Priority Classification Model")
    print("-" * 60)

    print("Training issues:", len(train))
    print("Testing issues:", len(test))

    model.train(train)

    predictions = model.predict(
        test["combined_text"]
    )

    actual = test["ground_truth_priority"]

    print("\nModel Evaluation")
    print("-" * 60)

    print(
        "Accuracy:",
        round(accuracy_score(actual, predictions), 4)
    )

    print(
        "Balanced accuracy:",
        round(
            balanced_accuracy_score(
                actual, predictions
            ),
            4
        )
    )

    print(
        "Macro F1:",
        round(
            f1_score(
                actual,
                predictions,
                average="macro"
            ),
            4
        )
    )

    print("\nClassification Report")

    print(
        classification_report(
            actual,
            predictions,
            labels=PRIORITY_CLASSES,
            zero_division=0
        )
    )

    print("\nConfusion Matrix")
    print("Class order:", PRIORITY_CLASSES)

    print(
        confusion_matrix(
            actual,
            predictions,
            labels=PRIORITY_CLASSES
        )
    )


if __name__ == "__main__":
    main()  