import pandas as pd
import pytest

from src.developer_analysis.expertise_matcher import (
    ExpertiseMatcher
)
from src.developer_analysis.recommendation_scorer import (
    RecommendationScorer
)
from src.developer_analysis.recommendation_engine import (
    RecommendationEngine
)
from src.developer_analysis.recommendation_explainer import (
    RecommendationExplainer
)
from src.developer_analysis.participation_processor import (
    ParticipationProcessor
)


@pytest.fixture
def profiles():

    return pd.DataFrame([
        {
            "username": "async_developer",
            "expertise_text": "async await coroutine asynchronous",
            "expertise_labels": ["async"],
            "historical_issues": 20,
            "recent_issues": 5,
            "contributions": 100
        },
        {
            "username": "docs_developer",
            "expertise_text": "documentation tutorial examples",
            "expertise_labels": ["docs"],
            "historical_issues": 20,
            "recent_issues": 5,
            "contributions": 100
        },
        {
            "username": "inactive_developer",
            "expertise_text": "",
            "expertise_labels": [],
            "historical_issues": 0,
            "recent_issues": 0,
            "contributions": 2000
        }
    ])


def test_async_expertise_matching(profiles):

    result = ExpertiseMatcher().match(
        "async coroutine",
        "await asynchronous",
        profiles
    )

    best = result.sort_values(
        "expertise_similarity",
        ascending=False
    ).iloc[0]

    assert best["username"] == "async_developer"


def test_documentation_expertise_matching(profiles):

    result = ExpertiseMatcher().match(
        "documentation tutorial",
        "examples",
        profiles
    )

    best = result.sort_values(
        "expertise_similarity",
        ascending=False
    ).iloc[0]

    assert best["username"] == "docs_developer"


def test_similarity_bounds(profiles):

    result = ExpertiseMatcher().match(
        "async",
        "coroutine",
        profiles
    )

    assert result["expertise_similarity"].between(
        0, 1
    ).all()


def test_unrelated_text(profiles):

    result = ExpertiseMatcher().match(
        "quantum spectroscopy",
        "hadronic resonance",
        profiles
    )

    assert (result["expertise_similarity"] == 0).all()


def test_empty_vocabulary(profiles):

    profiles["expertise_text"] = ""

    result = ExpertiseMatcher().match(
        "async",
        "",
        profiles
    )

    assert (result["expertise_similarity"] == 0).all()


def test_empty_profiles(profiles):

    result = ExpertiseMatcher().match(
        "async",
        "",
        profiles.iloc[0:0]
    )

    assert result.empty


def test_recommendation_score_bounds(profiles):

    profiles["expertise_similarity"] = [1, 0.5, 0]

    result = RecommendationScorer().calculate_scores(
        profiles
    )

    assert result["recommendation_score"].between(
        0, 100
    ).all()


def test_maximum_recommendation_score(profiles):

    dataset = profiles.iloc[[0]].copy()

    dataset["expertise_similarity"] = 1
    dataset["historical_issues"] = 100
    dataset["recent_issues"] = 20
    dataset["contributions"] = 2000

    result = RecommendationScorer().calculate_scores(
        dataset
    )

    assert result.iloc[0]["recommendation_score"] == 100


def test_zero_recommendation_score(profiles):

    dataset = profiles.iloc[[0]].copy()

    dataset["expertise_similarity"] = 0
    dataset["historical_issues"] = 0
    dataset["recent_issues"] = 0
    dataset["contributions"] = 0

    result = RecommendationScorer().calculate_scores(
        dataset
    )

    assert result.iloc[0]["recommendation_score"] == 0


def test_recommendation_ranking(profiles):

    result = RecommendationEngine().recommend(
        "async coroutine",
        "await asynchronous",
        profiles
    )

    assert result.iloc[0]["username"] == "async_developer"
    assert result.iloc[0]["recommendation_rank"] == 1


def test_exclude_contributors_without_history(profiles):

    profiles.loc[2, "expertise_text"] = "async coroutine"

    result = RecommendationEngine().recommend(
        "async coroutine",
        "",
        profiles
    )

    assert "inactive_developer" not in (
        result["username"].tolist()
    )


def test_no_matching_developers(profiles):

    result = RecommendationEngine().recommend(
        "quantum spectroscopy",
        "",
        profiles
    )

    assert result.empty


def test_maximum_recommendations(profiles):

    result = RecommendationEngine().recommend(
        "async documentation",
        "coroutine tutorial",
        profiles,
        top_n=1
    )

    assert len(result) == 1


@pytest.mark.parametrize("top_n", [0, -1, 6, 10])
def test_invalid_recommendation_limit(profiles, top_n):

    with pytest.raises(ValueError):

        RecommendationEngine().recommend(
            "async",
            "",
            profiles,
            top_n=top_n
        )


@pytest.mark.parametrize("title", ["", " ", None])
def test_invalid_issue_title(profiles, title):

    with pytest.raises(ValueError):

        RecommendationEngine().recommend(
            title,
            "",
            profiles
        )


def test_recommendation_explanation(profiles):

    result = RecommendationEngine().recommend(
        "async coroutine",
        "",
        profiles
    )

    developer = result.iloc[0]

    assert developer["recommendation_explanation"]
    assert developer["recommendation_reasons"]
    assert developer["main_recommendation_factor"]


def test_limited_history_warning(profiles):

    dataset = profiles.iloc[[0]].copy()

    dataset["historical_issues"] = 1
    dataset["expertise_similarity"] = 0.5

    scored = RecommendationScorer().calculate_scores(
        dataset
    )

    explanation = RecommendationExplainer().explain(
        scored.iloc[0]
    )

    assert any(
        "Limited historical evidence" in reason
        for reason in explanation["recommendation_reasons"]
    )


def test_original_profiles_unchanged(profiles):

    original = profiles.copy(deep=True)

    RecommendationEngine().recommend(
        "async",
        "",
        profiles
    )

    pd.testing.assert_frame_equal(
        profiles,
        original
    )


def test_participation_processing():

    record = {
        "username": "Developer",
        "issue_number": 10,
        "title": "Async error",
        "body": "Application fails",
        "labels": ["Bug", "bug", "Async"],
        "closed_at": "2026-01-01T10:00:00Z",
        "is_author": True,
        "is_assignee": False,
        "is_commenter": True
    }

    result = ParticipationProcessor().process(
        [record, record]
    )

    assert len(result) == 1
    assert result.iloc[0]["username"] == "developer"
    assert result.iloc[0]["labels"] == ["async", "bug"]
    assert result.iloc[0]["is_commenter"]


def test_empty_participation():

    result = ParticipationProcessor().process([])

    assert result.empty
    assert "combined_text" in result.columns