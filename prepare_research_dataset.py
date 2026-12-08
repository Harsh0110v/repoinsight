import pandas as pd

from src.dataset_storage import DatasetStorage
from src.research_dataset_builder import (
    ResearchDatasetBuilder
)


def main():
    raw_storage = DatasetStorage("data/raw")

    processed_storage = DatasetStorage(
        "data/processed"
    )

    raw_dataset = raw_storage.load_csv(
        "research",
        "repositories"
    )

    builder = ResearchDatasetBuilder()

    dataset = builder.build_dataset(raw_dataset)

    if dataset.empty:
        print("No valid research issues found.")
        return

    print("\nResearch Dataset Preparation")
    print("-" * 60)

    print("Original shape:", raw_dataset.shape)
    print("Prepared shape:", dataset.shape)

    print(
        "Removed records:",
        len(raw_dataset) - len(dataset)
    )

    print(
        "Duplicate issue IDs:",
        dataset["issue_id"].duplicated().sum()
    )

    print("\nPriority Distribution")

    print(
        dataset["ground_truth_priority"].value_counts()
    )

    print("\nRepository and Priority Distribution")

    print(
        pd.crosstab(
            dataset["repository"],
            dataset["ground_truth_priority"]
        )
    )

    csv_path = processed_storage.save_csv(
        dataset,
        "research_cleaned",
        "repositories"
    )

    json_path = processed_storage.save_json(
        dataset,
        "research_cleaned",
        "repositories"
    )

    print("\nExported Files")
    print(csv_path)
    print(json_path)


if __name__ == "__main__":
    main()