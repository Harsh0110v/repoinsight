from src.dataset_storage import DatasetStorage
from src.custom_algorithm_evaluator import (
    CustomAlgorithmEvaluator
)
from src.model_evaluator import ModelEvaluator


def main():
    storage = DatasetStorage("data/processed")

    dataset = storage.load_csv(
        "research_features",
        "test"
    )

    algorithm = CustomAlgorithmEvaluator()
    evaluator = ModelEvaluator()

    scored, metrics = algorithm.evaluate(dataset)

    actual = scored["ground_truth_priority"]
    predictions = scored["priority_level"]

    print("\nCustom Multi-Factor Algorithm Evaluation")
    print("-" * 60)

    print("Testing issues:", len(scored))

    print("\nEvaluation Metrics")

    for name, value in metrics.items():
        print(f"{name}: {value:.4f}")

    print("\nClassification Report")

    print(
        evaluator.get_classification_report(
            actual,
            predictions
        )
    )

    print("\nConfusion Matrix")
    print("Class order: Low, Medium, High, Critical")

    print(
        evaluator.get_confusion_matrix(
            actual,
            predictions
        )
    )

    print("\nPriority Score Statistics")

    print(
        scored["priority_score"]
        .describe()
        .round(4)
    )

    print("\nPredicted Priority Distribution")

    print(predictions.value_counts())

    print("\nCritical Review Analysis")

    critical = scored[
        scored["ground_truth_priority"] == "Critical"
    ]

    flagged = scored[
        scored["requires_critical_review"] == 1
    ]

    critical_flagged = critical[
        critical["requires_critical_review"] == 1
    ]

    print("Actual critical issues:", len(critical))
    print("Total issues flagged:", len(flagged))
    print("Critical issues flagged:", len(critical_flagged))

    recall = (
        len(critical_flagged) / len(critical)
        if len(critical) else 0
    )

    precision = (
        len(critical_flagged) / len(flagged)
        if len(flagged) else 0
    )

    print("Critical review recall:", round(recall, 4))
    print("Critical review precision:", round(precision, 4))

    storage.save_csv(
        scored,
        "research",
        "custom_evaluation"
    )

    storage.save_json(
        scored,
        "research",
        "custom_evaluation"
    )

    print("\nEvaluation results saved.")


if __name__ == "__main__":
    main()