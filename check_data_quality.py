from src.dataset_storage import DatasetStorage
from src.data_quality import DataQuality


def main():
    storage = DatasetStorage()
    quality = DataQuality()

    dataframe = storage.load_csv(
        "combined",
        "repositories"
    )

    report = quality.analyze(dataframe)

    print("\nDataset Quality Report")
    print("-" * 50)

    print("Total rows:", report["total_rows"])
    print("Total columns:", report["total_columns"])
    print("Duplicate issues:", report["duplicate_issues"])
    print("Issues without labels:", report["empty_labels"])

    print("\nMissing values")
    print("-" * 50)

    for column, count in report["missing_values"].items():
        print(f"{column}: {count}")

    print("\nIssue states")
    print("-" * 50)

    for state, count in report["state_distribution"].items():
        print(f"{state}: {count}")

    print("\nRepository distribution")
    print("-" * 50)

    for repository, count in report[
        "repository_distribution"
    ].items():
        owner, name = repository

        print(f"{owner}/{name}: {count}")


if __name__ == "__main__":
    main()