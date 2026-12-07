from src.dataset_storage import DatasetStorage
from src.duplicate_detector import DuplicateDetector
from src.duplicate_classifier import DuplicateClassifier
from src.duplicate_recommender import DuplicateRecommender
from src.duplicate_config import MINIMUM_SIMILARITY


def main():
    storage = DatasetStorage("data/processed")

    dataframe = storage.load_csv(
        "features",
        "repositories"
    )

    detector = DuplicateDetector()
    classifier = DuplicateClassifier()
    recommender = DuplicateRecommender()

    duplicates = detector.detect_duplicates(
        dataframe,
        threshold=MINIMUM_SIMILARITY
    )

    duplicates = classifier.classify_dataset(
        duplicates
    )

    duplicates = recommender.recommend_dataset(
        duplicates
    )

    print("\nDuplicate Detection Summary")
    print("-" * 60)

    print("Total issues analyzed:", len(dataframe))
    print("Potential duplicate pairs:", len(duplicates))
    print("Dataset shape:", duplicates.shape)
    print("Similarity threshold:", MINIMUM_SIMILARITY)

    if duplicates.empty:
        print("\nNo potential duplicates detected.")
        return

    print("\nSimilarity Statistics")
    print(duplicates["similarity_score"].describe())

    print("\nDuplicate Classification")
    print(duplicates["duplicate_level"].value_counts())

    print("\nRepository Distribution")
    print(
        duplicates.groupby(
            ["repository_owner", "repository"]
        ).size()
    )

    print("\nTop 10 Potential Duplicate Pairs")
    print("-" * 60)

    for _, issue in duplicates.head(10).iterrows():
        print(
            f"\nRepository: "
            f"{issue['repository_owner']}/"
            f"{issue['repository']}"
        )

        print("Issue:", issue["issue_number"])
        print("Title:", issue["issue_title"])

        print(
            "Matched issue:",
            issue["matched_issue_number"]
        )

        print(
            "Matched title:",
            issue["matched_issue_title"]
        )

        print(
            "Similarity:",
            f"{issue['similarity_score']:.2%}"
        )

        print("Level:", issue["duplicate_level"])
        print("Explanation:", issue["duplicate_explanation"])
        print("Action:", issue["duplicate_recommendation"])
        print("Issue URL:", issue["issue_url"])
        print("Matched URL:", issue["matched_issue_url"])


if __name__ == "__main__":
    main()