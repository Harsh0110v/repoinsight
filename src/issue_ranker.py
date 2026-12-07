class IssueRanker:

    def rank_issues(self, dataframe, open_only=True):
        dataframe = dataframe.copy()

        if open_only:
            dataframe = dataframe[
                dataframe["state"] == "open"
            ].copy()

        dataframe = dataframe.sort_values(
            by=[
                "requires_critical_review",
                "priority_score",
                "issue_id"
            ],
            ascending=[False, False, True],
            na_position="last"
        ).reset_index(drop=True)

        dataframe["priority_rank"] = range(
            1,
            len(dataframe) + 1
        )

        return dataframe

    def get_top_issues(self, dataframe, limit=10):
        if limit < 1:
            raise ValueError(
                "Limit must be at least 1."
            )

        ranked_issues = self.rank_issues(
            dataframe,
            open_only=True
        )

        return ranked_issues.head(limit)