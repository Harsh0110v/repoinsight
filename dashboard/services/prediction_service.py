import pandas as pd

from src.model_storage import ModelStorage
from src.hybrid_model_storage import HybridModelStorage
from src.text_cleaner import TextCleaner
from src.priority_scorer import PriorityScorer
from src.priority_decision_engine import PriorityDecisionEngine
from src.feature_pipeline import FeaturePipeline
from src.ground_truth_config import (
    PRIORITY_LABEL_MAPPING,
    REPOSITORY_PRIORITY_LABELS
)


class PredictionService:

    def __init__(self):
        self.text_storage = ModelStorage()
        self.hybrid_storage = HybridModelStorage()
        self.text_cleaner = TextCleaner()
        self.priority_scorer = PriorityScorer()
        self.decision_engine = PriorityDecisionEngine()
        self.feature_pipeline = FeaturePipeline()

    def format_result(
        self,
        prediction,
        probabilities,
        classes,
        text
    ):
        distribution = pd.DataFrame({
            "priority": classes,
            "probability": probabilities
        })

        distribution = distribution.sort_values(
            "probability",
            ascending=False
        ).reset_index(drop=True)

        decision = self.decision_engine.recommend(
            text,
            prediction
        )

        return {
            "prediction": prediction,
            "confidence": float(max(probabilities)),
            "distribution": distribution,
            **decision
        }

    def predict_text(self, title, description):
        if not title.strip():
            raise ValueError("An issue title is required.")

        clean_title = self.text_cleaner.clean_text(title)

        clean_description = self.text_cleaner.clean_text(
            description
        )

        text = f"{clean_title} {clean_description}".strip()

        if not text:
            raise ValueError(
                "No valid issue text was provided."
            )

        model = self.text_storage.load_model()

        prediction = model.predict([text])[0]

        probabilities = model.predict_probabilities(
            [text]
        )[0]

        return self.format_result(
            prediction,
            probabilities,
            model.get_classes(),
            text
        )

    def remove_priority_labels(self, issue):
        repository = (
            f"{issue['repository_owner']}/"
            f"{issue['repository']}"
        ).lower()

        mapping = REPOSITORY_PRIORITY_LABELS.get(
            repository,
            PRIORITY_LABEL_MAPPING
        )

        excluded_labels = {
            label.strip().lower()
            for label in mapping
        }

        return [
            label
            for label in issue["labels"]
            if label.strip().lower() not in excluded_labels
        ]

    def predict_hybrid(
        self,
        dataframe,
        issue_id,
        reference_time=None
    ):
        if dataframe is None or dataframe.empty:
            raise ValueError(
                "Analyze a repository first."
            )

        prepared = dataframe.copy()

        prepared["labels"] = prepared.apply(
            self.remove_priority_labels,
            axis=1
        )

        prepared["labels_count"] = (
            prepared["labels"].apply(len)
        )

        prepared = self.feature_pipeline.run(
            prepared,
            reference_time=reference_time
        )

        scored = self.priority_scorer.calculate_score(
            prepared
        )

        issue = scored[
            scored["issue_id"] == issue_id
        ].copy()

        if issue.empty:
            raise ValueError("Selected issue not found.")

        model = self.hybrid_storage.load_model()

        prediction = model.predict(issue)[0]

        probabilities = model.predict_probabilities(
            issue
        )[0]

        selected_issue = issue.iloc[0]

        result = self.format_result(
            prediction,
            probabilities,
            model.get_classes(),
            selected_issue["combined_text"]
        )

        result["issue_number"] = selected_issue[
            "issue_number"
        ]

        result["title"] = selected_issue["title"]

        result["requires_critical_review"] = bool(
            selected_issue["requires_critical_review"]
            or result["requires_manual_review"]
        )

        return result