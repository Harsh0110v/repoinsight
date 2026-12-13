import numpy as np


class EngagementFeatures:
    def generate_features(self, dataframe):
        dataframe = dataframe.copy()
        comments = dataframe["comments_count"]
        reactions = dataframe["reactions_count"]

        dataframe["total_engagement"] = comments + reactions
        dataframe["weighted_engagement"] = comments + 2 * reactions
        dataframe["engagement_score"] = np.log1p(dataframe["weighted_engagement"])
        dataframe["engagement_per_day"] = (
            dataframe["total_engagement"] / dataframe["issue_age_days"].clip(lower=1)
        ).round(4)
        dataframe["has_assignee"] = (dataframe["assignees_count"] > 0).astype(int)

        return dataframe