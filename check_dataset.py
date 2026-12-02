from src.dataset_builder import DatasetBuilder
from src.url_parser import parse_repository_url
from src.github_client import GitHubAPIError


def main():
    repository_url = input("Enter GitHub repository URL: ")

    try:
        owner, repository = parse_repository_url(repository_url)

        builder = DatasetBuilder()

        dataframe = builder.build_dataset(
            owner,
            repository,
            max_pages=2
        )

        print("\nDataset Information")
        print("-" * 40)

        print("Repository:", f"{owner}/{repository}")
        print("Total rows:", dataframe.shape[0])
        print("Total columns:", dataframe.shape[1])

        print("\nDataset columns:")
        print(dataframe.columns.tolist())

        if not dataframe.empty:
            print("\nFirst five records:")

            print(
                dataframe[
                    [
                        "issue_number",
                        "state",
                        "comments_count",
                        "reactions_count",
                        "labels_count"
                    ]
                ].head().to_string(index=False)
            )

        else:
            print("No issues found.")

    except (ValueError, GitHubAPIError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()