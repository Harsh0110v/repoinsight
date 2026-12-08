import pandas as pd

from src.dataset_storage import DatasetStorage
from src.label_analyzer import LabelAnalyzer


def main():
    storage = DatasetStorage("data/processed")

    dataframe = storage.load_csv(
        "features",
        "repositories"
    )

    analyzer = LabelAnalyzer()

    summary = analyzer.analyze_dataset(dataframe)

    print("\nDataset Label Analysis")
    print("-" * 60)

    for name, value in summary.items():
        print(f"{name}: {value}")

    print("\nLabel Distribution")
    print("-" * 60)

    for label, count in analyzer.count_labels(
        dataframe
    ).items():
        print(f"{label}: {count}")

    print("\nRepository Label Coverage")
    print("-" * 60)

    results = analyzer.analyze_repositories(
        dataframe
    )

    print(
        pd.DataFrame(results).to_string(index=False)
    )


if __name__ == "__main__":
    main()