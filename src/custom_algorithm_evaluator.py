from src.priority_pipeline import PriorityPipeline
from src.model_evaluator import ModelEvaluator


class CustomAlgorithmEvaluator:

    def __init__(self):
        self.pipeline = PriorityPipeline()
        self.evaluator = ModelEvaluator()

    def predict(self, dataframe):
        dataframe = dataframe.copy()

        if "ground_truth_priority" in dataframe.columns:
            dataframe = dataframe.drop(
                columns=["ground_truth_priority"]
            )

        return self.pipeline.run(dataframe)

    def evaluate(self, dataframe):
        actual = dataframe[
            "ground_truth_priority"
        ].reset_index(drop=True)

        scored = self.predict(
            dataframe.reset_index(drop=True)
        )

        predictions = scored["priority_level"]

        metrics = self.evaluator.evaluate(
            actual,
            predictions
        )

        scored["ground_truth_priority"] = actual

        scored["correct_prediction"] = (
            scored["priority_level"]
            == scored["ground_truth_priority"]
        )

        return scored, metrics