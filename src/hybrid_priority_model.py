import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.calibrated_config import CALIBRATED_FEATURES
from src.ml_config import (
    RANDOM_STATE,
    MAX_TEXT_FEATURES,
    MAX_ITERATIONS,
    PRIORITY_CLASSES
)


class HybridPriorityModel:

    def __init__(self):
        self.features = CALIBRATED_FEATURES.copy()

        preprocessor = ColumnTransformer(
            transformers=[
                (
                    "text",
                    TfidfVectorizer(
                        lowercase=True,
                        stop_words="english",
                        ngram_range=(1, 2),
                        max_features=MAX_TEXT_FEATURES,
                        sublinear_tf=True
                    ),
                    "combined_text"
                ),
                (
                    "numerical",
                    "passthrough",
                    self.features
                )
            ],
            sparse_threshold=1.0
        )

        self.model = Pipeline([
            ("preprocessor", preprocessor),
            (
                "classifier",
                LogisticRegression(
                    class_weight="balanced",
                    max_iter=MAX_ITERATIONS,
                    random_state=RANDOM_STATE
                )
            )
        ])

        self.is_trained = False

    def prepare_features(self, dataframe):
        required = [
            "combined_text",
            *self.features
        ]

        missing = [
            column for column in required
            if column not in dataframe.columns
        ]

        if missing:
            raise ValueError(
                f"Missing features: {missing}"
            )

        features = dataframe[required].copy()

        features["combined_text"] = (
            features["combined_text"]
            .fillna("")
            .astype(str)
        )

        features[self.features] = (
            features[self.features].apply(
                pd.to_numeric,
                errors="coerce"
            )
        )

        numerical = features[self.features].to_numpy()

        if not np.isfinite(numerical).all():
            raise ValueError(
                "Invalid numerical feature values."
            )

        if ((numerical < 0) | (numerical > 1)).any():
            raise ValueError(
                "Numerical features must be between 0 and 1."
            )

        return features

    def train(self, dataframe):
        self.is_trained = False

        features = self.prepare_features(dataframe)

        targets = dataframe["ground_truth_priority"]

        if set(targets) != set(PRIORITY_CLASSES):
            raise ValueError(
                "All four priority classes are required."
            )

        self.model.fit(features, targets)

        self.is_trained = True

    def predict(self, dataframe):
        if not self.is_trained:
            raise ValueError(
                "The model must be trained first."
            )

        return self.model.predict(
            self.prepare_features(dataframe)
        )

    def predict_probabilities(self, dataframe):
        if not self.is_trained:
            raise ValueError(
                "The model must be trained first."
            )

        return self.model.predict_proba(
            self.prepare_features(dataframe)
        )

    def get_classes(self):
        if not self.is_trained:
            raise ValueError(
                "The model must be trained first."
            )

        return self.model.classes_