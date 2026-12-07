from src.text_vectorizer import TextVectorizer
from src.similarity_calculator import SimilarityCalculator


def main():
    texts = [
        "Application crashes during login",
        "Application crashes during login",
        "Application crashes during startup",
        "Update installation documentation"
    ]

    vectorizer = TextVectorizer()
    calculator = SimilarityCalculator()

    vectors = vectorizer.fit_transform(texts)

    matrix = calculator.calculate_matrix(
        vectors
    )

    print("\nIssue Texts")
    print("-" * 50)

    for index, text in enumerate(texts, start=1):
        print(f"Issue {index}: {text}")

    print("\nTF-IDF Matrix Shape")
    print(vectors.shape)

    print("\nCosine Similarity Matrix")
    print("-" * 50)

    print(matrix.round(4))

    print("\nPairwise Similarities")
    print("-" * 50)

    for first in range(len(texts)):
        for second in range(first + 1, len(texts)):
            score = matrix[first, second]

            print(
                f"Issue {first + 1} vs "
                f"Issue {second + 1}: "
                f"{score:.4f}"
            )


if __name__ == "__main__":
    main()