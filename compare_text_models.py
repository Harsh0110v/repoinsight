import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.model_selection import (
    StratifiedGroupKFold,
    cross_validate
)

from src.dataset_storage import DatasetStorage


def main():
    storage = DatasetStorage("data/processed")

    dataset = storage.load_csv("research", "train")

    texts = dataset["combined_text"]
    targets = dataset["ground_truth_priority"]

    groups = (
        texts.str.lower()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    models = {
        "Logistic Regression": Pipeline([
            ("tfidf", TfidfVectorizer(
                stop_words="english",
                ngram_range=(1, 2),
                max_features=15000,
                sublinear_tf=True
            )),
            ("classifier", LogisticRegression(
                class_weight="balanced",
                max_iter=2000,
                random_state=42
            ))
        ]),

        "Linear SVM": Pipeline([
            ("tfidf", TfidfVectorizer(
                stop_words="english",
                ngram_range=(1, 2),
                max_features=15000,
                sublinear_tf=True
            )),
            ("classifier", LinearSVC(
                class_weight="balanced",
                random_state=42
            ))
        ]),

        "Word + Character Logistic Regression": Pipeline([
            ("features", FeatureUnion([
                ("word", TfidfVectorizer(
                    stop_words="english",
                    ngram_range=(1, 2),
                    max_features=15000,
                    sublinear_tf=True
                )),
                ("character", TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    max_features=15000,
                    sublinear_tf=True
                ))
            ])),
            ("classifier", LogisticRegression(
                class_weight="balanced",
                max_iter=2000,
                random_state=42
            ))
        ])
    }

    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    results = []

    for name, model in models.items():
        print(f"\nEvaluating {name}...")

        scores = cross_validate(
            model,
            texts,
            targets,
            groups=groups,
            cv=splitter,
            scoring=[
                "accuracy",
                "balanced_accuracy",
                "f1_macro"
            ],
            error_score="raise"
        )

        results.append({
            "model": name,
            "accuracy": scores["test_accuracy"].mean(),
            "balanced_accuracy": (
                scores["test_balanced_accuracy"].mean()
            ),
            "macro_f1": scores["test_f1_macro"].mean(),
            "std_macro_f1": scores["test_f1_macro"].std()
        })

    comparison = pd.DataFrame(results)

    comparison = comparison.sort_values(
        "macro_f1",
        ascending=False
    )

    print("\nModel Comparison")
    print("=" * 80)
    print(comparison.round(4).to_string(index=False))

    print("\nBest Model:", comparison.iloc[0]["model"])

    storage.save_csv(
        comparison,
        "improved",
        "model_comparison"
    )


if __name__ == "__main__":
    main()