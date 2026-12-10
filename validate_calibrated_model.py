import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold

from src.dataset_storage import DatasetStorage
from src.research_feature_builder import ResearchFeatureBuilder
from src.custom_algorithm_evaluator import CustomAlgorithmEvaluator
from src.calibrated_priority_model import CalibratedPriorityModel
from src.model_evaluator import ModelEvaluator


def prepare_partition(dataframe, reference_time):
    builder = ResearchFeatureBuilder()

    features = builder.build_features(
        dataframe.reset_index(drop=True),
        reference_time
    )

    algorithm = CustomAlgorithmEvaluator()

    scored = algorithm.predict(features)

    scored["ground_truth_priority"] = (
        features["ground_truth_priority"].to_numpy()
    )

    return scored


def main():
    storage = DatasetStorage("data/processed")

    dataset = storage.load_csv(
        "research", "train"
    )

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

    targets = dataset["ground_truth_priority"]

    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    evaluator = ModelEvaluator()

    results = []

    print("\nCalibrated Priority Model Validation")
    print("-" * 60)

    print("Available training issues:", len(dataset))

    for fold, (train_indices, validation_indices) in enumerate(
        splitter.split(
            dataset,
            targets,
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

        model = CalibratedPriorityModel()
        model.train(train)

        predictions = model.predict(validation)

        metrics = evaluator.evaluate(
            validation["ground_truth_priority"],
            predictions
        )

        results.append({
            "fold": fold,
            **metrics
        })

        print(f"\nFold {fold}")
        print("Training issues:", len(train))
        print("Validation issues:", len(validation))
        print("Accuracy:", round(metrics["accuracy"], 4))
        print("Macro F1:", round(metrics["macro_f1"], 4))

    results = pd.DataFrame(results)

    print("\nCross-Validation Results")
    print("-" * 60)

    print(
        results.round(4).to_string(index=False)
    )

    summary = results.drop(
        columns=["fold"]
    ).agg(["mean", "std"]).T

    print("\nCross-Validation Summary")

    print(summary.round(4).to_string())

    full_training = prepare_partition(
        dataset,
        reference_time
    )

    final_model = CalibratedPriorityModel()
    final_model.train(full_training)

    print("\nLearned Model Coefficients")

    print(
        final_model.get_coefficients()
        .round(4)
        .to_string()
    )

    storage.save_csv(
        results,
        "calibrated",
        "validation"
    )

    storage.save_json(
        results,
        "calibrated",
        "validation"
    )

    print("\nValidation results saved.")


if __name__ == "__main__":
    main()