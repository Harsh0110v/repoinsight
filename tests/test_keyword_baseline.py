import pytest

from src.keyword_baseline import KeywordBaseline


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Security vulnerability detected", "Critical"),
        ("Application crash", "High"),
        ("Unexpected error", "Medium"),
        ("Update documentation", "Low"),
        ("", "Low"),
        (None, "Low"),
        ("CRITICAL issue", "Critical"),
        ("Data loss and application crash", "Critical")
    ]
)
def test_keyword_prediction(text, expected):
    model = KeywordBaseline()

    assert model.predict_issue(text) == expected


def test_multiple_predictions():
    model = KeywordBaseline()

    predictions = model.predict([
        "Update documentation",
        "Application crash",
        "Data loss"
    ])

    assert predictions == [
        "Low",
        "High",
        "Critical"
    ]


def test_empty_prediction_list():
    assert KeywordBaseline().predict([]) == []