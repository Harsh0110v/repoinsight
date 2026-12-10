import pytest

from src.priority_decision_engine import PriorityDecisionEngine


@pytest.fixture
def engine():
    return PriorityDecisionEngine()


@pytest.mark.parametrize(
    "text,prediction,expected",
    [
        ("Fix documentation typo", "Low", "Low"),
        ("Add dark mode support", "Low", "Low"),
        ("Application crashes during startup", "Low", "High"),
        ("Critical security vulnerability", "Low", "Critical"),
        ("Data loss during migration", "Low", "Critical"),
        ("Production service unavailable", "Low", "Critical"),
        ("Memory leak in application", "Low", "High"),
        ("Request timeout", "Low", "Medium"),
        ("Unauthorized access to records", "Low", "Critical"),
        ("Customer records permanently deleted", "Low", "Critical"),
        ("Update documentation", "High", "High"),
        ("Update documentation", "Critical", "Critical"),
        ("Application crashes", "Medium", "High"),
        ("Security vulnerability", "High", "Critical"),
        ("Update configuration", "Medium", "Medium")
    ]
)
def test_priority_recommendation(
    engine,
    text,
    prediction,
    expected
):
    result = engine.recommend(text, prediction)

    assert result["recommended_priority"] == expected


def test_original_prediction_preserved(engine):
    result = engine.recommend(
        "Critical security vulnerability",
        "Low"
    )

    assert result["predicted_priority"] == "Low"


def test_critical_review_required(engine):
    result = engine.recommend(
        "Data loss",
        "Low"
    )

    assert result["requires_manual_review"] is True


def test_low_priority_review_not_required(engine):
    result = engine.recommend(
        "Fix documentation typo",
        "Low"
    )

    assert result["requires_manual_review"] is False


def test_priority_adjustment_detected(engine):
    result = engine.recommend(
        "Application crashes",
        "Low"
    )

    assert result["priority_adjusted"] is True


def test_unchanged_priority(engine):
    result = engine.recommend(
        "Fix documentation typo",
        "Low"
    )

    assert result["priority_adjusted"] is False


def test_explanation_generated(engine):
    result = engine.recommend(
        "Security vulnerability",
        "Low"
    )

    assert "Critical" in result["decision_explanation"]


def test_recommended_action_generated(engine):
    result = engine.recommend(
        "Data loss",
        "Low"
    )

    assert result["recommended_action"]


def test_invalid_priority(engine):
    with pytest.raises(ValueError):
        engine.recommend(
            "Application crashes",
            "Invalid"
        )


def test_case_insensitive_detection(engine):
    result = engine.recommend(
        "CRITICAL SECURITY VULNERABILITY",
        "Low"
    )

    assert result["recommended_priority"] == "Critical"