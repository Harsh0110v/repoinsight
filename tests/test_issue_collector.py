from unittest.mock import patch

from src.issue_collector import IssueCollector


def test_collect_issues():
    collector = IssueCollector()

    records = [
        {"id": 1, "title": "First issue"},
        {"id": 2, "title": "Second issue"}
    ]

    with patch.object(
        collector.client,
        "get_paginated",
        return_value=records
    ):
        result = collector.collect_issues("test", "repo")

    assert len(result) == 2


def test_filter_pull_requests():
    collector = IssueCollector()

    records = [
        {"id": 1, "title": "Bug report"},
        {"id": 2, "pull_request": {}},
        {"id": 3, "title": "Feature request"}
    ]

    with patch.object(
        collector.client,
        "get_paginated",
        return_value=records
    ):
        result = collector.collect_issues("test", "repo")

    assert len(result) == 2
    assert all("pull_request" not in issue for issue in result)


def test_empty_repository():
    collector = IssueCollector()

    with patch.object(
        collector.client,
        "get_paginated",
        return_value=[]
    ):
        result = collector.collect_issues("test", "repo")

    assert result == []


def test_collect_labels():
    collector = IssueCollector()

    labels = [
        {"name": "bug"},
        {"name": "security"}
    ]

    with patch.object(
        collector.client,
        "get_paginated",
        return_value=labels
    ) as mock_get:
        result = collector.collect_labels("test", "repo")

    assert len(result) == 2

    mock_get.assert_called_once_with(
        "repos/test/repo/labels",
        max_pages=3
    )


def test_collect_comments():
    collector = IssueCollector()

    comments = [
        {"id": 1, "body": "I have the same issue."}
    ]

    with patch.object(
        collector.client,
        "get_paginated",
        return_value=comments
    ) as mock_get:
        result = collector.collect_comments("test", "repo", 10)

    assert len(result) == 1

    mock_get.assert_called_once_with(
        "repos/test/repo/issues/10/comments",
        max_pages=2
    )


def test_collect_reactions():
    collector = IssueCollector()

    reactions = [
        {"id": 1, "content": "+1"}
    ]

    with patch.object(
        collector.client,
        "get_paginated",
        return_value=reactions
    ) as mock_get:
        result = collector.collect_reactions("test", "repo", 10)

    assert len(result) == 1

    mock_get.assert_called_once_with(
        "repos/test/repo/issues/10/reactions",
        max_pages=2
    )   