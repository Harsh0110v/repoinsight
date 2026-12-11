from src.url_parser import parse_repository_url
from src.github_client import GitHubAPIError

from src.developer_analysis.contributor_collector import (
    ContributorCollector
)

from src.developer_analysis.contributor_processor import (
    ContributorProcessor
)


def main():

    repository_url = input(
        "Enter GitHub repository URL: "
    ).strip()

    try:
        owner, repository = parse_repository_url(
            repository_url
        )

        collector = ContributorCollector()
        processor = ContributorProcessor()

        contributors = collector.collect_contributors(
            owner,
            repository
        )

        dataset = processor.process_contributors(
            contributors
        )

    except (ValueError, GitHubAPIError) as error:
        print(f"Collection failed: {error}")
        return

    print("\nContributor Analysis")
    print("=" * 60)

    print(f"Repository: {owner}/{repository}")
    print(f"Contributors collected: {len(contributors)}")
    print(f"Dataset shape: {dataset.shape}")

    if dataset.empty:
        print("No contributors found.")
        return

    print("\nTop 10 Contributors:")

    print(
        dataset[["username", "contributions"]]
        .head(10)
        .to_string(index=False)
    )

    print("\nContribution Statistics:")

    print(
        dataset["contributions"].describe()
    )

    print("\nDuplicate developers:")

    print(
        dataset["developer_id"].duplicated().sum()
    )


if __name__ == "__main__":
    main()