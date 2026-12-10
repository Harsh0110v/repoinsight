import pandas as pd

from src.dataset_storage import DatasetStorage
from src.custom_algorithm_evaluator import (
    CustomAlgorithmEvaluator
)


PRIORITY_ORDER = {
    "Low": 1,
    "Medium": 2,
    "High": 3,
    "Critical": 4
}


def main():
    storage = DatasetStorage("data/processed")

    dataset = storage.load_csv(
        "research_features",
        "train"
    )

    algorithm = CustomAlgorithmEvaluator()

    scored, metrics = algorithm.evaluate(dataset)

    scored["actual_priority_numeric"] = (
        scored["ground_truth_priority"]
        .map(PRIORITY_ORDER)
    )

    print("\nPriority Algorithm Diagnostic Analysis")
    print("-" * 60)

    print("Training issues:", len(scored))

    print("\nTraining Evaluation Metrics")

    for name, value in metrics.items():
        print(f"{name}: {value:.4f}")

    print("\nActual Priority Distribution")

    print(
        scored["ground_truth_priority"]
        .value_counts()
    )

    print("\nPredicted Priority Distribution")

    print(
        scored["priority_level"]
        .value_counts()
    )

    factors = [
        "normalized_severity",
        "normalized_engagement",
        "normalized_age",
        "normalized_inactivity",
        "normalized_repository"
    ]

    print("\nFactor Correlation with Actual Priority")

    correlations = scored[
        factors + ["actual_priority_numeric"]
    ].corr(method="spearman")[
        "actual_priority_numeric"
    ].drop("actual_priority_numeric")

    print(correlations.round(4))

    print("\nMean Factor Values by Actual Priority")

    factor_summary = scored.groupby(
        "ground_truth_priority"
    )[factors].mean()

    print(
        factor_summary.reindex(
            PRIORITY_ORDER.keys()
        ).round(4).to_string()
    )

    print("\nPriority Score Distribution by Actual Class")

    score_summary = scored.groupby(
        "ground_truth_priority"
    )["priority_score"].agg([
        "count",
        "mean",
        "median",
        "min",
        "max",
        "std"
    ])

    print(
        score_summary.reindex(
            PRIORITY_ORDER.keys()
        ).round(4).to_string()
    )

    print("\nActual vs Predicted Priority")

    print(
        pd.crosstab(
            scored["ground_truth_priority"],
            scored["priority_level"]
        ).reindex(
            index=PRIORITY_ORDER.keys(),
            columns=PRIORITY_ORDER.keys(),
            fill_value=0
        )
    )

    print("\nOverall Score Correlation")

    correlation = scored[
        "priority_score"
    ].corr(
        scored["actual_priority_numeric"],
        method="spearman"
    )

    print("Spearman correlation:", round(correlation, 4))

    print("\nDiagnostic analysis completed.")


if __name__ == "__main__":
    main()