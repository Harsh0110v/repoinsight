import numpy as np

from src.developer_analysis.config import (
    RECOMMENDATION_WEIGHTS
)


class RecommendationScorer:

    def normalize_logarithmic(self, values, cap):

        values = values.astype(float).clip(
            lower=0,
            upper=cap
        )

        return np.log1p(values) / np.log1p(cap)

    def calculate_scores(self, profiles):

        dataset = profiles.copy()

        dataset["normalized_expertise"] = (
            dataset["expertise_similarity"].clip(0, 1)
        )

        dataset["normalized_experience"] = (
            self.normalize_logarithmic(
                dataset["historical_issues"],
                cap=100
            )
        )

        dataset["normalized_activity"] = (
            self.normalize_logarithmic(
                dataset["recent_issues"],
                cap=20
            )
        )

        dataset["normalized_contributions"] = (
            self.normalize_logarithmic(
                dataset["contributions"],
                cap=2000
            )
        )

        for factor, weight in RECOMMENDATION_WEIGHTS.items():

            dataset[f"{factor}_contribution"] = (
                dataset[f"normalized_{factor}"]
                * weight
                * 100
            ).round(2)

        contribution_columns = [
            f"{factor}_contribution"
            for factor in RECOMMENDATION_WEIGHTS
        ]

        dataset["recommendation_score"] = (
            dataset[contribution_columns]
            .sum(axis=1)
            .clip(0, 100)
            .round(2)
        )

        return dataset