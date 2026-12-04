class RepositoryFeatures:

    def generate_features(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["repo_issue_count"] = (
            dataframe.groupby(
                ["repository_owner", "repository"]
            )["issue_id"].transform("count")
        )

        dataframe["repo_open_issue_count"] = (
            (dataframe["state"] == "open")
            .astype(int)
            .groupby([
                dataframe["repository_owner"],
                dataframe["repository"]
            ])
            .transform("sum")
        )

        dataframe["repo_closed_issue_count"] = (
            (dataframe["state"] == "closed")
            .astype(int)
            .groupby([
                dataframe["repository_owner"],
                dataframe["repository"]
            ])
            .transform("sum")
        )

        dataframe["repo_open_issue_ratio"] = (
            dataframe["repo_open_issue_count"]
            / dataframe["repo_issue_count"].clip(lower=1)
        ).round(4)

        dataframe["repo_avg_comments"] = (
            dataframe.groupby(
                ["repository_owner", "repository"]
            )["comments_count"].transform("mean")
        ).round(4)

        dataframe["repo_avg_reactions"] = (
            dataframe.groupby(
                ["repository_owner", "repository"]
            )["reactions_count"].transform("mean")
        ).round(4)

        dataframe["repo_avg_engagement"] = (
            dataframe.groupby(
                ["repository_owner", "repository"]
            )["total_engagement"].transform("mean")
        ).round(4)

        return dataframe