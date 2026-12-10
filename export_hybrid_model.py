import numpy as np
import pandas as pd

from src.dataset_storage import DatasetStorage
from src.hybrid_priority_model import HybridPriorityModel
from src.hybrid_model_storage import HybridModelStorage
from validate_calibrated_model import prepare_partition


def main():
    storage = DatasetStorage("data/processed")

    dataset = storage.load_csv("research", "train")

    saved_features = storage.load_csv(
        "research_features", "train"
    )

    reference_time = pd.Timestamp(
        saved_features["feature_reference_time"].iloc[0]
    )

    training_data = prepare_partition(
        dataset,
        reference_time
    )

    model = HybridPriorityModel()

    model.train(training_data)

    model_storage = HybridModelStorage()

    path = model_storage.save_model(model)

    loaded_model = model_storage.load_model()

    sample = training_data.head(10)

    original_predictions = model.predict(sample)

    loaded_predictions = loaded_model.predict(sample)

    original_probabilities = model.predict_probabilities(
        sample
    )

    loaded_probabilities = loaded_model.predict_probabilities(
        sample
    )

    verified = (
        np.array_equal(
            original_predictions,
            loaded_predictions
        )
        and np.allclose(
            original_probabilities,
            loaded_probabilities
        )
    )

    print("\nHybrid Model Export")
    print("-" * 60)

    print("Training issues:", len(training_data))
    print("Model path:", path)
    print("Model classes:", loaded_model.get_classes())
    print("Model size:", path.stat().st_size, "bytes")

    if not verified:
        raise RuntimeError("Model verification failed.")

    print("Model verification: PASSED")


if __name__ == "__main__":
    main()