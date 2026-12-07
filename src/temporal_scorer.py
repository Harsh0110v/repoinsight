from src.score_normalizer import ScoreNormalizer
from src.scoring_config import (
    AGE_CAP_DAYS,
    INACTIVITY_CAP_DAYS
)


class TemporalScorer:

    def __init__(self):
        self.normalizer = ScoreNormalizer()

    def calculate_score(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["normalized_age"] = (
            self.normalizer.normalize_capped(
                dataframe["issue_age_days"],
                AGE_CAP_DAYS
            )
        )

        dataframe["normalized_inactivity"] = (
            self.normalizer.normalize_capped(
                dataframe["days_since_update"],
                INACTIVITY_CAP_DAYS
            )
        )

        return dataframe