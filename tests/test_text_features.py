import pandas as pd

from src.text_features import TextFeatures


def test_word_count():
    assert TextFeatures().count_words(
        "Application crashes during startup"
    ) == 4


def test_empty_word_count():
    assert TextFeatures().count_words("") == 0


def test_null_word_count():
    assert TextFeatures().count_words(None) == 0


def test_code_block_count():
    text = "Example:\n```python\nprint('Hello')\n```"

    assert TextFeatures().count_code_blocks(text) == 1


def test_error_detection():
    assert TextFeatures().contains_error_message(
        "Unexpected exception during startup"
    ) == 1


def test_no_error_detection():
    assert TextFeatures().contains_error_message(
        "Update project documentation"
    ) == 0


def test_generate_text_features():
    dataframe = pd.DataFrame({
        "clean_title": ["Application error"],
        "clean_body": ["Unexpected error during startup"],
        "combined_text": [
            "Application error Unexpected error during startup"
        ],
        "body": ["Unexpected error during startup"]
    })

    result = TextFeatures().generate_features(dataframe)

    assert result.iloc[0]["title_word_count"] == 2
    assert result.iloc[0]["body_word_count"] == 4
    assert result.iloc[0]["total_word_count"] == 6
    assert result.iloc[0]["contains_error"] == 1
    assert result.iloc[0]["has_description"] == 1