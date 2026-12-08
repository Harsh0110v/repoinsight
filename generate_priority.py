from src.dataset_storage import DatasetStorage
from src.priority_pipeline import PriorityPipeline


def main():
    storage = DatasetStorage("data/processed")
    pipeline = PriorityPipeline()

    feature_dataset = storage.load_csv(
        "features",
        "repositories"
    )

    scored_dataset = pipeline.run(
        feature_dataset
    )

    ranked_dataset = pipeline.ranker.rank_issues(
        scored_dataset,
        open_only=True
    )

    scored_csv = storage.save_csv(
        scored_dataset,
        "scored",
        "repositories"
    )

    scored_json = storage.save_json(
        scored_dataset,
        "scored",
        "repositories"
    )

    ranked_csv = storage.save_csv(
        ranked_dataset,
        "ranked",
        "open"
    )

    ranked_json = storage.save_json(
        ranked_dataset,
        "ranked",
        "open"
    )

    print("\nPriority Dataset Summary")
    print("-" * 60)

    print("Scored dataset:", scored_dataset.shape)
    print("Ranked open issues:", ranked_dataset.shape)

    print(
        "Missing priority scores:",
        scored_dataset["priority_score"].isna().sum()
    )

    print("\nOpen Issue Priority Distribution")
    print(ranked_dataset["priority_level"].value_counts())

    print("\nTop 10 Ranked Issues")
    print("-" * 60)

    selected_columns = [
        "priority_rank",
        "repository",
        "issue_number",
        "priority_score",
        "priority_level",
        "requires_critical_review"
    ]

    print(
        ranked_dataset[selected_columns]
        .head(10)
        .to_string(index=False)
    )

    print("\nExported Files")
    print("-" * 60)

    print(scored_csv)
    print(scored_json)
    print(ranked_csv)
    print(ranked_json)


if __name__ == "__main__":
    main()