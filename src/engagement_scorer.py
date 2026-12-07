from src.score_normalizer import ScoreNormalizer
from src.scoring_config import ENGAGEMENT_CAP


class EngagementScorer:

    def __init__(self):
        self.normalizer = ScoreNormalizer()

    def calculate_score(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["normalized_engagement"] = (
            self.normalizer.normalize_logarithmic(
                dataframe["weighted_engagement"],
                ENGAGEMENT_CAP
            )
        )

        return dataframe