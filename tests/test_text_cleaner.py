import pandas as pd

from src.text_cleaner import TextCleaner


def test_remove_urls():
    result = TextCleaner().clean_text(
        "Application crashes https://example.com during startup"
    )

    assert result == "Application crashes during startup"


def test_remove_extra_spaces():
    result = TextCleaner().clean_text(
        "Application    crashes    frequently"
    )

    assert result == "Application crashes frequently"


def test_remove_html_comments():
    result = TextCleaner().clean_text(
        "Application <!-- hidden comment --> crashes"
    )

    assert result == "Application crashes"


def test_decode_html_entities():
    result = TextCleaner().clean_text(
        "Python &amp; JavaScript"
    )

    assert result == "Python & JavaScript"


def test_empty_text():
    assert TextCleaner().clean_text("") == ""


def test_null_text():
    assert TextCleaner().clean_text(None) == ""


def test_clean_dataframe():
    dataframe = pd.DataFrame({
        "title": ["Application crashes"],
        "body": ["Error during startup"]
    })

    result = TextCleaner().clean_dataframe(dataframe)

    assert "clean_title" in result.columns
    assert "clean_body" in result.columns
    assert "combined_text" in result.columns

    assert result.iloc[0]["combined_text"] == (
        "Application crashes Error during startup"
    )