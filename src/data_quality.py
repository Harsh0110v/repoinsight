class DataQuality:

    def analyze(self, dataframe):
        missing_values = {}

        for column in dataframe.columns:
            missing_count = dataframe[column].isna().sum()

            empty_count = dataframe[column].apply(
                lambda value: isinstance(value, str)
                and not value.strip()
            ).sum()

            missing_values[column] = int(
                missing_count + empty_count
            )

        return {
            "total_rows": len(dataframe),
            "total_columns": len(dataframe.columns),
            "duplicate_issues": int(
                dataframe["issue_id"].duplicated().sum()
            ),
            "missing_values": missing_values,
            "state_distribution": (
                dataframe["state"].value_counts().to_dict()
            ),
            "empty_labels": int(
                dataframe["labels"].apply(
                    lambda labels: isinstance(labels, list)
                    and len(labels) == 0
                ).sum()
            ),
            "repository_distribution": (
                dataframe.groupby(
                    ["repository_owner", "repository"]
                ).size().to_dict()
            )
        }