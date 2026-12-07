from src.score_normalizer import ScoreNormalizer
from src.scoring_config import ENGAGEMENT_CAP


class RepositoryScorer:

    def __init__(self):
        self.normalizer = ScoreNormalizer()

    def calculate_score(self, dataframe):
        dataframe = dataframe.copy()

        open_issue_ratio = (
            self.normalizer.normalize_ratio(
                dataframe["repo_open_issue_ratio"]
            )
        )

        average_engagement = (
            self.normalizer.normalize_logarithmic(
                dataframe["repo_avg_engagement"],
                ENGAGEMENT_CAP
            )
        )

        dataframe["normalized_repository"] = (
            0.60 * open_issue_ratio
            + 0.40 * average_engagement
        )

        return dataframe