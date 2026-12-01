import pytest

from src.url_parser import parse_repository_url


def test_valid_repository_url():
    owner, repository = parse_repository_url(
        "https://github.com/pallets/flask"
    )

    assert owner == "pallets"
    assert repository == "flask"


def test_url_with_git_extension():
    owner, repository = parse_repository_url(
        "https://github.com/pallets/flask.git"
    )

    assert owner == "pallets"
    assert repository == "flask"


def test_url_with_trailing_slash():
    owner, repository = parse_repository_url(
        "https://github.com/pallets/flask/"
    )

    assert owner == "pallets"
    assert repository == "flask"


def test_url_with_extra_spaces():
    owner, repository = parse_repository_url(
        "  https://github.com/pallets/flask  "
    )

    assert owner == "pallets"
    assert repository == "flask"


def test_invalid_website():
    with pytest.raises(ValueError):
        parse_repository_url("https://google.com")


def test_missing_repository_name():
    with pytest.raises(ValueError):
        parse_repository_url("https://github.com/pallets")


def test_invalid_url():
    with pytest.raises(ValueError):
        parse_repository_url("invalid-url")


def test_empty_url():
    with pytest.raises(ValueError):
        parse_repository_url("")


def test_issue_page_url():
    with pytest.raises(ValueError):
        parse_repository_url(
            "https://github.com/pallets/flask/issues/123"
        )


def test_invalid_owner_name():
    with pytest.raises(ValueError):
        parse_repository_url(
            "https://github.com/invalid@owner/flask"
        )