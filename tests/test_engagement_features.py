import math

import pandas as pd
import pytest

from src.engagement_features import EngagementFeatures


def create_dataset():
    return pd.DataFrame({
        "comments_count": [5],
        "reactions_count": [3],
        "assignees_count": [1],
        "issue_age_days": [10]
    })


def test_total_engagement():
    result = EngagementFeatures().generate_features(
        create_dataset()
    )

    assert result.iloc[0]["total_engagement"] == 8


def test_weighted_engagement():
    result = EngagementFeatures().generate_features(
        create_dataset()
    )

    assert result.iloc[0]["weighted_engagement"] == 11


def test_engagement_score():
    result = EngagementFeatures().generate_features(
        create_dataset()
    )

    assert result.iloc[0]["engagement_score"] == (
        pytest.approx(math.log1p(11))
    )


def test_engagement_per_day():
    result = EngagementFeatures().generate_features(
        create_dataset()
    )

    assert result.iloc[0]["engagement_per_day"] == 0.8


def test_zero_age():
    dataframe = create_dataset()
    dataframe["issue_age_days"] = 0

    result = EngagementFeatures().generate_features(
        dataframe
    )

    assert result.iloc[0]["engagement_per_day"] == 8


def test_has_assignee():
    result = EngagementFeatures().generate_features(
        create_dataset()
    )

    assert result.iloc[0]["has_assignee"] == 1


def test_no_engagement():
    dataframe = create_dataset()

    dataframe["comments_count"] = 0
    dataframe["reactions_count"] = 0

    result = EngagementFeatures().generate_features(
        dataframe
    )

    assert result.iloc[0]["engagement_score"] == 0