import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold

from src.dataset_storage import DatasetStorage
from src.calibrated_priority_model import CalibratedPriorityModel
from src.ablation_config import ABLATION_EXPERIMENTS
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

    print("\nMulti-Factor Ablation Study")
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

        print(f"\nProcessing fold {fold}")

        for name, features in ABLATION_EXPERIMENTS.items():
            model = CalibratedPriorityModel()
            model.features = features.copy()

            model.train(train)

            predictions = model.predict(validation)

            metrics = evaluator.evaluate(
                validation["ground_truth_priority"],
                predictions
            )

            results.append({
                "experiment": name,
                "fold": fold,
                "feature_count": len(features),
                **metrics
            })

    results = pd.DataFrame(results)

    summary = results.groupby("experiment").agg(
        feature_count=("feature_count", "first"),
        mean_accuracy=("accuracy", "mean"),
        mean_balanced_accuracy=("balanced_accuracy", "mean"),
        mean_macro_f1=("macro_f1", "mean"),
        std_macro_f1=("macro_f1", "std")
    ).reset_index()

    baseline = summary.loc[
        summary["experiment"] == "All Factors",
        "mean_macro_f1"
    ].iloc[0]

    summary["f1_difference"] = (
        summary["mean_macro_f1"] - baseline
    )

    summary = summary.sort_values(
        "mean_macro_f1",
        ascending=False
    )

    print("\nAblation Study Results")
    print("-" * 60)

    print(summary.round(4).to_string(index=False))

    storage.save_csv(
        results, "ablation", "folds"
    )

    storage.save_csv(
        summary, "ablation", "summary"
    )

    storage.save_json(
        summary, "ablation", "summary"
    )

    print("\nAblation results saved.")


if __name__ == "__main__":
    main()