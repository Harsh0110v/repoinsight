from pathlib import Path

import joblib

from src.hybrid_priority_model import HybridPriorityModel


class HybridModelStorage:

    def __init__(self, base_directory="models"):
        self.base_directory = Path(base_directory)

        self.base_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.model_path = (
            self.base_directory / "hybrid_priority_model.joblib"
        )

    def save_model(self, model):
        if not model.is_trained:
            raise ValueError(
                "Cannot save an untrained model."
            )

        joblib.dump(model.model, self.model_path)

        return self.model_path

    def load_model(self):
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Hybrid model not found: {self.model_path}"
            )

        model = HybridPriorityModel()

        model.model = joblib.load(self.model_path)
        model.is_trained = True

        return model