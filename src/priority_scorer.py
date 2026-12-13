import math

from src.severity_scorer import SeverityScorer
from src.engagement_scorer import EngagementScorer
from src.temporal_scorer import TemporalScorer
from src.repository_scorer import RepositoryScorer
from src.scoring_config import PRIORITY_WEIGHTS


class PriorityScorer:
    def __init__(self):
        self.severity = SeverityScorer()
        self.engagement = EngagementScorer()
        self.temporal = TemporalScorer()
        self.repository = RepositoryScorer()
        self.weights = PRIORITY_WEIGHTS.copy()
        self.validate_weights()

    def validate_weights(self):
        if any(
            not math.isfinite(weight) or weight < 0
            for weight in self.weights.values()
        ):
            raise ValueError("Priority weights must be finite and non-negative.")

        if not math.isclose(sum(self.weights.values()), 1.0):
            raise ValueError("Priority weights must sum to 1.")

    def calculate_score(self, dataframe):
        dataframe = dataframe.copy()

        for scorer in [self.severity, self.engagement, self.temporal, self.repository]:
            dataframe = scorer.calculate_score(dataframe)

        factors = ["severity", "engagement", "age", "inactivity", "repository"]
        contribution_columns = []

        for factor in factors:
            contribution = f"{factor}_contribution"
            dataframe[contribution] = (
                dataframe[f"normalized_{factor}"] * self.weights[factor] * 100
            )
            contribution_columns.append(contribution)

        dataframe["priority_score"] = (
            dataframe[contribution_columns]
            .sum(axis=1, min_count=len(factors))
            .clip(0, 100)
            .round(2)
        )
        return dataframe