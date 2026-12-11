import pandas as pd

from src.text_cleaner import TextCleaner


class ParticipationProcessor:

    COLUMNS = [
        "username",
        "issue_number",
        "title",
        "body",
        "labels",
        "closed_at",
        "is_author",
        "is_assignee",
        "is_commenter"
    ]

    def __init__(self):
        self.cleaner = TextCleaner()

    def process(self, records):

        dataset = pd.DataFrame(
            records,
            columns=self.COLUMNS
        )

        dataset["username"] = (
            dataset["username"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        dataset = dataset.drop_duplicates(
            subset=["username", "issue_number"]
        ).copy()

        dataset["closed_at"] = pd.to_datetime(
            dataset["closed_at"],
            errors="coerce",
            utc=True
        )

        dataset["combined_text"] = (
            dataset["title"].fillna("")
            + " "
            + dataset["body"].fillna("")
        ).apply(self.cleaner.clean_text)

        dataset["labels"] = dataset["labels"].apply(
            lambda labels: sorted({
                str(label).strip().lower()
                for label in labels
                if str(label).strip()
            })
        )

        return dataset.reset_index(drop=True)