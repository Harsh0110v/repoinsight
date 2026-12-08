import pandas as pd

from src.priority_issue_collector import (
    PriorityIssueCollector
)

from src.dataset_storage import DatasetStorage
from src.ground_truth_builder import GroundTruthBuilder
from src.github_client import GitHubAPIError
from src.ground_truth_config import RESEARCH_REPOSITORIES


def main():
    collector = PriorityIssueCollector()
    storage = DatasetStorage("data/raw")
    builder = GroundTruthBuilder()

    datasets = []
    statistics = []
    failed_repositories = []

    print("\nResearch Dataset Collection")
    print("-" * 60)

    for repository in RESEARCH_REPOSITORIES:

        print(f"\nCollecting: {repository}")

        try:
            dataframe, results = (
                collector.collect_repository(repository)
            )

            statistics.extend(results)

            if dataframe.empty:
                print("No issues collected.")
                continue

            datasets.append(dataframe)

            print(
                "Unique issues collected:",
                len(dataframe)
            )

        except GitHubAPIError as error:
            failed_repositories.append(repository)
            print("Collection failed:", error)

    if failed_repositories:
        print("\nIncomplete collection.")
        print("Failed repositories:", failed_repositories)
        print("Research dataset was not overwritten.")
        return

    if not datasets:
        print("\nNo research data collected.")
        return

    combined = pd.concat(
        datasets,
        ignore_index=True
    )

    combined = combined.drop_duplicates(
        subset=["issue_id"]
    ).reset_index(drop=True)

    combined = builder.build_dataset(combined)

    print("\nCollection Statistics")
    print("-" * 60)

    print(
        pd.DataFrame(statistics).to_string(index=False)
    )

    print("\nCombined Dataset")
    print("-" * 60)

    print("Shape:", combined.shape)

    print("\nPriority Distribution")

    print(
        combined["ground_truth_priority"].value_counts()
    )

    print("\nRepository Distribution")

    print(
        combined.groupby([
            "repository_owner",
            "repository"
        ]).size()
    )

    print("\nRepository and Priority Distribution")

    print(
        pd.crosstab(
            combined["repository"],
            combined["ground_truth_priority"]
        )
    )

    csv_path = storage.save_csv(
        combined,
        "research",
        "repositories"
    )

    json_path = storage.save_json(
        combined,
        "research",
        "repositories"
    )

    print("\nExported Files")
    print(csv_path)
    print(json_path)


if __name__ == "__main__":
    main()