from src.github_client import GitHubAPIError

from src.developer_analysis.developer_service import (
    DeveloperService
)


def main():

    repository_url = input(
        "Enter GitHub repository URL: "
    ).strip()

    service = DeveloperService()

    print("\nCollecting developer profiles...")

    try:
        result = service.build_repository_profiles(
            repository_url
        )

    except (ValueError, GitHubAPIError) as error:
        print(f"Collection failed: {error}")
        return

    profiles = result["profiles"]

    print("\nRepository Developer Analysis")
    print("=" * 60)

    print("Repository:", result["repository"])
    print("Contributors:", result["contributors"])
    print(
        "Participation records:",
        result["participation_records"]
    )
    print(
        "Contributors with history:",
        result["experienced_contributors"]
    )
    print(
        "History coverage:",
        f"{result['history_coverage']}%"
    )

    while True:

        print("\nDeveloper Recommendation")
        print("=" * 60)

        title = input(
            "Enter issue title (or exit): "
        ).strip()

        if title.lower() == "exit":
            break

        if not title:
            print("Issue title is required.")
            continue

        body = input(
            "Enter issue description: "
        ).strip()

        recommendations = service.recommend_developers(
            title,
            body,
            profiles
        )

        if recommendations.empty:
            print(
                "\nNo contributors with relevant "
                "historical evidence were found."
            )
            continue

        columns = [
            "recommendation_rank",
            "username",
            "recommendation_score",
            "expertise_similarity",
            "historical_issues",
            "recent_issues"
        ]

        print("\nRecommended Developers:")

        print(
            recommendations[columns]
            .to_string(index=False)
        )

        print("\nRecommendation Explanations:")

        for _, developer in recommendations.iterrows():

            print(
                f"\n#{developer['recommendation_rank']} "
                f"{developer['username']}"
            )

            print(
                developer["recommendation_explanation"]
            )

            for reason in developer["recommendation_reasons"]:
                print(f" - {reason}")

            print(
                "Profile:",
                developer["profile_url"]
            )


if __name__ == "__main__":
    main()