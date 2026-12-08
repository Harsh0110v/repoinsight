import numpy as np
import pandas as pd
import pytest

from src.score_normalizer import ScoreNormalizer


def test_range_normalization():
    values = pd.Series([1, 2, 3, 4])

    result = ScoreNormalizer().normalize_range(
        values, 1, 4
    )

    assert result.tolist() == pytest.approx(
        [0, 1 / 3, 2 / 3, 1]
    )


def test_range_clipping():
    values = pd.Series([-5, 1, 4, 10])

    result = ScoreNormalizer().normalize_range(
        values, 1, 4
    )

    assert result.tolist() == [0, 0, 1, 1]


def test_capped_normalization():
    values = pd.Series([0, 50, 100, 150])

    result = ScoreNormalizer().normalize_capped(
        values, 100
    )

    assert result.tolist() == [0, 0.5, 1, 1]


def test_logarithmic_normalization():
    values = pd.Series([0, 10, 50, 100])

    result = ScoreNormalizer().normalize_logarithmic(
        values, 50
    )

    assert result.iloc[0] == 0

    assert result.iloc[1] == pytest.approx(
        np.log1p(10) / np.log1p(50)
    )

    assert result.iloc[2] == 1
    assert result.iloc[3] == 1


def test_ratio_normalization():
    values = pd.Series([-1, 0, 0.5, 1, 2])

    result = ScoreNormalizer().normalize_ratio(
        values
    )

    assert result.tolist() == [0, 0, 0.5, 1, 1]


def test_missing_values():
    values = pd.Series([None, np.nan, np.inf])

    result = ScoreNormalizer().normalize_capped(
        values, 100
    )

    assert result.isna().all()


def test_invalid_range():
    with pytest.raises(ValueError):
        ScoreNormalizer().normalize_range(
            pd.Series([1]), 5, 5
        )


def test_invalid_cap():
    with pytest.raises(ValueError):
        ScoreNormalizer().normalize_capped(
            pd.Series([1]), 0
        )


def test_invalid_logarithmic_cap():
    with pytest.raises(ValueError):
        ScoreNormalizer().normalize_logarithmic(
            pd.Series([1]), -1
        )