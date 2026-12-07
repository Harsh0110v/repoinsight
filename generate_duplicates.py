from src.dataset_storage import DatasetStorage
from src.duplicate_pipeline import DuplicatePipeline
from src.duplicate_config import MINIMUM_SIMILARITY


def main():
    storage = DatasetStorage("data/processed")

    dataframe = storage.load_csv(
        "features",
        "repositories"
    )

    pipeline = DuplicatePipeline()

    duplicates = pipeline.run(dataframe)

    csv_path = storage.save_csv(
        duplicates,
        "duplicates",
        "repositories"
    )

    json_path = storage.save_json(
        duplicates,
        "duplicates",
        "repositories"
    )

    print("\nDuplicate Dataset Summary")
    print("-" * 60)

    print("Analyzed issues:", len(dataframe))
    print("Potential duplicate pairs:", len(duplicates))
    print("Dataset shape:", duplicates.shape)
    print("Similarity threshold:", MINIMUM_SIMILARITY)

    print("\nDuplicate Classification")
    print(duplicates["duplicate_level"].value_counts())

    print("\nDuplicate Candidates")
    print("-" * 60)

    columns = [
        "repository",
        "issue_number",
        "matched_issue_number",
        "similarity_score",
        "duplicate_level"
    ]

    print(
        duplicates[columns].to_string(index=False)
    )

    print("\nExported Files")
    print("-" * 60)

    print(csv_path)
    print(json_path)


if __name__ == "__main__":
    main()