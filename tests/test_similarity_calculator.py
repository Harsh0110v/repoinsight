import numpy as np
import pytest

from src.text_vectorizer import TextVectorizer
from src.similarity_calculator import SimilarityCalculator


def create_vectors():
    texts = [
        "Application crashes during login",
        "Application crashes during login",
        "Application crashes during startup",
        "Update installation documentation"
    ]

    return TextVectorizer().fit_transform(texts)


def test_similarity_matrix_shape():
    matrix = SimilarityCalculator().calculate_matrix(
        create_vectors()
    )

    assert matrix.shape == (4, 4)


def test_identical_text_similarity():
    matrix = SimilarityCalculator().calculate_matrix(
        create_vectors()
    )

    assert matrix[0, 1] == pytest.approx(1)


def test_unrelated_text_similarity():
    matrix = SimilarityCalculator().calculate_matrix(
        create_vectors()
    )

    assert matrix[0, 3] == pytest.approx(0)


def test_partial_similarity():
    matrix = SimilarityCalculator().calculate_matrix(
        create_vectors()
    )

    assert 0 < matrix[0, 2] < 1


def test_similarity_range():
    matrix = SimilarityCalculator().calculate_matrix(
        create_vectors()
    )

    assert matrix.min() >= 0
    assert matrix.max() <= 1


def test_symmetric_matrix():
    matrix = SimilarityCalculator().calculate_matrix(
        create_vectors()
    )

    assert np.allclose(matrix, matrix.T)


def test_self_similarity():
    matrix = SimilarityCalculator().calculate_matrix(
        create_vectors()
    )

    assert np.allclose(
        np.diag(matrix),
        np.ones(4)
    )


def test_pairwise_similarity():
    vectors = create_vectors()

    score = SimilarityCalculator().calculate_similarity(
        vectors[0],
        vectors[1]
    )

    assert score == pytest.approx(1)


def test_empty_vectors():
    vectors = np.empty((0, 3))

    with pytest.raises(ValueError):
        SimilarityCalculator().calculate_matrix(vectors)