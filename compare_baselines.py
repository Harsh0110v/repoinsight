import pandas as pd

from sklearn.dummy import DummyClassifier

from src.dataset_storage import DatasetStorage
from src.priority_model import PriorityModel
from src.keyword_baseline import KeywordBaseline
from src.model_evaluator import ModelEvaluator


def main():
    storage = DatasetStorage("data/processed")

    train = storage.load_csv("research", "train")
    test = storage.load_csv("research", "test")

    actual = test["ground_truth_priority"]
    texts = test["combined_text"]

    evaluator = ModelEvaluator()

    print("\nBaseline Model Comparison")
    print("-" * 60)

    print("Training issues:", len(train))
    print("Testing issues:", len(test))

    majority_model = DummyClassifier(
        strategy="most_frequent"
    )

    majority_model.fit(
        [[0]] * len(train),
        train["ground_truth_priority"]
    )

    majority_predictions = majority_model.predict(
        [[0]] * len(test)
    )

    keyword_model = KeywordBaseline()

    keyword_predictions = keyword_model.predict(
        texts
    )

    logistic_model = PriorityModel()
    logistic_model.train(train)

    logistic_predictions = logistic_model.predict(
        texts
    )

    models = {
        "Majority Class": majority_predictions,
        "Keyword Baseline": keyword_predictions,
        "Logistic Regression": logistic_predictions
    }

    results = []

    for name, predictions in models.items():

        metrics = evaluator.evaluate(
            actual,
            predictions
        )

        results.append({
            "model": name,
            **metrics
        })

        print(f"\n{name}")
        print("-" * 60)

        print(
            evaluator.get_classification_report(
                actual,
                predictions
            )
        )

        print("Confusion Matrix:")

        print(
            evaluator.get_confusion_matrix(
                actual,
                predictions
            )
        )

    comparison = pd.DataFrame(results)

    print("\nFinal Model Comparison")
    print("-" * 60)

    print(
        comparison.round(4).to_string(index=False)
    )

    csv_path = storage.save_csv(
        comparison,
        "baseline",
        "comparison"
    )

    json_path = storage.save_json(
        comparison,
        "baseline",
        "comparison"
    )

    print("\nExported Results")
    print(csv_path)
    print(json_path)


if __name__ == "__main__":
    main()