import numpy as np
import pandas as pd


class ScoreNormalizer:

    def prepare_values(self, values):
        values = pd.to_numeric(
            values,
            errors="coerce"
        )

        return values.replace(
            [np.inf, -np.inf],
            np.nan
        )

    def normalize_range(
        self,
        values,
        minimum,
        maximum
    ):
        if maximum <= minimum:
            raise ValueError(
                "Maximum must be greater than minimum."
            )

        values = self.prepare_values(values)

        normalized = (
            (values - minimum)
            / (maximum - minimum)
        )

        return normalized.clip(
            lower=0,
            upper=1
        )

    def normalize_capped(self, values, cap):
        if cap <= 0:
            raise ValueError(
                "Cap must be greater than zero."
            )

        values = self.prepare_values(values)

        return (
            values.clip(lower=0, upper=cap)
            / cap
        )

    def normalize_logarithmic(self, values, cap):
        if cap <= 0:
            raise ValueError(
                "Cap must be greater than zero."
            )

        values = self.prepare_values(values)

        values = values.clip(
            lower=0,
            upper=cap
        )

        return (
            np.log1p(values)
            / np.log1p(cap)
        )

    def normalize_ratio(self, values):
        values = self.prepare_values(values)

        return values.clip(
            lower=0,
            upper=1
        )