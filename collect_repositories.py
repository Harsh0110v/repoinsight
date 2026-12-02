from src.repository_collector import RepositoryCollector
from src.dataset_storage import DatasetStorage


def main():
    repository_urls = [
        "https://github.com/pallets/flask",
        "https://github.com/psf/requests",
        "https://github.com/fastapi/fastapi"
    ]

    collector = RepositoryCollector()
    storage = DatasetStorage()

    print("Collecting repository datasets...")

    dataframe, results = collector.collect_repositories(
        repository_urls,
        max_pages=5
    )

    print("\nCollection Results")
    print("-" * 50)

    for result in results:
        print("Repository:", result["repository"])
        print("Status:", result["status"])
        print("Issues:", result["issues"])

        if "error" in result:
            print("Error:", result["error"])

        print("-" * 50)

    if dataframe.empty:
        print("No data collected.")
        return

    csv_path = storage.save_csv(
        dataframe,
        "combined",
        "repositories"
    )

    json_path = storage.save_json(
        dataframe,
        "combined",
        "repositories"
    )

    print("\nCombined Dataset")
    print("-" * 50)

    print("Repositories:", dataframe[
        ["repository_owner", "repository"]
    ].drop_duplicates().shape[0])

    print("Total rows:", dataframe.shape[0])
    print("Total columns:", dataframe.shape[1])
    print("Duplicate issues:", dataframe["issue_id"].duplicated().sum())

    print("\nIssues per repository:")

    print(
        dataframe.groupby(
            ["repository_owner", "repository"]
        ).size().to_string()
    )

    print("\nCSV saved:", csv_path)
    print("JSON saved:", json_path)


if __name__ == "__main__":
    main()