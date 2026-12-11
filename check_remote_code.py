from src.code_analysis.repository_code_service import (
    RepositoryCodeService
)

from src.github_client import GitHubAPIError


def main():
    repository_url = input(
        "Enter GitHub repository URL: "
    ).strip()

    service = RepositoryCodeService()

    try:
        result = service.analyze_repository(
            repository_url
        )

    except (ValueError, GitHubAPIError) as error:
        print(f"Analysis failed: {error}")
        return

    collection = result["collection"]
    analysis = result["analysis"]
    dataset = analysis["dataset"]

    print("\nRemote Code Analysis")
    print("=" * 60)

    print("Repository:", collection["repository"])
    print("Branch:", collection["branch"])
    print("Available Python files:", collection["available_files"])
    print("Downloaded:", collection["downloaded_files"])
    print("Analyzed:", analysis["files_analyzed"])
    print("Failed:", analysis["failed_files"])
    print("Download errors:", len(collection["errors"]))
    print("Tree truncated:", collection["tree_truncated"])

    if not dataset.empty:
        print("\nRisk Distribution:")
        print(dataset["risk_level"].value_counts())

        print("\nTop 10 Files Requiring Attention:")

        columns = [
            "risk_rank",
            "relative_path",
            "risk_score",
            "risk_level"
        ]

        print(
            dataset[columns]
            .head(10)
            .to_string(index=False)
        )

    print("\nAnalysis complete.")


if __name__ == "__main__":
    main()