import base64
from unittest.mock import Mock

import pytest

from src.code_analysis.github_source_collector import (
    GitHubSourceCollector
)


REPOSITORY_URL = "https://github.com/example/project"

SOURCE_CODE = "def greet():\n    return 'Hello'\n"


@pytest.fixture
def collector():

    collector = GitHubSourceCollector()

    collector.client.get_repository = Mock(
        return_value={
            "default_branch": "main"
        }
    )

    collector.client.get = Mock(
        side_effect=[
            {
                "tree": [
                    {
                        "path": "src/example.py",
                        "mode": "100644",
                        "type": "blob",
                        "sha": "example123",
                        "size": len(SOURCE_CODE)
                    }
                ],
                "truncated": False
            },
            {
                "encoding": "base64",
                "content": base64.b64encode(
                    SOURCE_CODE.encode("utf-8")
                ).decode("ascii")
            }
        ]
    )

    return collector


def test_remote_source_collection(collector, tmp_path):

    result = collector.collect(
        REPOSITORY_URL,
        tmp_path
    )

    assert result["downloaded_files"] == 1
    assert result["available_files"] == 1
    assert result["branch"] == "main"

    downloaded = tmp_path / "src" / "example.py"

    assert downloaded.exists()

    assert downloaded.read_text(
        encoding="utf-8"
    ) == SOURCE_CODE


def test_supported_python_file():

    collector = GitHubSourceCollector()

    assert collector.is_supported({
        "path": "src/example.py",
        "mode": "100644",
        "type": "blob",
        "size": 100
    })


@pytest.mark.parametrize(
    "path",
    [
        "README.md",
        "package.json",
        "src/example.js",
        "node_modules/example.py",
        ".venv/example.py",
        "__pycache__/example.py",
        "vendor/example.py"
    ]
)
def test_unsupported_source_files(path):

    collector = GitHubSourceCollector()

    assert not collector.is_supported({
        "path": path,
        "mode": "100644",
        "type": "blob",
        "size": 100
    })


def test_oversized_source_file():

    collector = GitHubSourceCollector()

    assert not collector.is_supported({
        "path": "large.py",
        "mode": "100644",
        "type": "blob",
        "size": 1000000
    })


def test_symbolic_link_excluded():

    collector = GitHubSourceCollector()

    assert not collector.is_supported({
        "path": "example.py",
        "mode": "120000",
        "type": "blob",
        "size": 100
    })


def test_directory_excluded():

    collector = GitHubSourceCollector()

    assert not collector.is_supported({
        "path": "example.py",
        "mode": "040000",
        "type": "tree",
        "size": 100
    })


def test_empty_repository(collector, tmp_path):

    collector.client.get = Mock(
        return_value={
            "tree": [],
            "truncated": False
        }
    )

    result = collector.collect(
        REPOSITORY_URL,
        tmp_path
    )

    assert result["available_files"] == 0
    assert result["downloaded_files"] == 0


def test_truncated_repository_tree(collector, tmp_path):

    collector.client.get = Mock(
        return_value={
            "tree": [],
            "truncated": True
        }
    )

    result = collector.collect(
        REPOSITORY_URL,
        tmp_path
    )

    assert result["tree_truncated"] is True


def test_path_traversal_prevention(collector, tmp_path):

    destination = tmp_path / "downloads"

    destination.mkdir()

    collector.client.get = Mock(
        side_effect=[
            {
                "tree": [
                    {
                        "path": "../escaped.py",
                        "mode": "100644",
                        "type": "blob",
                        "sha": "unsafe123",
                        "size": 100
                    }
                ],
                "truncated": False
            },
            {
                "encoding": "base64",
                "content": base64.b64encode(
                    SOURCE_CODE.encode("utf-8")
                ).decode("ascii")
            }
        ]
    )

    result = collector.collect(
        REPOSITORY_URL,
        destination
    )

    assert result["downloaded_files"] == 0
    assert not (tmp_path / "escaped.py").exists()


def test_invalid_repository_url(collector, tmp_path):

    with pytest.raises(ValueError):

        collector.collect(
            "invalid-url",
            tmp_path
        )