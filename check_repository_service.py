from dashboard.services.repository_service import (
    RepositoryService
)

from src.github_client import GitHubAPIError


def main():
    repository_url = input(
        "Enter GitHub repository URL: "
    ).strip()

    service = RepositoryService()

    try:
        result = service.analyze_repository(
            repository_url,
            max_pages=2
        )

        print("\nRepository Analysis")
        print("-" * 60)

        print(
            "Repository:",
            result["repository_owner"]
            + "/"
            + result["repository_name"]
        )

        print(
            "Raw issues:",
            len(result["raw_dataset"])
        )

        print(
            "Cleaned issues:",
            len(result["cleaned_dataset"])
        )

        print(
            "Engineered dataset:",
            result["featured_dataset"].shape
        )

        print(
            "Scored issues:",
            len(result["scored_dataset"])
        )

        print(
            "Ranked open issues:",
            len(result["ranked_issues"])
        )

        print(
            "Duplicate candidates:",
            len(result["duplicate_candidates"])
        )

        print(
            "Analysis completed:",
            result["analysis_completed"]
        )

        print("\nRepository service verification passed.")

    except (ValueError, GitHubAPIError) as error:
        print(f"Analysis failed: {error}")


if __name__ == "__main__":
    main()