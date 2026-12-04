import pandas as pd


class DataNormalizer:

    def normalize_labels(self, labels):
        if not isinstance(labels, list):
            return []

        normalized = [
            label.strip().lower()
            for label in labels
            if isinstance(label, str) and label.strip()
        ]

        return list(dict.fromkeys(normalized))

    def normalize_numerical_columns(self, dataframe):
        dataframe = dataframe.copy()

        numerical_columns = [
            "comments_count",
            "reactions_count",
            "labels_count",
            "assignees_count"
        ]

        for column in numerical_columns:
            dataframe[column] = (
                pd.to_numeric(
                    dataframe[column],
                    errors="coerce"
                )
                .fillna(0)
                .clip(lower=0)
                .astype(int)
            )

        return dataframe

    def normalize_dataset(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["labels"] = dataframe["labels"].apply(
            self.normalize_labels
        )

        dataframe["labels_count"] = (
            dataframe["labels"].apply(len)
        )

        dataframe["state"] = (
            dataframe["state"]
            .fillna("unknown")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        dataframe["author_association"] = (
            dataframe["author_association"]
            .fillna("NONE")
            .astype(str)
            .str.strip()
            .str.upper()
        )

        dataframe = self.normalize_numerical_columns(
            dataframe
        )

        return dataframe