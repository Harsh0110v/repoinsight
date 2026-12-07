import pandas as pd
import pytest

from src.duplicate_pipeline import DuplicatePipeline


def create_dataset():
    return pd.DataFrame({
        "repository_owner": ["test", "test", "test"],
        "repository": ["app", "app", "app"],
        "issue_id": [1, 2, 3],
        "issue_number": [101, 102, 103],
        "title": [
            "Application crashes during login",
            "Application crashes during login",
            "Update installation documentation"
        ],
        "combined_text": [
            "Application crashes during login",
            "Application crashes during login",
            "Update installation documentation"
        ],
        "state": ["open", "closed", "open"],
        "url": [
            f"https://github.com/test/app/issues/{i}"
            for i in range(101, 104)
        ]
    })


def test_pipeline_duplicate_detection():
    result = DuplicatePipeline().run(
        create_dataset()
    )

    assert len(result) == 1


def test_pipeline_output_shape():
    result = DuplicatePipeline().run(
        create_dataset()
    )

    assert result.shape == (1, 15)


def test_pipeline_similarity():
    result = DuplicatePipeline().run(
        create_dataset()
    )

    assert result.iloc[0]["similarity_score"] == (
        pytest.approx(1)
    )


def test_pipeline_classification():
    result = DuplicatePipeline().run(
        create_dataset()
    )

    assert result.iloc[0]["duplicate_level"] == (
        "Very Strong Match"
    )


def test_pipeline_explanation():
    result = DuplicatePipeline().run(
        create_dataset()
    )

    assert "100.00%" in (
        result.iloc[0]["duplicate_explanation"]
    )


def test_pipeline_recommendation():
    result = DuplicatePipeline().run(
        create_dataset()
    )

    assert "Review the closed issue" in (
        result.iloc[0]["duplicate_recommendation"]
    )


def test_pipeline_no_duplicates():
    dataframe = create_dataset()

    dataframe["combined_text"] = [
        "Application crashes",
        "Database timeout",
        "Update documentation"
    ]

    result = DuplicatePipeline().run(dataframe)

    assert result.empty
    assert result.shape[1] == 15


def test_pipeline_empty_dataset():
    result = DuplicatePipeline().run(
        create_dataset().head(0)
    )

    assert result.empty
    assert result.shape[1] == 15


def test_pipeline_custom_threshold():
    result = DuplicatePipeline().run(
        create_dataset(),
        threshold=0.95
    )

    assert len(result) == 1


def test_pipeline_invalid_threshold():
    with pytest.raises(ValueError):
        DuplicatePipeline().run(
            create_dataset(),
            threshold=2
        )


def test_pipeline_reproducibility():
    dataframe = create_dataset()

    first = DuplicatePipeline().run(dataframe)
    second = DuplicatePipeline().run(dataframe)

    pd.testing.assert_frame_equal(first, second)


def test_original_dataset_unchanged():
    dataframe = create_dataset()
    original = dataframe.copy(deep=True)

    DuplicatePipeline().run(dataframe)

    pd.testing.assert_frame_equal(dataframe, original)