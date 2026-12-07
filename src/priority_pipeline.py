from src.priority_scorer import PriorityScorer
from src.priority_classifier import PriorityClassifier
from src.priority_explainer import PriorityExplainer
from src.issue_ranker import IssueRanker


class PriorityPipeline:

    def __init__(self):
        self.scorer = PriorityScorer()
        self.classifier = PriorityClassifier()
        self.explainer = PriorityExplainer()
        self.ranker = IssueRanker()

    def run(self, dataframe):
        dataframe = self.scorer.calculate_score(
            dataframe
        )

        dataframe = self.classifier.classify_dataset(
            dataframe
        )

        dataframe = self.explainer.explain_dataset(
            dataframe
        )

        return dataframe

    def rank_open_issues(self, dataframe):
        scored_dataset = self.run(dataframe)

        return self.ranker.rank_issues(
            scored_dataset,
            open_only=True
        )