from src.temporal_features import TemporalFeatures
from src.engagement_features import EngagementFeatures
from src.text_features import TextFeatures
from src.severity_features import SeverityFeatures
from src.repository_features import RepositoryFeatures


class FeaturePipeline:

    def __init__(self):
        self.temporal = TemporalFeatures()
        self.engagement = EngagementFeatures()
        self.text = TextFeatures()
        self.severity = SeverityFeatures()
        self.repository = RepositoryFeatures()

    def run(self, dataframe, reference_time=None):
        dataframe = self.temporal.generate_features(
            dataframe,
            reference_time=reference_time
        )

        dataframe = self.engagement.generate_features(
            dataframe
        )

        dataframe = self.text.generate_features(
            dataframe
        )

        dataframe = self.severity.generate_features(
            dataframe
        )

        dataframe = self.repository.generate_features(
            dataframe
        )

        return dataframe