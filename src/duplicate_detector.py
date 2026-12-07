import numpy as np
import pandas as pd

from src.text_vectorizer import TextVectorizer
from src.similarity_calculator import SimilarityCalculator


class DuplicateDetector:

    def __init__(self):
        self.vectorizer = TextVectorizer()
        self.calculator = SimilarityCalculator()

        self.columns = [
            "repository_owner",
            "repository",
            "issue_id",
            "issue_number",
            "issue_title",
            "issue_url",
            "matched_issue_id",
            "matched_issue_number",
            "matched_issue_title",
            "matched_issue_url",
            "matched_issue_state",
            "similarity_score"
        ]

    def detect_duplicates(
        self,
        dataframe,
        threshold=0.5
    ):
        if not 0 < threshold <= 1:
            raise ValueError(
                "Threshold must be between 0 and 1."
            )

        candidates = []

        groups = dataframe.groupby(
            ["repository_owner", "repository"]
        )

        for _, issues in groups:
            issues = issues.reset_index(drop=True)

            if len(issues) < 2:
                continue

            try:
                vectors = self.vectorizer.fit_transform(
                    issues["combined_text"]
                )
            except ValueError as error:
                if "empty vocabulary" in str(error):
                    continue
                raise

            matrix = self.calculator.calculate_matrix(
                vectors
            )

            rows, columns = np.where(
                np.triu(matrix >= threshold, k=1)
            )

            for first, second in zip(rows, columns):
                first_issue = issues.iloc[first]
                second_issue = issues.iloc[second]

                if (
                    first_issue["issue_id"]
                    == second_issue["issue_id"]
                ):
                    continue

                if (
                    first_issue["state"] != "open"
                    and second_issue["state"] != "open"
                ):
                    continue

                if first_issue["state"] != "open":
                    first_issue, second_issue = (
                        second_issue, first_issue
                    )

                candidates.append({
                    "repository_owner":
                        first_issue["repository_owner"],
                    "repository":
                        first_issue["repository"],
                    "issue_id":
                        first_issue["issue_id"],
                    "issue_number":
                        first_issue["issue_number"],
                    "issue_title":
                        first_issue["title"],
                    "issue_url":
                        first_issue["url"],
                    "matched_issue_id":
                        second_issue["issue_id"],
                    "matched_issue_number":
                        second_issue["issue_number"],
                    "matched_issue_title":
                        second_issue["title"],
                    "matched_issue_url":
                        second_issue["url"],
                    "matched_issue_state":
                        second_issue["state"],
                    "similarity_score":
                        float(matrix[first, second])
                })

        result = pd.DataFrame(
            candidates,
            columns=self.columns
        )

        return result.sort_values(
            by=[
                "similarity_score",
                "issue_id",
                "matched_issue_id"
            ],
            ascending=[False, True, True]
        ).reset_index(drop=True)