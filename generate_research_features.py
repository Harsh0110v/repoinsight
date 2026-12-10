import pandas as pd

from src.dataset_storage import DatasetStorage
from src.research_feature_builder import (
    ResearchFeatureBuilder
)


def main():
    storage = DatasetStorage("data/processed")

    train = storage.load_csv("research", "train")
    test = storage.load_csv("research", "test")

    builder = ResearchFeatureBuilder()

    reference_time = pd.Timestamp.now(tz="UTC")

    train_features = builder.build_features(
        train,
        reference_time
    )

    test_features = builder.build_features(
        test,
        reference_time
    )

    print("\nResearch Feature Engineering")
    print("-" * 60)

    print("Reference time:", reference_time)

    print("\nTraining Dataset")
    print("Original shape:", train.shape)
    print("Feature shape:", train_features.shape)

    print("\nTesting Dataset")
    print("Original shape:", test.shape)
    print("Feature shape:", test_features.shape)

    columns = [
        "severity_score",
        "weighted_engagement",
        "issue_age_days",
        "days_since_update",
        "repo_open_issue_ratio"
    ]

    print("\nTesting Feature Statistics")

    print(
        test_features[columns]
        .describe()
        .round(4)
    )

    print("\nMissing Feature Values")

    print(
        test_features[columns].isna().sum()
    )

    storage.save_csv(
        train_features,
        "research_features",
        "train"
    )

    storage.save_csv(
        test_features,
        "research_features",
        "test"
    )

    storage.save_json(
        train_features,
        "research_features",
        "train"
    )

    storage.save_json(
        test_features,
        "research_features",
        "test"
    )

    print("\nResearch features saved successfully.")


if __name__ == "__main__":
    main()