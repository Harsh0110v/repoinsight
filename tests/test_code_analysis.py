import pytest

from src.code_analysis.file_collector import FileCollector
from src.code_analysis.complexity_analyzer import ComplexityAnalyzer
from src.code_analysis.security_analyzer import SecurityAnalyzer
from src.code_analysis.quality_analyzer import QualityAnalyzer
from src.code_analysis.risk_scorer import RiskScorer
from src.code_analysis.risk_classifier import RiskClassifier
from src.code_analysis.risk_explainer import RiskExplainer
from src.code_analysis.analysis_pipeline import CodeAnalysisPipeline

from dashboard.views.code_risk_analysis import is_test_file


@pytest.fixture
def sample_file(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "def add(a, b):\n"
        "    return a + b\n",
        encoding="utf-8"
    )

    return file


@pytest.fixture
def sample_metrics():
    return {
        "maximum_complexity": 10,
        "maintainability_index": 80,
        "security_findings": 1,
        "high_security_findings": 0,
        "medium_security_findings": 1,
        "low_security_findings": 0,
        "quality_findings": 4
    }


def test_collect_python_files(sample_file):
    files = FileCollector().collect_files(
        sample_file.parent
    )

    assert len(files) == 1
    assert files[0]["file_name"] == "example.py"


def test_ignore_unsupported_files(tmp_path):
    (tmp_path / "readme.txt").write_text("Example")

    files = FileCollector().collect_files(tmp_path)

    assert files == []


def test_ignore_excluded_directories(tmp_path):
    directory = tmp_path / ".venv"
    directory.mkdir()

    (directory / "example.py").write_text("x = 1")

    assert FileCollector().collect_files(tmp_path) == []


def test_invalid_directory(tmp_path):
    with pytest.raises(ValueError):
        FileCollector().collect_files(
            tmp_path / "missing"
        )


def test_ignore_large_files(tmp_path):
    file = tmp_path / "large.py"
    file.write_bytes(b"x" * 500001)

    assert FileCollector().collect_files(tmp_path) == []


def test_complexity_analysis(sample_file):
    result = ComplexityAnalyzer().analyze_file(
        sample_file
    )

    assert result["maximum_complexity"] == 1
    assert result["function_count"] == 1
    assert result["source_lines"] == 2


def test_maintainability_range(sample_file):
    result = ComplexityAnalyzer().analyze_file(
        sample_file
    )

    assert 0 <= result["maintainability_index"] <= 100


def test_security_analysis_clean_file(sample_file):
    result = SecurityAnalyzer().analyze_file(
        sample_file
    )

    assert result["security_findings"] == 0


def test_security_analysis_detects_eval(tmp_path):
    file = tmp_path / "unsafe.py"

    file.write_text(
        "def process(value):\n"
        "    return eval(value)\n",
        encoding="utf-8"
    )

    result = SecurityAnalyzer().analyze_file(file)

    assert result["security_findings"] >= 1


def test_quality_analysis_clean_file(sample_file):
    result = QualityAnalyzer().analyze_file(
        sample_file
    )

    assert result["quality_findings"] == 0


def test_quality_analysis_unused_import(tmp_path):
    file = tmp_path / "unused.py"

    file.write_text(
        "import os\n",
        encoding="utf-8"
    )

    result = QualityAnalyzer().analyze_file(file)

    assert result["quality_findings"] >= 1

    assert any(
        item["code"] == "F401"
        for item in result["quality_details"]
    )


def test_risk_score_calculation(sample_metrics):
    result = RiskScorer().calculate_score(
        sample_metrics
    )

    assert result["risk_score"] == pytest.approx(34.5)


def test_risk_score_contributions(sample_metrics):
    result = RiskScorer().calculate_score(
        sample_metrics
    )

    assert result["complexity_contribution"] == 17.5
    assert result["security_contribution"] == 12
    assert result["quality_contribution"] == 5


def test_zero_risk_score(sample_metrics):
    sample_metrics.update({
        "maximum_complexity": 0,
        "security_findings": 0,
        "medium_security_findings": 0,
        "quality_findings": 0
    })

    result = RiskScorer().calculate_score(
        sample_metrics
    )

    assert result["risk_score"] == 0


def test_risk_score_upper_limit(sample_metrics):
    sample_metrics.update({
        "maximum_complexity": 100,
        "high_security_findings": 100,
        "quality_findings": 100
    })

    result = RiskScorer().calculate_score(
        sample_metrics
    )

    assert result["risk_score"] == 100


def test_high_security_review_flag(sample_metrics):
    sample_metrics["high_security_findings"] = 1

    result = RiskScorer().calculate_score(
        sample_metrics
    )

    assert result["requires_security_review"] is True


def test_no_high_security_review_flag(sample_metrics):
    result = RiskScorer().calculate_score(
        sample_metrics
    )

    assert result["requires_security_review"] is False


@pytest.mark.parametrize(
    "score,expected",
    [
        (0, "Low"),
        (24.99, "Low"),
        (25, "Medium"),
        (49.99, "Medium"),
        (50, "High"),
        (74.99, "High"),
        (75, "Critical"),
        (100, "Critical")
    ]
)
def test_risk_classification(score, expected):
    assert RiskClassifier().classify(score) == expected


@pytest.mark.parametrize("score", [-1, 101])
def test_invalid_risk_score(score):
    with pytest.raises(ValueError):
        RiskClassifier().classify(score)


def test_risk_explanation(sample_metrics):
    sample_metrics.update(
        RiskScorer().calculate_score(sample_metrics)
    )

    result = RiskExplainer().explain(sample_metrics)

    assert result["main_risk_factor"] == "Code complexity"
    assert result["recommendations"]
    assert result["risk_explanation"]


def test_complete_analysis_pipeline(sample_file):
    result = CodeAnalysisPipeline().run(
        sample_file.parent
    )

    assert result["files_collected"] == 1
    assert result["files_analyzed"] == 1
    assert result["failed_files"] == 0

    dataset = result["dataset"]

    assert len(dataset) == 1
    assert dataset.iloc[0]["risk_rank"] == 1


def test_empty_analysis_pipeline(tmp_path):
    result = CodeAnalysisPipeline().run(tmp_path)

    assert result["files_collected"] == 0
    assert result["dataset"].empty


def test_invalid_python_file(tmp_path):
    file = tmp_path / "invalid.py"
    file.write_text("def broken(")

    result = CodeAnalysisPipeline().run(tmp_path)

    assert result["files_analyzed"] == 0
    assert result["failed_files"] == 1
    assert len(result["errors"]) == 1


@pytest.mark.parametrize(
    "path,expected",
    [
        ("tests/test_basic.py", True),
        ("src/test_example.py", True),
        ("src/example_test.py", True),
        ("conftest.py", True),
        ("src/github_client.py", False),
        ("src/flask/sessions.py", False)
    ]
)
def test_file_type_detection(path, expected):
    assert is_test_file(path) == expected