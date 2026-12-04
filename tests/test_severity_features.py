import pandas as pd

from src.severity_features import SeverityFeatures


def test_critical_severity():
    assert SeverityFeatures().calculate_text_severity(
        "Critical security vulnerability"
    ) == 4


def test_high_severity():
    assert SeverityFeatures().calculate_text_severity(
        "Application crashes"
    ) == 3


def test_medium_severity():
    assert SeverityFeatures().calculate_text_severity(
        "Unexpected error"
    ) == 2


def test_low_severity():
    assert SeverityFeatures().calculate_text_severity(
        "Update documentation"
    ) == 1


def test_security_label():
    assert SeverityFeatures().calculate_label_severity(
        ["security"]
    ) == 4


def test_bug_label():
    assert SeverityFeatures().calculate_label_severity(
        ["bug"]
    ) == 3


def test_empty_labels():
    assert SeverityFeatures().calculate_label_severity(
        []
    ) == 1


def test_label_normalization():
    assert SeverityFeatures().has_label(
        [" BUG "],
        {"bug"}
    ) == 1


def test_combined_severity():
    dataframe = pd.DataFrame({
        "combined_text": ["Update documentation"],
        "labels": [["security"]]
    })

    result = SeverityFeatures().generate_features(
        dataframe
    )

    assert result.iloc[0]["text_severity"] == 1
    assert result.iloc[0]["label_severity"] == 4
    assert result.iloc[0]["severity_score"] == 4
    assert result.iloc[0]["is_security"] == 1