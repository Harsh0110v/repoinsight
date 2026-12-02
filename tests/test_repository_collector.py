from unittest.mock import patch

import pandas as pd
import pytest

from src.repository_collector import RepositoryCollector
from src.dataset_storage import DatasetStorage
from src.github_client import GitHubAPIError


@pytest.fixture
def collector(tmp_path):
    instance = RepositoryCollector()
    instance.storage = DatasetStorage(tmp_path)

    return instance


def create_dataset(issue_id, owner, repository):
    return pd.DataFrame([
        {
            "issue_id": issue_id,
            "repository_owner": owner,
            "repository": repository,
            "title": "Sample issue",
            "labels": ["bug"]
        }
    ])


def test_collect_single_repository(collector):
    dataset = create_dataset(1, "test", "repo")

    with patch.object(
        collector.builder,
        "build_dataset",
        return_value=dataset
    ):
        result, reports = collector.collect_repositories([
            "https://github.com/test/repo"
        ])

    assert len(result) == 1
    assert reports[0]["status"] == "success"


def test_collect_multiple_repositories(collector):
    first = create_dataset(1, "test", "repo1")
    second = create_dataset(2, "test", "repo2")

    with patch.object(
        collector.builder,
        "build_dataset",
        side_effect=[first, second]
    ):
        result, reports = collector.collect_repositories([
            "https://github.com/test/repo1",
            "https://github.com/test/repo2"
        ])

    assert len(result) == 2
    assert len(reports) == 2


def test_duplicate_repository_urls(collector):
    dataset = create_dataset(1, "test", "repo")

    with patch.object(
        collector.builder,
        "build_dataset",
        return_value=dataset
    ) as mock_build:
        result, reports = collector.collect_repositories([
            "https://github.com/test/repo",
            "https://github.com/test/repo"
        ])

    assert mock_build.call_count == 1
    assert len(result) == 1


def test_duplicate_issue_ids(collector):
    first = create_dataset(1, "test", "repo1")
    second = create_dataset(1, "test", "repo2")

    with patch.object(
        collector.builder,
        "build_dataset",
        side_effect=[first, second]
    ):
        result, reports = collector.collect_repositories([
            "https://github.com/test/repo1",
            "https://github.com/test/repo2"
        ])

    assert len(result) == 1
    assert result["issue_id"].duplicated().sum() == 0


def test_invalid_repository_url(collector):
    result, reports = collector.collect_repositories([
        "https://google.com"
    ])

    assert result.empty
    assert reports[0]["status"] == "failed"


def test_empty_repository(collector):
    with patch.object(
        collector.builder,
        "build_dataset",
        return_value=pd.DataFrame()
    ):
        result, reports = collector.collect_repositories([
            "https://github.com/test/repo"
        ])

    assert result.empty
    assert reports[0]["status"] == "empty"


def test_api_failure(collector):
    with patch.object(
        collector.builder,
        "build_dataset",
        side_effect=GitHubAPIError("API request failed")
    ):
        result, reports = collector.collect_repositories([
            "https://github.com/test/repo"
        ])

    assert result.empty
    assert reports[0]["status"] == "failed"


def test_empty_repository_list(collector):
    result, reports = collector.collect_repositories([])

    assert result.empty
    assert result.shape == (0, 19)
    assert reports == []


def test_continue_after_failure(collector):
    dataset = create_dataset(2, "test", "repo2")

    with patch.object(
        collector.builder,
        "build_dataset",
        side_effect=[
            GitHubAPIError("Repository not found"),
            dataset
        ]
    ):
        result, reports = collector.collect_repositories([
            "https://github.com/test/repo1",
            "https://github.com/test/repo2"
        ])

    assert len(result) == 1
    assert reports[0]["status"] == "failed"
    assert reports[1]["status"] == "success"