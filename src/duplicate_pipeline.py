from src.duplicate_detector import DuplicateDetector
from src.duplicate_classifier import DuplicateClassifier
from src.duplicate_recommender import DuplicateRecommender
from src.duplicate_config import MINIMUM_SIMILARITY


class DuplicatePipeline:

    def __init__(self):
        self.detector = DuplicateDetector()
        self.classifier = DuplicateClassifier()
        self.recommender = DuplicateRecommender()

    def run(self, dataframe, threshold=MINIMUM_SIMILARITY):
        dataframe = self.detector.detect_duplicates(
            dataframe,
            threshold=threshold
        )

        dataframe = self.classifier.classify_dataset(
            dataframe
        )

        dataframe = self.recommender.recommend_dataset(
            dataframe
        )

        return dataframe