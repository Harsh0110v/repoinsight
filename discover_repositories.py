from src.github_client import GitHubClient, GitHubAPIError
from src.ground_truth_builder import GroundTruthBuilder


REPOSITORIES = [
    "microsoft/vscode",
    "kubernetes/kubernetes",
    "microsoft/TypeScript",
    "flutter/flutter",
    "angular/angular",
    "rust-lang/rust",
    "pandas-dev/pandas",
    "scikit-learn/scikit-learn"
]


def main():
    client = GitHubClient()
    builder = GroundTruthBuilder()

    print("\nRepository Priority Label Discovery")
    print("-" * 60)

    for repository in REPOSITORIES:
        print(f"\nRepository: {repository}")

        try:
            labels = client.get_paginated(
                f"repos/{repository}/labels",
                max_pages=5
            )

            priority_labels = []

            for label in labels:
                name = label["name"]

                priority = builder.extract_priority(
                    [name]
                )

                if priority != "Unlabeled":
                    priority_labels.append(
                        (name, priority)
                    )

            print("Total labels:", len(labels))

            if priority_labels:
                print("Recognized priority labels:")

                for name, priority in priority_labels:
                    print(f"  {name} -> {priority}")

            else:
                print("No recognized priority labels.")

            print("\nOther priority-related labels:")

            for label in labels:
                name = label["name"]
                normalized = name.lower()

                if any(
                    keyword in normalized
                    for keyword in [
                        "priority",
                        "severity",
                        "urgent",
                        "critical",
                        "blocker",
                        "p0",
                        "p1",
                        "p2",
                        "p3",
                        "p4"
                    ]
                ):
                    print(
                        f"  {name}: "
                        f"{label.get('description') or ''}"
                    )

        except GitHubAPIError as error:
            print("Error:", error)


if __name__ == "__main__":
    main()