import pandas as pd

from src.feature_pipeline import FeaturePipeline
from src.research_dataset_builder import ResearchDatasetBuilder


class ResearchFeatureBuilder:

    def __init__(self):
        self.pipeline = FeaturePipeline()
        self.dataset_builder = ResearchDatasetBuilder()

    def build_features(self, dataframe, reference_time):
        dataframe = dataframe.copy()

        if dataframe.empty:
            raise ValueError("Research dataset is empty.")

        dataframe["labels"] = dataframe.apply(
            self.dataset_builder.remove_priority_labels,
            axis=1
        )

        dataframe["labels_count"] = (
            dataframe["labels"].apply(len)
        )

        targets = dataframe.pop(
            "ground_truth_priority"
        )

        features = self.pipeline.run(
            dataframe,
            reference_time=reference_time
        )

        features["ground_truth_priority"] = (
            targets.to_numpy()
        )

        features["feature_reference_time"] = (
            pd.Timestamp(reference_time).isoformat()
        )

        return features