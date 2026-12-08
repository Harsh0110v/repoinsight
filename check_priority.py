from src.dataset_storage import DatasetStorage
from src.priority_scorer import PriorityScorer
from src.priority_classifier import PriorityClassifier
from src.priority_explainer import PriorityExplainer


def main():
    storage = DatasetStorage("data/processed")

    dataframe = storage.load_csv(
        "features",
        "repositories"
    )

    dataframe = PriorityScorer().calculate_score(
        dataframe
    )

    dataframe = PriorityClassifier().classify_dataset(
        dataframe
    )

    dataframe = PriorityExplainer().explain_dataset(
        dataframe
    )

    print("\nPriority Scoring Summary")
    print("-" * 60)

    print("Total issues:", len(dataframe))
    print("Total columns:", dataframe.shape[1])

    print(
        "Missing priority scores:",
        dataframe["priority_score"].isna().sum()
    )

    print("\nPriority Score Statistics")
    print(dataframe["priority_score"].describe())

    print("\nOverall Priority Distribution")
    print(dataframe["priority_level"].value_counts())

    open_issues = dataframe[
        dataframe["state"] == "open"
    ].copy()

    print("\nOpen Issues:", len(open_issues))

    print("\nOpen Issue Priority Distribution")
    print(open_issues["priority_level"].value_counts())

    print(
        "\nOpen issues requiring critical review:",
        open_issues["requires_critical_review"].sum()
    )

    ranked_issues = open_issues.sort_values(
        by=[
            "requires_critical_review",
            "priority_score",
            "issue_id"
        ],
        ascending=[False, False, True]
    )

    print("\nTop 5 Recommended Issues")
    print("-" * 60)

    for _, issue in ranked_issues.head(5).iterrows():
        print(
            f"\nRepository: "
            f"{issue['repository_owner']}/"
            f"{issue['repository']}"
        )

        print("Issue:", issue["issue_number"])
        print("Title:", issue["title"])
        print("Score:", issue["priority_score"])
        print("Priority:", issue["priority_level"])

        print(
            "Critical review:",
            bool(issue["requires_critical_review"])
        )

        print("Main factor:", issue["top_priority_factor"])
        print("Explanation:", issue["priority_explanation"])
        print("Action:", issue["recommended_action"])
        print("URL:", issue["url"])


if __name__ == "__main__":
    main()