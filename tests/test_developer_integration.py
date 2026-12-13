from unittest.mock import Mock

import pytest

from src.developer_analysis.developer_service import (
    DeveloperService
)

from src.developer_analysis.participation_collector import (
    ParticipationCollector
)


@pytest.fixture
def service():

    service = DeveloperService()

    service.contributor_collector.collect_contributors = Mock(
        return_value=[
            {
                "id": 1,
                "login": "developer",
                "contributions": 100,
                "html_url": "https://github.com/developer",
                "avatar_url": ""
            },
            {
                "id": 2,
                "login": "inactive",
                "contributions": 200,
                "html_url": "https://github.com/inactive",
                "avatar_url": ""
            }
        ]
    )

    service.participation_collector.collect_participation = Mock(
        return_value=[
            {
                "username": "developer",
                "issue_number": 10,
                "title": "Async coroutine error",
                "body": "Await fails in asynchronous functions",
                "labels": ["async", "bug"],
                "closed_at": "2026-01-01T10:00:00Z",
                "is_author": False,
                "is_assignee": True,
                "is_commenter": True
            }
        ]
    )

    return service


def test_repository_profile_pipeline(service):

    result = service.build_repository_profiles(
        "https://github.com/example/project"
    )

    assert result["repository"] == "example/project"
    assert result["contributors"] == 2
    assert result["participation_records"] == 1
    assert result["experienced_contributors"] == 1
    assert result["history_coverage"] == 50


def test_complete_recommendation_pipeline(service):

    result = service.build_repository_profiles(
        "https://github.com/example/project"
    )

    recommendations = service.recommend_developers(
        "Async coroutine failure",
        "Await raises an exception",
        result["profiles"]
    )

    assert len(recommendations) == 1

    developer = recommendations.iloc[0]

    assert developer["username"] == "developer"
    assert developer["recommendation_rank"] == 1
    assert developer["recommendation_score"] > 0
    assert developer["recommendation_explanation"]


def test_unrelated_issue_pipeline(service):

    result = service.build_repository_profiles(
        "https://github.com/example/project"
    )

    recommendations = service.recommend_developers(
        "Quantum spectroscopy",
        "Hadronic resonance",
        result["profiles"]
    )

    assert recommendations.empty


def test_empty_contributor_collection(service):

    service.contributor_collector.collect_contributors = Mock(
        return_value=[]
    )

    with pytest.raises(
        ValueError,
        match="No eligible contributors"
    ):

        service.build_repository_profiles(
            "https://github.com/example/project"
        )


def test_empty_participation_collection(service):

    service.participation_collector.collect_participation = Mock(
        return_value=[]
    )

    result = service.build_repository_profiles(
        "https://github.com/example/project"
    )

    assert result["contributors"] == 2
    assert result["experienced_contributors"] == 0
    assert result["history_coverage"] == 0


def test_invalid_repository_url(service):

    with pytest.raises(ValueError):

        service.build_repository_profiles(
            "invalid-url"
        )


def test_participation_roles_and_bot_filtering():

    collector = ParticipationCollector()

    collector.collect_issues = Mock(
        return_value=[
            {
                "number": 10,
                "title": "Async error",
                "body": "Application fails",
                "closed_at": "2026-01-01T10:00:00Z",
                "user": {
                    "login": "Developer",
                    "type": "User"
                },
                "assignees": [
                    {
                        "login": "developer",
                        "type": "User"
                    }
                ],
                "comments": 2,
                "labels": [{"name": "bug"}]
            }
        ]
    )

    collector.collect_comments = Mock(
        return_value=[
            {
                "user": {
                    "login": "DEVELOPER",
                    "type": "User"
                }
            },
            {
                "user": {
                    "login": "automation[bot]",
                    "type": "Bot"
                }
            }
        ]
    )

    records = collector.collect_participation(
        "example",
        "project"
    )

    assert len(records) == 1

    record = records[0]

    assert record["username"] == "developer"
    assert record["is_author"]
    assert record["is_assignee"]
    assert record["is_commenter"]


def test_pull_requests_excluded():

    collector = ParticipationCollector()

    collector.client.get_paginated = Mock(
        return_value=[
            {"number": 1},
            {
                "number": 2,
                "pull_request": {}
            }
        ]
    )

    issues = collector.collect_issues(
        "example",
        "project"
    )

    assert len(issues) == 1
    assert issues[0]["number"] == 1