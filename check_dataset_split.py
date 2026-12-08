import pandas as pd

from src.dataset_storage import DatasetStorage
from src.dataset_splitter import DatasetSplitter


def normalize_texts(dataset):
    return set(
        dataset["combined_text"]
        .str.lower()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def main():
    storage = DatasetStorage("data/processed")

    dataset = storage.load_csv(
        "research_cleaned",
        "repositories"
    )

    splitter = DatasetSplitter()

    train, test = splitter.split_dataset(dataset)

    print("\nDataset Split Summary")
    print("-" * 60)

    print("Total issues:", len(dataset))
    print("Training issues:", len(train))
    print("Testing issues:", len(test))

    print(
        "Training percentage:",
        round(len(train) / len(dataset) * 100, 2)
    )

    print(
        "Testing percentage:",
        round(len(test) / len(dataset) * 100, 2)
    )

    print("\nPriority Distribution")

    distribution = pd.DataFrame({
        "Training": train[
            "ground_truth_priority"
        ].value_counts(),

        "Testing": test[
            "ground_truth_priority"
        ].value_counts()
    })

    print(distribution)

    print("\nTraining Repository Distribution")
    print(train["repository"].value_counts())

    print("\nTesting Repository Distribution")
    print(test["repository"].value_counts())

    overlapping_ids = set(
        train["issue_id"]
    ).intersection(test["issue_id"])

    overlapping_texts = normalize_texts(
        train
    ).intersection(normalize_texts(test))

    print("\nData Leakage Checks")
    print("Overlapping issue IDs:", len(overlapping_ids))
    print("Overlapping texts:", len(overlapping_texts))

    if overlapping_ids or overlapping_texts:
        raise ValueError("Dataset overlap detected.")

    storage.save_csv(train, "research", "train")
    storage.save_csv(test, "research", "test")

    storage.save_json(train, "research", "train")
    storage.save_json(test, "research", "test")

    print("\nTraining and testing datasets saved.")


if __name__ == "__main__":
    main()