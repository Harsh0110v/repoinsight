import pandas as pd
import pytest

from src.priority_explainer import PriorityExplainer


def create_issue():
    return {
        "severity_contribution": 40,
        "engagement_contribution": 15,
        "age_contribution": 10,
        "inactivity_contribution": 5,
        "repository_contribution": 5,
        "priority_score": 75,
        "priority_level": "High",
        "requires_critical_review": 0,
        "state": "open"
    }


def test_top_priority_factor():
    issue = create_issue()

    result = PriorityExplainer().get_top_factor(issue)

    assert result == "Issue severity"


def test_explanation_contains_score():
    issue = create_issue()

    result = PriorityExplainer().generate_explanation(
        issue
    )

    assert "75.00/100" in result


def test_explanation_contains_main_factor():
    issue = create_issue()

    result = PriorityExplainer().generate_explanation(
        issue
    )

    assert "Issue severity: 40.00 points" in result


def test_critical_review_explanation():
    issue = create_issue()
    issue["requires_critical_review"] = 1

    result = PriorityExplainer().generate_explanation(
        issue
    )

    assert "Manual review required" in result


def test_missing_priority_score():
    issue = create_issue()
    issue["priority_score"] = None

    result = PriorityExplainer().generate_explanation(
        issue
    )

    assert "Insufficient data" in result


@pytest.mark.parametrize(
    "priority, expected",
    [
        ("Critical", "Escalate"),
        ("High", "Prioritize investigation"),
        ("Medium", "Schedule investigation"),
        ("Low", "Monitor"),
        ("Unknown", "Review missing")
    ]
)
def test_recommended_actions(priority, expected):
    issue = create_issue()
    issue["priority_level"] = priority

    result = PriorityExplainer().recommend_action(
        issue
    )

    assert expected in result


def test_critical_review_action():
    issue = create_issue()
    issue["requires_critical_review"] = 1

    result = PriorityExplainer().recommend_action(
        issue
    )

    assert "Review immediately" in result


def test_closed_issue_action():
    issue = create_issue()
    issue["state"] = "closed"

    result = PriorityExplainer().recommend_action(
        issue
    )

    assert result == "Retain for historical analysis."


def test_dataset_explanation():
    dataframe = pd.DataFrame([create_issue()])

    result = PriorityExplainer().explain_dataset(
        dataframe
    )

    assert "top_priority_factor" in result.columns
    assert "priority_explanation" in result.columns
    assert "recommended_action" in result.columns   