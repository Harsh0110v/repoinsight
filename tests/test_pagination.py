from unittest.mock import patch

import pytest

from src.github_client import GitHubClient, GitHubAPIError


def test_single_page():
    client = GitHubClient()

    issues = [
        {"id": 1},
        {"id": 2}
    ]

    with patch.object(client, "get", return_value=issues):
        result = client.get_paginated("repos/test/repo/issues")

    assert len(result) == 2


def test_multiple_pages():
    client = GitHubClient()

    first_page = [{"id": i} for i in range(1, 101)]
    second_page = [{"id": i} for i in range(101, 111)]

    with patch.object(
        client,
        "get",
        side_effect=[first_page, second_page]
    ) as mock_get:

        result = client.get_paginated(
            "repos/test/repo/issues"
        )

    assert len(result) == 110
    assert mock_get.call_count == 2


def test_empty_page():
    client = GitHubClient()

    with patch.object(client, "get", return_value=[]):
        result = client.get_paginated("repos/test/repo/issues")

    assert result == []


def test_maximum_pages():
    client = GitHubClient()

    full_page = [{"id": i} for i in range(100)]

    with patch.object(
        client,
        "get",
        return_value=full_page
    ) as mock_get:

        result = client.get_paginated(
            "repos/test/repo/issues",
            max_pages=2
        )

    assert len(result) == 200
    assert mock_get.call_count == 2


def test_invalid_response():
    client = GitHubClient()

    with patch.object(
        client,
        "get",
        return_value={"message": "Invalid response"}
    ):
        with pytest.raises(GitHubAPIError):
            client.get_paginated("repos/test/repo/issues")


def test_invalid_maximum_pages():
    client = GitHubClient()

    with pytest.raises(ValueError):
        client.get_paginated(
            "repos/test/repo/issues",
            max_pages=0
        )


def test_get_rate_limit():
    client = GitHubClient()

    response = {
        "resources": {
            "core": {
                "limit": 60,
                "remaining": 45,
                "used": 15
            }
        }
    }

    with patch.object(client, "get", return_value=response):
        result = client.get_rate_limit()

    assert result["limit"] == 60
    assert result["remaining"] == 45
    assert result["used"] == 15