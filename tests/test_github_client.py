from unittest.mock import Mock, patch

import pytest
import requests

from src.github_client import GitHubClient, GitHubAPIError


def test_get_repository():
    response = Mock()
    response.status_code = 200
    response.json.return_value = {
        "full_name": "pallets/flask",
        "language": "Python",
        "stargazers_count": 75000
    }

    with patch("src.github_client.requests.get", return_value=response):
        client = GitHubClient()
        result = client.get_repository("pallets", "flask")

    assert result["full_name"] == "pallets/flask"
    assert result["language"] == "Python"


def test_repository_not_found():
    response = Mock()
    response.status_code = 404

    with patch("src.github_client.requests.get", return_value=response):
        with pytest.raises(GitHubAPIError, match="not found"):
            GitHubClient().get_repository("test", "missing")


def test_authentication_failure():
    response = Mock()
    response.status_code = 401

    with patch("src.github_client.requests.get", return_value=response):
        with pytest.raises(GitHubAPIError, match="authentication failed"):
            GitHubClient().get_repository("pallets", "flask")


def test_rate_limit():
    response = Mock()
    response.status_code = 403
    response.headers = {"X-RateLimit-Remaining": "0"}

    with patch("src.github_client.requests.get", return_value=response):
        with pytest.raises(GitHubAPIError, match="rate limit"):
            GitHubClient().get_repository("pallets", "flask")


def test_too_many_requests():
    response = Mock()
    response.status_code = 429

    with patch("src.github_client.requests.get", return_value=response):
        with pytest.raises(GitHubAPIError, match="rate limit"):
            GitHubClient().get_repository("pallets", "flask")


def test_request_timeout():
    with patch(
        "src.github_client.requests.get",
        side_effect=requests.exceptions.Timeout
    ):
        with pytest.raises(GitHubAPIError, match="timed out"):
            GitHubClient().get_repository("pallets", "flask")


def test_connection_error():
    with patch(
        "src.github_client.requests.get",
        side_effect=requests.exceptions.ConnectionError
    ):
        with pytest.raises(GitHubAPIError, match="Unable to connect"):
            GitHubClient().get_repository("pallets", "flask")


def test_server_error():
    response = Mock()
    response.status_code = 500

    with patch("src.github_client.requests.get", return_value=response):
        with pytest.raises(GitHubAPIError, match="status 500"):
            GitHubClient().get_repository("pallets", "flask")


def test_invalid_json_response():
    response = Mock()
    response.status_code = 200
    response.json.side_effect = ValueError("Invalid JSON")

    with patch("src.github_client.requests.get", return_value=response):
        with pytest.raises(GitHubAPIError, match="invalid response"):
            GitHubClient().get_repository("pallets", "flask")