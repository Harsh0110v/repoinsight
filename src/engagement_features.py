import numpy as np


class EngagementFeatures:

    def generate_features(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["total_engagement"] = (
            dataframe["comments_count"]
            + dataframe["reactions_count"]
        )

        dataframe["weighted_engagement"] = (
            dataframe["comments_count"]
            + 2 * dataframe["reactions_count"]
        )

        dataframe["engagement_score"] = np.log1p(
            dataframe["weighted_engagement"]
        )

        dataframe["engagement_per_day"] = (
            dataframe["total_engagement"]
            / dataframe["issue_age_days"].clip(lower=1)
        ).round(4)

        dataframe["has_assignee"] = (
            dataframe["assignees_count"] > 0
        ).astype(int)

        return dataframe