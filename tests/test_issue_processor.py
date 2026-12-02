from src.issue_processor import IssueProcessor


def test_process_issue():
    processor = IssueProcessor()

    issue = {
        "id": 100,
        "number": 10,
        "title": "Application crashes",
        "body": "Application crashes during startup.",
        "state": "open",
        "user": {"login": "testuser"},
        "comments": 5,
        "reactions": {"total_count": 3},
        "labels": [
            {"name": "bug"},
            {"name": "security"}
        ],
        "assignees": [{"login": "developer"}]
    }

    result = processor.process_issue(issue)

    assert result["issue_id"] == 100
    assert result["issue_number"] == 10
    assert result["author"] == "testuser"
    assert result["comments_count"] == 5
    assert result["reactions_count"] == 3
    assert result["labels_count"] == 2
    assert result["assignees_count"] == 1
    assert len(result) == 17


def test_missing_optional_fields():
    processor = IssueProcessor()

    issue = {
        "id": 101,
        "number": 11,
        "title": "Test issue"
    }

    result = processor.process_issue(issue)

    assert result["body"] == ""
    assert result["author"] is None
    assert result["comments_count"] == 0
    assert result["reactions_count"] == 0
    assert result["labels"] == []
    assert result["labels_count"] == 0


def test_null_body():
    processor = IssueProcessor()

    result = processor.process_issue({"body": None})

    assert result["body"] == ""


def test_null_user():
    processor = IssueProcessor()

    result = processor.process_issue({"user": None})

    assert result["author"] is None


def test_process_multiple_issues():
    processor = IssueProcessor()

    issues = [
        {"id": 1, "title": "First issue"},
        {"id": 2, "title": "Second issue"}
    ]

    result = processor.process_issues(issues)

    assert len(result) == 2
    assert result[0]["issue_id"] == 1
    assert result[1]["issue_id"] == 2


def test_process_empty_list():
    processor = IssueProcessor()

    assert processor.process_issues([]) == []