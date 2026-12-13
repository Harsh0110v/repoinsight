class RepositoryFeatures:
    def generate_features(self, dataframe):
        dataframe = dataframe.copy()
        groups = dataframe.groupby(["repository_owner", "repository"])
        keys = [dataframe["repository_owner"], dataframe["repository"]]

        dataframe["repo_issue_count"] = groups["issue_id"].transform("count")

        for state in ["open", "closed"]:
            dataframe[f"repo_{state}_issue_count"] = (
                (dataframe["state"] == state).astype(int).groupby(keys).transform("sum")
            )

        dataframe["repo_open_issue_ratio"] = (
            dataframe["repo_open_issue_count"]
            / dataframe["repo_issue_count"].clip(lower=1)
        ).round(4)

        averages = {
            "repo_avg_comments": "comments_count",
            "repo_avg_reactions": "reactions_count",
            "repo_avg_engagement": "total_engagement"
        }

        for output, column in averages.items():
            dataframe[output] = groups[column].transform("mean").round(4)

        return dataframe