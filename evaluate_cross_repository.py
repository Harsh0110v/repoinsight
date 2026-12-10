import pandas as pd

from src.dataset_storage import DatasetStorage
from src.priority_model import PriorityModel
from src.calibrated_priority_model import CalibratedPriorityModel
from src.hybrid_priority_model import HybridPriorityModel
from src.model_evaluator import ModelEvaluator
from validate_calibrated_model import prepare_partition


def main():
    storage = DatasetStorage("data/processed")

    dataset = storage.load_csv("research", "train")

    saved_features = storage.load_csv(
        "research_features", "train"
    )

    reference_time = pd.Timestamp(
        saved_features["feature_reference_time"].iloc[0]
    )

    dataset["repository_name"] = (
        dataset["repository_owner"]
        + "/"
        + dataset["repository"]
    )

    repositories = sorted(
        dataset["repository_name"].unique()
    )

    evaluator = ModelEvaluator()

    results = []

    print("\nCross-Repository Generalization")
    print("-" * 60)

    for repository in repositories:
        train = dataset[
            dataset["repository_name"] != repository
        ].copy()

        test = dataset[
            dataset["repository_name"] == repository
        ].copy()

        train_texts = (
            train["combined_text"]
            .str.lower()
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

        test_texts = (
            test["combined_text"]
            .str.lower()
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

        train = train[
            ~train_texts.isin(set(test_texts))
        ].copy()

        train = prepare_partition(
            train, reference_time
        )

        test = prepare_partition(
            test, reference_time
        )

        print(f"\nHeld-out repository: {repository}")

        print("Training issues:", len(train))
        print("Testing issues:", len(test))

        print("\nTesting class distribution:")

        print(
            test["ground_truth_priority"].value_counts()
        )

        text_model = PriorityModel()
        text_model.train(train)

        numerical_model = CalibratedPriorityModel()
        numerical_model.train(train)

        hybrid_model = HybridPriorityModel()
        hybrid_model.train(train)

        predictions = {
            "Text Only": text_model.predict(
                test["combined_text"]
            ),
            "Numerical Only": numerical_model.predict(
                test
            ),
            "Hybrid": hybrid_model.predict(
                test
            )
        }

        for name, predicted in predictions.items():
            metrics = evaluator.evaluate(
                test["ground_truth_priority"],
                predicted
            )

            results.append({
                "held_out_repository": repository,
                "model": name,
                "training_issues": len(train),
                "testing_issues": len(test),
                "actual_class_count": (
                    test["ground_truth_priority"].nunique()
                ),
                **metrics
            })

            print(f"\n{name}")

            print(
                f"Accuracy: {metrics['accuracy']:.4f}"
            )

            print(
                f"Macro F1: {metrics['macro_f1']:.4f}"
            )

            print(
                evaluator.get_classification_report(
                    test["ground_truth_priority"],
                    predicted
                )
            )

    results = pd.DataFrame(results)

    print("\nCross-Repository Results")
    print("-" * 60)

    columns = [
        "held_out_repository",
        "model",
        "accuracy",
        "balanced_accuracy",
        "macro_f1"
    ]

    print(
        results[columns]
        .round(4)
        .to_string(index=False)
    )

    storage.save_csv(
        results, "research", "cross_repository"
    )

    storage.save_json(
        results, "research", "cross_repository"
    )

    print("\nCross-repository results saved.")


if __name__ == "__main__":
    main()