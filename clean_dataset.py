from src.dataset_storage import DatasetStorage
from src.cleaning_pipeline import CleaningPipeline
from src.data_quality import DataQuality


def main():
    raw_storage = DatasetStorage("data/raw")
    processed_storage = DatasetStorage("data/processed")

    pipeline = CleaningPipeline()
    quality = DataQuality()

    raw_dataset = raw_storage.load_csv(
        "combined",
        "repositories"
    )

    cleaned_dataset = pipeline.run(raw_dataset)

    report = quality.analyze(cleaned_dataset)

    csv_path = processed_storage.save_csv(
        cleaned_dataset,
        "cleaned",
        "repositories"
    )

    json_path = processed_storage.save_json(
        cleaned_dataset,
        "cleaned",
        "repositories"
    )

    print("\nData Cleaning Summary")
    print("-" * 50)

    print("Original rows:", len(raw_dataset))
    print("Cleaned rows:", len(cleaned_dataset))

    print(
        "Removed rows:",
        len(raw_dataset) - len(cleaned_dataset)
    )

    print("Original columns:", raw_dataset.shape[1])
    print("Cleaned columns:", cleaned_dataset.shape[1])
    print("Duplicate issues:", report["duplicate_issues"])

    print("\nMissing values:")
    print("-" * 50)

    for column, count in report["missing_values"].items():
        print(f"{column}: {count}")

    print("\nIssue states:")
    print(cleaned_dataset["state"].value_counts())

    print("\nCSV saved:", csv_path)
    print("JSON saved:", json_path)


if __name__ == "__main__":
    main()