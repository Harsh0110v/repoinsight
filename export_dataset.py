from src.dataset_builder import DatasetBuilder
from src.dataset_storage import DatasetStorage
from src.url_parser import parse_repository_url
from src.github_client import GitHubAPIError


def main():
    repository_url = input("Enter GitHub repository URL: ")

    try:
        owner, repository = parse_repository_url(repository_url)

        builder = DatasetBuilder()
        storage = DatasetStorage()

        dataframe = builder.build_dataset(
            owner,
            repository,
            max_pages=5
        )

        if dataframe.empty:
            print("No issues found. Nothing to export.")
            return

        csv_path = storage.save_csv(
            dataframe,
            owner,
            repository
        )

        json_path = storage.save_json(
            dataframe,
            owner,
            repository
        )

        print("\nDataset Export")
        print("-" * 40)

        print("Repository:", f"{owner}/{repository}")
        print("Rows:", dataframe.shape[0])
        print("Columns:", dataframe.shape[1])

        print("\nCSV saved:", csv_path)
        print("JSON saved:", json_path)

    except (ValueError, GitHubAPIError, OSError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()