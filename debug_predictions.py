from collections import Counter

from src.model_storage import ModelStorage
from src.dataset_storage import DatasetStorage
from dashboard.services.prediction_service import PredictionService
from src.model_evaluator import ModelEvaluator


def main():
    storage = DatasetStorage("data/processed")

    test_data = storage.load_csv("research", "test")

    model = ModelStorage().load_model()

    service = PredictionService()

    print("\nSaved Model Verification")
    print("-" * 60)

    print("Model classes:", model.get_classes())

    predictions = model.predict(
        test_data["combined_text"].tolist()
    )

    print("\nPrediction distribution:")

    for priority, count in Counter(predictions).items():
        print(f"{priority}: {count}")

    evaluator = ModelEvaluator()

    metrics = evaluator.evaluate(
        test_data["ground_truth_priority"],
        predictions
    )

    print("\nModel performance:")

    for metric, value in metrics.items():
        print(f"{metric}: {value:.4f}")

    examples = [
        (
            "Fix documentation typo",
            "Incorrect spelling in the installation guide."
        ),
        (
            "Application crashes during startup",
            "The application crashes when loading configuration files."
        ),
        (
            "Critical security vulnerability",
            "Unauthenticated users can access sensitive data."
        ),
        (
            "Add dark mode support",
            "Introduce an optional dark theme for the application."
        ),
        (
            "Production service unavailable",
            "The production server fails to start and all users "
            "are unable to access the application."
        ),
        (
            "Data loss during database migration",
            "Existing customer records are permanently deleted "
            "when the database migration runs."
        )
    ]

    print("\nDashboard Prediction Verification")
    print("=" * 60)

    for title, description in examples:
        result = service.predict_text(
            title,
            description
        )

        print(f"\nTitle: {title}")
        print(f"Prediction: {result['prediction']}")
        print(
            f"Highest probability: "
            f"{result['confidence']:.2%}"
        )

        print(
            result["distribution"].to_string(
                index=False
            )
        )

        print("-" * 60)


if __name__ == "__main__":
    main()