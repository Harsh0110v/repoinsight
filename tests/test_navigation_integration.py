from pathlib import Path

import pytest

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


FEATURE_PAGES = [
    "Repository Analysis",
    "Issue Prioritization",
    "Duplicate Detection",
    "Priority Prediction",
    "Repository Analytics",
    "Code Risk Analysis",
    "Developer Recommendations",
    "Research Evaluation"
]


@pytest.fixture
def application():

    return AppTest.from_file(
        str(APP_PATH),
        default_timeout=30
    ).run()


def test_all_feature_buttons_exist(application):

    labels = [
        button.label
        for button in application.button
    ]

    for page in FEATURE_PAGES:

        assert f"Open {page}" in labels


@pytest.mark.parametrize("page", FEATURE_PAGES)
def test_feature_navigation(application, page):

    button = next(
        button
        for button in application.button
        if button.label == f"Open {page}"
    )

    button.click().run()

    assert not application.exception

    assert (
        application.session_state["navigation_page"]
        == page
    )

    assert application.sidebar.radio[0].value == page


def test_return_to_overview(application):

    button = next(
        button
        for button in application.button
        if button.label == "Open Repository Analysis"
    )

    button.click().run()

    application.sidebar.radio[0].set_value(
        "Overview"
    ).run()

    assert not application.exception

    assert application.title[0].value == "RepoInsight"


def test_navigation_preserves_repository(application):

    repository_url = "https://github.com/pallets/flask"

    application.session_state["repository_url"] = (
        repository_url
    )

    button = next(
        button
        for button in application.button
        if button.label == "Open Developer Recommendations"
    )

    button.click().run()

    assert not application.exception

    assert (
        application.session_state["repository_url"]
        == repository_url
    )


def test_reset_clears_developer_analysis(application):

    application.session_state[
        "developer_analysis_result"
    ] = {"repository": "pallets/flask"}

    application.session_state[
        "developer_repository_url"
    ] = "https://github.com/pallets/flask"

    reset_button = next(
        button
        for button in application.button
        if button.label == "Reset Analysis"
    )

    reset_button.click().run()

    assert not application.exception

    assert (
        application.session_state[
            "developer_analysis_result"
        ] is None
    )

    assert (
        application.session_state[
            "developer_repository_url"
        ] == ""
    )