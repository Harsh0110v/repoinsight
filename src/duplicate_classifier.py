import math

from src.duplicate_config import (
    MINIMUM_SIMILARITY,
    STRONG_SIMILARITY,
    VERY_STRONG_SIMILARITY
)


class DuplicateClassifier:

    def classify_similarity(self, score):
        if not math.isfinite(score) or not 0 <= score <= 1:
            raise ValueError(
                "Similarity must be between 0 and 1."
            )

        if score >= VERY_STRONG_SIMILARITY:
            return "Very Strong Match"

        if score >= STRONG_SIMILARITY:
            return "Strong Match"

        if score >= MINIMUM_SIMILARITY:
            return "Possible Duplicate"

        return "Not a Candidate"

    def classify_dataset(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["duplicate_level"] = (
            dataframe["similarity_score"].apply(
                self.classify_similarity
            )
        )

        return dataframe