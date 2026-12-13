import pandas as pd

from src.scoring_config import PRIORITY_THRESHOLDS


class PriorityClassifier:
    def classify_score(self, score):
        if pd.isna(score):
            return "Unknown"

        if score < 0 or score > 100:
            raise ValueError("Priority score must be between 0 and 100.")

        for level in ["critical", "high", "medium"]:
            if score >= PRIORITY_THRESHOLDS[level]:
                return level.capitalize()

        return "Low"

    def classify_dataset(self, dataframe):
        dataframe = dataframe.copy()
        dataframe["priority_level"] = dataframe["priority_score"].apply(
            self.classify_score
        )
        return dataframe