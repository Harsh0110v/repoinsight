from src.score_normalizer import ScoreNormalizer
from src.scoring_config import (
    SEVERITY_MIN,
    SEVERITY_MAX
)


class SeverityScorer:

    def __init__(self):
        self.normalizer = ScoreNormalizer()

    def calculate_score(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["normalized_severity"] = (
            self.normalizer.normalize_range(
                dataframe["severity_score"],
                SEVERITY_MIN,
                SEVERITY_MAX
            )
        )

        dataframe["requires_critical_review"] = (
            (dataframe["severity_score"] == 4)
            | (dataframe["is_security"] == 1)
        ).astype(int)

        return dataframe