from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.ml_config import (
    RANDOM_STATE,
    MAX_TEXT_FEATURES,
    MAX_ITERATIONS,
    TEXT_COLUMN,
    TARGET_COLUMN
)


class PriorityModel:

    def __init__(self):
        self.model = Pipeline([
            (
                "tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    stop_words="english",
                    ngram_range=(1, 2),
                    max_features=MAX_TEXT_FEATURES,
                    sublinear_tf=True
                )
            ),
            (
                "classifier",
                LogisticRegression(
                    max_iter=MAX_ITERATIONS,
                    class_weight="balanced",
                    random_state=RANDOM_STATE
                )
            )
        ])

        self.is_trained = False

    def train(self, dataframe):
        self.is_trained = False

        self.model.fit(
            dataframe[TEXT_COLUMN],
            dataframe[TARGET_COLUMN]
        )

        self.is_trained = True

    def predict(self, texts):
        if not self.is_trained:
            raise ValueError(
                "The model must be trained first."
            )

        return self.model.predict(texts)

    def predict_probabilities(self, texts):
        if not self.is_trained:
            raise ValueError(
                "The model must be trained first."
            )

        return self.model.predict_proba(texts)

    def get_classes(self):
        if not self.is_trained:
            raise ValueError(
                "The model must be trained first."
            )

        return self.model.classes_