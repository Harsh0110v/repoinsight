from src.url_parser import parse_repository_url

from src.developer_analysis.contributor_collector import (
    ContributorCollector
)
from src.developer_analysis.contributor_processor import (
    ContributorProcessor
)
from src.developer_analysis.participation_collector import (
    ParticipationCollector
)
from src.developer_analysis.participation_processor import (
    ParticipationProcessor
)
from src.developer_analysis.profile_builder import (
    ProfileBuilder
)


def main():

    repository_url = input(
        "Enter GitHub repository URL: "
    ).strip()

    owner, repository = parse_repository_url(
        repository_url
    )

    contributors = ContributorProcessor().process_contributors(
        ContributorCollector().collect_contributors(
            owner,
            repository
        )
    )

    records = ParticipationCollector().collect_participation(
        owner,
        repository
    )

    participation = ParticipationProcessor().process(
        records
    )

    profiles = ProfileBuilder().build_profiles(
        contributors,
        participation
    )

    print("\nDeveloper Expertise Profiles")
    print("=" * 60)

    print("Contributors:", len(contributors))
    print("Participation records:", len(participation))
    print("Developer profiles:", len(profiles))

    if profiles.empty:
        print("No developer profiles available.")
        return

    experienced = profiles[
        profiles["historical_issues"] > 0
    ]

    print(
        "Developers with issue history:",
        len(experienced)
    )

    print("\nTop 10 Developers by Issue Experience:")

    columns = [
    "username",
    "historical_issues",
    "authored_issues",
    "assigned_issues",
    "commented_issues",
    "recent_issues"
]

    print(
        profiles.sort_values(
            "historical_issues",
            ascending=False
        )[columns].head(10).to_string(index=False)
    )

    print("\nSample Expertise Profiles:")

    for _, profile in experienced.head(5).iterrows():

        print(f"\nDeveloper: {profile['username']}")
        print(f"Expertise: {profile['expertise_labels']}")
        print(f"Issues: {profile['historical_issues']}")
        print(f"Recent issues: {profile['recent_issues']}")


if __name__ == "__main__":
    main()