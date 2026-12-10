import pandas as pd
import pytest
from pathlib import Path
from streamlit.testing.v1 import AppTest

from dashboard.config import NAVIGATION_PAGES
from dashboard.components.export_panel import dataframe_to_csv


@pytest.fixture
def app():
    app_path = Path(__file__).resolve().parents[1] / "app.py"

    return AppTest.from_file(
        str(app_path),
        default_timeout=30
    ).run()

def test_dashboard_starts(app):
    assert len(app.exception) == 0


def test_overview_title(app):
    assert app.title[0].value == "RepoInsight"


def test_navigation_options(app):
    assert list(app.sidebar.radio[0].options) == NAVIGATION_PAGES


def test_default_navigation(app):
    assert app.sidebar.radio[0].value == "Overview"


@pytest.mark.parametrize(
    "page",
    NAVIGATION_PAGES
)
def test_page_navigation(app, page):
    app.sidebar.radio[0].set_value(page).run()

    assert len(app.exception) == 0


def test_initial_analysis_state(app):
    assert app.session_state["analysis_completed"] is False


def test_initial_repository_name(app):
    assert app.session_state["repository_name"] == ""


def test_reset_analysis(app):
    app.session_state["repository_name"] = "flask"
    app.session_state["repository_owner"] = "pallets"
    app.session_state["analysis_completed"] = True

    app.sidebar.button[0].click().run()

    assert app.session_state["repository_name"] == ""
    assert app.session_state["analysis_completed"] is False


def test_repository_analysis_form(app):
    app.sidebar.radio[0].set_value(
        "Repository Analysis"
    ).run()

    assert len(app.text_input) >= 1


def test_empty_repository_url(app):
    app.sidebar.radio[0].set_value(
        "Repository Analysis"
    ).run()

    submit_button = next(
        button
        for button in app.button
        if button.label == "Analyze Repository"
    )

    submit_button.click().run()

    assert any(
        "Please enter" in error.value
        for error in app.error
    )


def test_csv_export():
    dataframe = pd.DataFrame({
        "issue_number": [1, 2],
        "priority": ["High", "Low"]
    })

    result = dataframe_to_csv(dataframe)

    assert isinstance(result, bytes)

    content = result.decode("utf-8-sig")

    assert "issue_number,priority" in content
    assert "1,High" in content
    assert "2,Low" in content


def test_empty_csv_export():
    dataframe = pd.DataFrame(
        columns=["issue_number", "priority"]
    )

    result = dataframe_to_csv(dataframe)

    assert "issue_number,priority" in result.decode(
        "utf-8-sig"
    )