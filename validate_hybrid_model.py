import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold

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

    groups = (
        dataset["combined_text"]
        .str.lower()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    evaluator = ModelEvaluator()

    results = []

    print("\nSupervised Model Cross-Validation")
    print("-" * 60)

    for fold, (train_indices, validation_indices) in enumerate(
        splitter.split(
            dataset,
            dataset["ground_truth_priority"],
            groups=groups
        ),
        start=1
    ):
        train = prepare_partition(
            dataset.iloc[train_indices],
            reference_time
        )

        validation = prepare_partition(
            dataset.iloc[validation_indices],
            reference_time
        )

        text_model = PriorityModel()
        text_model.train(train)

        numerical_model = CalibratedPriorityModel()
        numerical_model.train(train)

        hybrid_model = HybridPriorityModel()
        hybrid_model.train(train)

        predictions = {
            "Text Only": text_model.predict(
                validation["combined_text"]
            ),
            "Numerical Only": numerical_model.predict(
                validation
            ),
            "Hybrid": hybrid_model.predict(
                validation
            )
        }

        print(f"\nFold {fold}")

        for name, predicted in predictions.items():
            metrics = evaluator.evaluate(
                validation["ground_truth_priority"],
                predicted
            )

            results.append({
                "model": name,
                "fold": fold,
                **metrics
            })

            print(
                f"{name}: "
                f"Accuracy={metrics['accuracy']:.4f}, "
                f"Macro F1={metrics['macro_f1']:.4f}"
            )

    results = pd.DataFrame(results)

    summary = results.groupby("model").agg(
        mean_accuracy=("accuracy", "mean"),
        mean_balanced_accuracy=("balanced_accuracy", "mean"),
        mean_macro_f1=("macro_f1", "mean"),
        std_macro_f1=("macro_f1", "std"),
        mean_weighted_f1=("weighted_f1", "mean")
    ).reset_index()

    summary = summary.sort_values(
        "mean_macro_f1",
        ascending=False
    )

    print("\nModel Comparison")
    print("-" * 60)

    print(summary.round(4).to_string(index=False))

    storage.save_csv(
        results, "hybrid", "validation_folds"
    )

    storage.save_csv(
        summary, "hybrid", "validation_summary"
    )

    storage.save_json(
        summary, "hybrid", "validation_summary"
    )

    print("\nValidation results saved.")


if __name__ == "__main__":
    main()