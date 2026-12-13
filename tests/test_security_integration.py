import base64
from unittest.mock import Mock

import pandas as pd
import pytest

from dashboard.components.export_panel import dataframe_to_csv
from src.code_analysis.github_source_collector import (
    GitHubSourceCollector
)


REPOSITORY_URL = "https://github.com/example/project"


@pytest.fixture
def collector():

    collector = GitHubSourceCollector()

    collector.client.get_repository = Mock(
        return_value={"default_branch": "main"}
    )

    return collector


def make_tree_item(path, sha="example123"):

    return {
        "path": path,
        "mode": "100644",
        "type": "blob",
        "sha": sha,
        "size": 100
    }


def make_blob():

    return {
        "encoding": "base64",
        "content": base64.b64encode(
            b"print('Hello')\n"
        ).decode("ascii")
    }


def test_dashboard_csv_export_is_sanitized():

    dataset = pd.DataFrame({
        "title": ["=1+1", "Normal issue"],
        "score": [50, 20]
    })

    result = dataframe_to_csv(dataset).decode(
        "utf-8-sig"
    )

    assert "'=1+1" in result
    assert "Normal issue" in result
    assert dataset.iloc[0]["title"] == "=1+1"


@pytest.mark.parametrize(
    "path",
    [
        "../outside.py",
        "src/NUL.py",
        "src/COM1.py",
        "src/example.py:stream",
        "C:/outside.py",
        "src\\example.py"
    ]
)
def test_unsafe_remote_paths(
    collector,
    tmp_path,
    path
):

    collector.client.get = Mock(
        return_value={
            "tree": [make_tree_item(path)],
            "truncated": False
        }
    )

    result = collector.collect(
        REPOSITORY_URL,
        tmp_path
    )

    assert result["available_files"] == 0
    assert result["downloaded_files"] == 0
    assert collector.client.get.call_count == 1
    assert not list(tmp_path.rglob("*"))


def test_invalid_base64_rejected(
    collector,
    tmp_path
):

    collector.client.get = Mock(
        side_effect=[
            {
                "tree": [make_tree_item("example.py")],
                "truncated": False
            },
            {
                "encoding": "base64",
                "content": "invalid!!!"
            }
        ]
    )

    result = collector.collect(
        REPOSITORY_URL,
        tmp_path
    )

    assert result["downloaded_files"] == 0
    assert len(result["errors"]) == 1
    assert not (tmp_path / "example.py").exists()


def test_case_insensitive_duplicate_paths(
    collector,
    tmp_path
):

    collector.client.get = Mock(
        side_effect=[
            {
                "tree": [
                    make_tree_item("Example.py", "sha1"),
                    make_tree_item("example.py", "sha2")
                ],
                "truncated": False
            },
            make_blob()
        ]
    )

    result = collector.collect(
        REPOSITORY_URL,
        tmp_path
    )

    assert result["available_files"] == 2
    assert result["downloaded_files"] == 1
    assert len(result["errors"]) == 1


def test_branch_url_encoding(
    collector,
    tmp_path
):

    collector.client.get_repository = Mock(
        return_value={
            "default_branch": "release/version-2"
        }
    )

    collector.client.get = Mock(
        return_value={
            "tree": [],
            "truncated": False
        }
    )

    collector.collect(
        REPOSITORY_URL,
        tmp_path
    )

    endpoint = collector.client.get.call_args.args[0]

    assert endpoint.endswith(
        "/git/trees/release%2Fversion-2"
    )