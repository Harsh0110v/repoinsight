from unittest.mock import patch

import pytest

from src.priority_issue_collector import PriorityIssueCollector


@pytest.fixture
def collector():
    return PriorityIssueCollector()


def test_collect_by_label(collector):
    records = [
        {"id": 1, "title": "First issue"},
        {"id": 2, "title": "Second issue"}
    ]

    with patch.object(
        collector.client,
        "get_paginated",
        return_value=records
    ):
        result = collector.collect_by_label(
            "flutter", "flutter", "P0"
        )

    assert len(result) == 2


def test_pull_requests_excluded(collector):
    records = [
        {"id": 1},
        {"id": 2, "pull_request": {}}
    ]

    with patch.object(
        collector.client,
        "get_paginated",
        return_value=records
    ):
        result = collector.collect_by_label(
            "flutter", "flutter", "P0"
        )

    assert len(result) == 1
    assert result[0]["id"] == 1


def test_collection_limit(collector):
    records = [
        {"id": index}
        for index in range(10)
    ]

    with patch.object(
        collector.client,
        "get_paginated",
        return_value=records
    ):
        result = collector.collect_by_label(
            "flutter",
            "flutter",
            "P0",
            max_issues=3
        )

    assert len(result) == 3


def test_empty_response(collector):
    with patch.object(
        collector.client,
        "get_paginated",
        return_value=[]
    ):
        result = collector.collect_by_label(
            "flutter", "flutter", "P0"
        )

    assert result == []


def test_invalid_issue_limit(collector):
    with pytest.raises(ValueError):
        collector.collect_by_label(
            "flutter",
            "flutter",
            "P0",
            max_issues=0
        )


def test_invalid_page_limit(collector):
    with pytest.raises(ValueError):
        collector.collect_by_label(
            "flutter",
            "flutter",
            "P0",
            max_pages=0
        )


def test_unsupported_repository(collector):
    with pytest.raises(ValueError):
        collector.collect_repository(
            "unknown/repository"
        )


def test_correct_api_parameters(collector):
    with patch.object(
        collector.client,
        "get_paginated",
        return_value=[]
    ) as mocked:

        collector.collect_by_label(
            "flutter",
            "flutter",
            "P0",
            max_pages=3
        )

        mocked.assert_called_once_with(
            "repos/flutter/flutter/issues",
            params={
                "state": "all",
                "labels": "P0",
                "sort": "created",
                "direction": "desc"
            },
            max_pages=3
        )


def test_repository_collection(collector):
    issue = {
        "id": 1,
        "number": 10,
        "title": "Application crashes",
        "labels": [{"name": "P0"}]
    }

    with patch.object(
        collector,
        "collect_by_label",
        return_value=[issue]
    ):
        dataframe, statistics = (
            collector.collect_repository(
                "flutter/flutter"
            )
        )

    assert len(dataframe) == 1
    assert len(statistics) == 4
    assert dataframe.iloc[0]["repository"] == "flutter"
    assert dataframe.iloc[0]["issue_id"] == 1


def test_empty_repository(collector):
    with patch.object(
        collector,
        "collect_by_label",
        return_value=[]
    ):
        dataframe, statistics = (
            collector.collect_repository(
                "flutter/flutter"
            )
        )

    assert dataframe.empty
    assert len(statistics) == 4