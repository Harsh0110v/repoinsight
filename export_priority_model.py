from src.dataset_storage import DatasetStorage
from src.priority_model import PriorityModel
from src.model_storage import ModelStorage


def main():
    storage = DatasetStorage("data/processed")

    train = storage.load_csv(
        "research", "train"
    )

    model = PriorityModel()
    model.train(train)

    model_storage = ModelStorage()

    path = model_storage.save_model(model)

    print("\nModel Export")
    print("-" * 60)

    print("Training issues:", len(train))
    print("Model saved:", path)

    loaded_model = model_storage.load_model()

    examples = [
        "Application crashes during startup",
        "Fix typo in documentation",
        "Critical security vulnerability allows data loss",
        "Add support for a new configuration option"
    ]

    original_predictions = model.predict(examples)

    loaded_predictions = loaded_model.predict(
        examples
    )

    if list(original_predictions) != list(
        loaded_predictions
    ):
        raise RuntimeError(
            "Model verification failed."
        )

    print("Model verification: PASSED")

    print("\nSample Predictions")

    for text, prediction in zip(
        examples,
        loaded_predictions
    ):
        print(f"\nIssue: {text}")
        print(f"Predicted priority: {prediction}")


if __name__ == "__main__":
    main()