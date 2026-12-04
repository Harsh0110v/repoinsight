import pandas as pd


class TemporalFeatures:

    def generate_features(self, dataframe, reference_time=None):
        dataframe = dataframe.copy()

        if reference_time is None:
            reference_time = pd.Timestamp.now(tz="UTC")
        else:
            reference_time = pd.to_datetime(
                reference_time,
                utc=True
            )

        created_at = pd.to_datetime(
            dataframe["created_at"],
            errors="coerce",
            utc=True
        )

        updated_at = pd.to_datetime(
            dataframe["updated_at"],
            errors="coerce",
            utc=True
        )

        closed_at = pd.to_datetime(
            dataframe["closed_at"],
            errors="coerce",
            utc=True
        )

        dataframe["issue_age_days"] = (
            (reference_time - created_at)
            .dt.total_seconds()
            .div(86400)
            .clip(lower=0)
            .round(2)
        )

        dataframe["days_since_update"] = (
            (reference_time - updated_at)
            .dt.total_seconds()
            .div(86400)
            .clip(lower=0)
            .round(2)
        )

        dataframe["resolution_time_days"] = (
            (closed_at - created_at)
            .dt.total_seconds()
            .div(86400)
            .clip(lower=0)
            .round(2)
        )

        dataframe["is_stale"] = (
            (dataframe["state"] == "open")
            & (dataframe["days_since_update"] >= 30)
        ).astype(int)

        return dataframe