import pandas as pd

from src.dataset_storage import DatasetStorage
from src.feature_pipeline import FeaturePipeline


def main():
    storage = DatasetStorage("data/processed")
    pipeline = FeaturePipeline()

    cleaned_dataset = storage.load_csv(
        "cleaned",
        "repositories"
    )

    reference_time = pd.Timestamp.now(tz="UTC")

    feature_dataset = pipeline.run(
        cleaned_dataset,
        reference_time=reference_time
    )

    feature_dataset["feature_reference_time"] = (
        reference_time.isoformat()
    )

    csv_path = storage.save_csv(
        feature_dataset,
        "features",
        "repositories"
    )

    json_path = storage.save_json(
        feature_dataset,
        "features",
        "repositories"
    )

    print("\nFeature Dataset Summary")
    print("-" * 50)

    print("Total issues:", len(feature_dataset))
    print("Total columns:", feature_dataset.shape[1])
    print("Engineered features:", 29)

    print(
        "Duplicate issues:",
        feature_dataset["issue_id"].duplicated().sum()
    )

    print("Reference time:", reference_time)

    print("\nSeverity Distribution")
    print("-" * 50)

    print(
        feature_dataset["severity_score"]
        .value_counts()
        .sort_index()
    )

    print("\nCSV saved:", csv_path)
    print("JSON saved:", json_path)


if __name__ == "__main__":
    main()