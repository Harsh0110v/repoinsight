import pytest

from src.text_vectorizer import TextVectorizer


def test_vectorization():
    texts = [
        "Application crashes during login",
        "Update installation documentation"
    ]

    matrix = TextVectorizer().fit_transform(texts)

    assert matrix.shape[0] == 2
    assert matrix.shape[1] > 0


def test_feature_names():
    vectorizer = TextVectorizer()

    vectorizer.fit_transform([
        "Application crashes during login"
    ])

    features = vectorizer.get_feature_names()

    assert "application" in features
    assert "crashes" in features


def test_text_preparation():
    texts = ["Application error", None, 123]

    result = TextVectorizer().prepare_texts(texts)

    assert result == ["Application error", "", ""]


def test_empty_input():
    with pytest.raises(ValueError):
        TextVectorizer().fit_transform([])


def test_empty_vocabulary():
    with pytest.raises(ValueError):
        TextVectorizer().fit_transform(["", ""])


def test_transform_before_fitting():
    with pytest.raises(ValueError):
        TextVectorizer().transform(["Application error"])


def test_features_before_fitting():
    with pytest.raises(ValueError):
        TextVectorizer().get_feature_names()


def test_transform_after_fitting():
    vectorizer = TextVectorizer()

    original = vectorizer.fit_transform([
        "Application crashes",
        "Update documentation"
    ])

    transformed = vectorizer.transform([
        "Application crashes"
    ])

    assert transformed.shape[0] == 1
    assert transformed.shape[1] == original.shape[1]


def test_identical_text_vectors():
    matrix = TextVectorizer().fit_transform([
        "Application crashes",
        "Application crashes"
    ])

    assert matrix[0].toarray().tolist() == (
        matrix[1].toarray().tolist()
    )


def test_fitted_status():
    vectorizer = TextVectorizer()

    assert vectorizer.is_fitted is False

    vectorizer.fit_transform([
        "Application crashes"
    ])

    assert vectorizer.is_fitted is True