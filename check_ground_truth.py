from src.dataset_storage import DatasetStorage
from src.ground_truth_builder import GroundTruthBuilder


def main():
    storage = DatasetStorage("data/processed")

    dataframe = storage.load_csv(
        "features",
        "repositories"
    )

    builder = GroundTruthBuilder()

    result = builder.build_dataset(dataframe)

    labeled = builder.get_labeled_dataset(
        dataframe
    )

    print("\nGround Truth Analysis")
    print("-" * 60)

    print("Total issues:", len(result))
    print("Candidate labeled issues:", len(labeled))

    print("\nGround Truth Distribution")

    print(
        result["ground_truth_priority"].value_counts()
    )

    if labeled.empty:
        print(
            "\nNo explicit priority labels found."
        )
        return

    print("\nLabeled Issue Samples")

    columns = [
        "repository",
        "issue_number",
        "title",
        "labels",
        "ground_truth_priority"
    ]

    print(
        labeled[columns].head(10).to_string(
            index=False
        )
    )


if __name__ == "__main__":
    main()