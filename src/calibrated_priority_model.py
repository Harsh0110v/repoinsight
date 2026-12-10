import numpy as np
import pandas as pd

from sklearn.linear_model import LogisticRegression

from src.calibrated_config import (
    CALIBRATED_FEATURES,
    PRIORITY_NUMERIC_VALUES,
    CALIBRATED_RANDOM_STATE,
    CALIBRATED_MAX_ITERATIONS
)


class CalibratedPriorityModel:

    def __init__(self):
        self.features = CALIBRATED_FEATURES.copy()

        self.model = LogisticRegression(
            class_weight="balanced",
            max_iter=CALIBRATED_MAX_ITERATIONS,
            random_state=CALIBRATED_RANDOM_STATE
        )

        self.is_trained = False

    def prepare_features(self, dataframe):
        missing = [
            feature for feature in self.features
            if feature not in dataframe.columns
        ]

        if missing:
            raise ValueError(
                f"Missing features: {missing}"
            )

        features = dataframe[self.features].apply(
            pd.to_numeric,
            errors="coerce"
        )

        if not np.isfinite(features.to_numpy()).all():
            raise ValueError(
                "Invalid numerical feature values."
            )

        if ((features < 0) | (features > 1)).any().any():
            raise ValueError(
                "Normalized features must be between 0 and 1."
            )

        return features

    def train(self, dataframe):
        self.is_trained = False

        features = self.prepare_features(dataframe)

        targets = dataframe["ground_truth_priority"]

        if set(targets) != set(PRIORITY_NUMERIC_VALUES):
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

        features = self.prepare_features(dataframe)

        return self.model.predict(features)

    def predict_probabilities(self, dataframe):
        if not self.is_trained:
            raise ValueError(
                "The model must be trained first."
            )

        features = self.prepare_features(dataframe)

        return self.model.predict_proba(features)

    def calculate_priority_scores(self, dataframe):
        probabilities = self.predict_probabilities(
            dataframe
        )

        values = np.array([
            PRIORITY_NUMERIC_VALUES[priority]
            for priority in self.model.classes_
        ])

        scores = probabilities @ values

        return np.round(scores / 3 * 100, 2)

    def get_coefficients(self):
        if not self.is_trained:
            raise ValueError(
                "The model must be trained first."
            )

        return pd.DataFrame(
            self.model.coef_,
            index=self.model.classes_,
            columns=self.features
        )

    def score_dataset(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["calibrated_priority"] = (
            self.predict(dataframe)
        )

        dataframe["calibrated_priority_score"] = (
            self.calculate_priority_scores(dataframe)
        )

        probabilities = self.predict_probabilities(
            dataframe
        )

        for index, priority in enumerate(
            self.model.classes_
        ):
            column = f"probability_{priority.lower()}"

            dataframe[column] = probabilities[:, index]

        return dataframe