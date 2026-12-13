import pandas as pd
import pytest

from src.csv_sanitizer import CSVSanitizer
from src.code_analysis.path_validator import PathValidator


@pytest.mark.parametrize(
    "value",
    [
        "=1+1",
        "+1+1",
        "-1+1",
        "@SUM(A1:A5)",
        "  =1+1",
        "\t=1+1",
        "\r=1+1",
        "\n=1+1"
    ]
)
def test_formula_sanitization(value):

    assert CSVSanitizer.sanitize_value(
        value
    ) == "'" + value


@pytest.mark.parametrize(
    "value",
    [
        "Normal issue title",
        "Application crashes",
        "",
        100,
        -50,
        3.14,
        None
    ]
)
def test_safe_values_unchanged(value):

    assert CSVSanitizer.sanitize_value(
        value
    ) == value


def test_dataframe_sanitization():

    original = pd.DataFrame({
        "title": ["=1+1", "Normal issue"],
        "score": [50, 20]
    })

    sanitized = CSVSanitizer.sanitize_dataframe(
        original
    )

    assert sanitized.iloc[0]["title"] == "'=1+1"
    assert original.iloc[0]["title"] == "=1+1"
    assert sanitized.iloc[0]["score"] == 50


def test_csv_encoding():

    dataset = pd.DataFrame({
        "title": ["=1+1"]
    })

    result = CSVSanitizer.to_csv(dataset)

    assert isinstance(result, bytes)
    assert "'=1+1" in result.decode("utf-8-sig")


@pytest.mark.parametrize(
    "path",
    [
        "src/main.py",
        "tests/test_main.py",
        "app.py",
        "package/subpackage/module.py",
        "source files/example.py"
    ]
)
def test_safe_paths(path):

    assert PathValidator.is_safe(path)


@pytest.mark.parametrize(
    "path",
    [
        "../outside.py",
        "src/../../outside.py",
        "/absolute.py",
        "C:/Windows/example.py",
        "src\\example.py",
        "src//example.py",
        "src/./example.py",
        "src/NUL.py",
        "src/CON.py",
        "src/COM1.py",
        "src/LPT1.py",
        "src/example.py:stream",
        "src/example?.py",
        "src/folder./example.py",
        "src/folder /example.py",
        "src/\x00example.py",
        "",
        None
    ]
)
def test_unsafe_paths(path):

    assert not PathValidator.is_safe(path)