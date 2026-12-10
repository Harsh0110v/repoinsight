import pandas as pd

from sklearn.dummy import DummyClassifier

from src.dataset_storage import DatasetStorage
from src.priority_model import PriorityModel
from src.keyword_baseline import KeywordBaseline
from src.model_evaluator import ModelEvaluator
from src.custom_algorithm_evaluator import (
    CustomAlgorithmEvaluator
)


def main():
    storage = DatasetStorage("data/processed")

    train = storage.load_csv("research", "train")
    test = storage.load_csv("research", "test")

    features = storage.load_csv(
        "research_features",
        "test"
    )

    if test["issue_id"].tolist() != features[
        "issue_id"
    ].tolist():
        raise ValueError("Testing datasets do not match.")

    if test["ground_truth_priority"].tolist() != features[
        "ground_truth_priority"
    ].tolist():
        raise ValueError("Ground truth labels do not match.")

    actual = test["ground_truth_priority"]
    texts = test["combined_text"]

    evaluator = ModelEvaluator()

    majority = DummyClassifier(
        strategy="most_frequent"
    )

    majority.fit(
        [[0]] * len(train),
        train["ground_truth_priority"]
    )

    keyword = KeywordBaseline()

    logistic = PriorityModel()
    logistic.train(train)

    custom = CustomAlgorithmEvaluator()
    scored = custom.predict(features)

    predictions = {
        "Majority Class": majority.predict(
            [[0]] * len(test)
        ),
        "Keyword Baseline": keyword.predict(texts),
        "Logistic Regression": logistic.predict(texts),
        "Multi-Factor Algorithm": scored["priority_level"]
    }

    results = []

    prediction_dataset = test[[
        "issue_id",
        "repository_owner",
        "repository",
        "issue_number",
        "title",
        "ground_truth_priority"
    ]].copy()

    print("\nComplete Research Comparison")
    print("-" * 60)

    print("Training issues:", len(train))
    print("Testing issues:", len(test))

    for name, predicted in predictions.items():
        metrics = evaluator.evaluate(
            actual,
            predicted
        )

        results.append({
            "model": name,
            **metrics
        })

        column = (
            name.lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        prediction_dataset[column] = list(predicted)

    prediction_dataset["custom_priority_score"] = (
        scored["priority_score"].to_numpy()
    )

    prediction_dataset["requires_critical_review"] = (
        scored["requires_critical_review"].to_numpy()
    )

    comparison = pd.DataFrame(results)

    print("\nPerformance Comparison")

    print(
        comparison.round(4).to_string(index=False)
    )

    print("\nRanking by Macro F1")

    ranking = comparison.sort_values(
        "macro_f1",
        ascending=False
    )

    print(
        ranking[["model", "macro_f1"]]
        .round(4)
        .to_string(index=False)
    )

    storage.save_csv(
        comparison,
        "research",
        "comparison"
    )

    storage.save_json(
        comparison,
        "research",
        "comparison"
    )

    storage.save_csv(
        prediction_dataset,
        "research",
        "predictions"
    )

    storage.save_json(
        prediction_dataset,
        "research",
        "predictions"
    )

    print("\nComparison results saved successfully.")


if __name__ == "__main__":
    main()