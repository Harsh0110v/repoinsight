import pandas as pd


class TimestampProcessor:

    def process_timestamps(self, dataframe):
        dataframe = dataframe.copy()

        timestamp_columns = [
            "created_at",
            "updated_at",
            "closed_at"
        ]

        for column in timestamp_columns:
            dataframe[column] = pd.to_datetime(
                dataframe[column],
                errors="coerce",
                utc=True
            )

        return dataframe