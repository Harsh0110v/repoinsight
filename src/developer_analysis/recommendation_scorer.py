import numpy as np

from src.developer_analysis.config import RECOMMENDATION_WEIGHTS


class RecommendationScorer:
    def normalize_logarithmic(self, values, cap):
        values = values.astype(float).clip(lower=0, upper=cap)
        return np.log1p(values) / np.log1p(cap)

    def calculate_scores(self, profiles):
        dataset = profiles.copy()
        dataset["normalized_expertise"] = dataset["expertise_similarity"].clip(0, 1)

        factors = {
            "experience": ("historical_issues", 100),
            "activity": ("recent_issues", 20),
            "contributions": ("contributions", 2000)
        }

        for factor, (column, cap) in factors.items():
            dataset[f"normalized_{factor}"] = self.normalize_logarithmic(
                dataset[column], cap
            )

        contribution_columns = []

        for factor, weight in RECOMMENDATION_WEIGHTS.items():
            column = f"{factor}_contribution"
            dataset[column] = (dataset[f"normalized_{factor}"] * weight * 100).round(2)
            contribution_columns.append(column)

        dataset["recommendation_score"] = (
            dataset[contribution_columns].sum(axis=1).clip(0, 100).round(2)
        )

        return dataset