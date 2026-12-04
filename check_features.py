from src.dataset_storage import DatasetStorage
from src.feature_pipeline import FeaturePipeline


def main():
    storage = DatasetStorage("data/processed")
    pipeline = FeaturePipeline()

    cleaned_dataset = storage.load_csv(
        "cleaned",
        "repositories"
    )

    feature_dataset = pipeline.run(cleaned_dataset)

    new_features = [
        column
        for column in feature_dataset.columns
        if column not in cleaned_dataset.columns
    ]

    print("\nFeature Engineering Summary")
    print("-" * 50)

    print("Original rows:", len(cleaned_dataset))
    print("Feature dataset rows:", len(feature_dataset))

    print("Original columns:", cleaned_dataset.shape[1])
    print("Total columns:", feature_dataset.shape[1])
    print("New features:", len(new_features))

    print(
        "Duplicate issues:",
        feature_dataset["issue_id"].duplicated().sum()
    )

    print("\nGenerated Features")
    print("-" * 50)

    for number, feature in enumerate(new_features, start=1):
        print(f"{number}. {feature}")

    print("\nMissing Feature Values")
    print("-" * 50)

    print(
        feature_dataset[new_features]
        .isna()
        .sum()
        .to_string()
    )

    print("\nSeverity Distribution")
    print("-" * 50)

    print(
        feature_dataset["severity_score"]
        .value_counts()
        .sort_index()
    )

    print("\nSample Feature Data")
    print("-" * 50)

    selected_columns = [
        "issue_number",
        "repository",
        "issue_age_days",
        "engagement_score",
        "severity_score",
        "repo_open_issue_ratio"
    ]

    print(
        feature_dataset[selected_columns]
        .head(10)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()