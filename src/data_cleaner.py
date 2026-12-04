import pandas as pd


class DataCleaner:

    def remove_invalid_issues(self, dataframe):
        dataframe = dataframe.copy()

        valid_ids = pd.to_numeric(
            dataframe["issue_id"],
            errors="coerce"
        )

        valid_titles = (
            dataframe["title"]
            .fillna("")
            .astype(str)
            .str.strip()
            .ne("")
        )

        dataframe = dataframe[
            valid_ids.notna() & valid_titles
        ]

        return dataframe.reset_index(drop=True)

    def remove_duplicates(self, dataframe):
        return dataframe.drop_duplicates(
            subset=["issue_id"]
        ).reset_index(drop=True)

    def handle_missing_values(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["body"] = (
            dataframe["body"].fillna("")
        )

        text_defaults = {
            "author": "unknown",
            "author_association": "NONE"
        }

        for column, default in text_defaults.items():
            dataframe[column] = (
                dataframe[column]
                .replace(r"^\s*$", pd.NA, regex=True)
                .fillna(default)
            )

        dataframe["labels"] = dataframe["labels"].apply(
            lambda labels: labels
            if isinstance(labels, list)
            else []
        )

        return dataframe

    def clean_dataset(self, dataframe):
        dataframe = self.remove_invalid_issues(dataframe)
        dataframe = self.remove_duplicates(dataframe)
        dataframe = self.handle_missing_values(dataframe)

        return dataframe