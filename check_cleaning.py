from src.dataset_storage import DatasetStorage
from src.data_cleaner import DataCleaner
from src.data_quality import DataQuality


def main():
    storage = DatasetStorage()
    cleaner = DataCleaner()
    quality = DataQuality()

    raw_dataset = storage.load_csv(
        "combined",
        "repositories"
    )

    cleaned_dataset = cleaner.clean_dataset(
        raw_dataset
    )

    before = quality.analyze(raw_dataset)
    after = quality.analyze(cleaned_dataset)

    print("\nData Cleaning Results")
    print("-" * 50)

    print("Original rows:", len(raw_dataset))
    print("Cleaned rows:", len(cleaned_dataset))

    print(
        "Removed rows:",
        len(raw_dataset) - len(cleaned_dataset)
    )

    print(
        "Duplicate issues:",
        after["duplicate_issues"]
    )

    print("\nMissing values comparison")
    print("-" * 50)

    for column in raw_dataset.columns:
        old_count = before["missing_values"][column]
        new_count = after["missing_values"][column]

        print(f"{column}: {old_count} -> {new_count}")

    print("\nCleaned dataset shape:", cleaned_dataset.shape)


if __name__ == "__main__":
    main()