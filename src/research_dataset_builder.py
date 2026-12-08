from src.cleaning_pipeline import CleaningPipeline
from src.ground_truth_builder import GroundTruthBuilder
from src.ground_truth_config import (
    REPOSITORY_PRIORITY_LABELS
)


class ResearchDatasetBuilder:

    def __init__(self):
        self.cleaner = CleaningPipeline()
        self.ground_truth = GroundTruthBuilder()

    def remove_priority_labels(self, issue):
        repository = (
            f"{issue['repository_owner']}/"
            f"{issue['repository']}"
        ).lower()

        mapping = REPOSITORY_PRIORITY_LABELS.get(
            repository, {}
        )

        priority_labels = {
            label.lower() for label in mapping
        }

        return [
            label for label in issue["labels"]
            if label.strip().lower()
            not in priority_labels
        ]

    def build_dataset(self, dataframe):
        dataframe = self.cleaner.run(dataframe)

        dataframe = (
            self.ground_truth.get_labeled_dataset(
                dataframe
            )
        )

        dataframe = dataframe[
            dataframe["combined_text"].str.strip().ne("")
        ].copy()

        if not dataframe.empty:
            dataframe["labels"] = dataframe.apply(
                self.remove_priority_labels,
                axis=1
            )

        dataframe["labels_count"] = (
            dataframe["labels"].apply(len)
        )

        return dataframe.reset_index(drop=True)