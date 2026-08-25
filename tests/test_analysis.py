import pandas as pd

from src.statistical_analysis import calculate_conversion_results


def test_conversion_analysis_positive_lift():
    data = pd.DataFrame(
        {
            "variant": ["A", "B"],
            "users": [1000, 1000],
            "purchasers": [100, 130],
        }
    )

    results = calculate_conversion_results(data)

    assert results["control_conversion_rate"] == 0.10
    assert results["treatment_conversion_rate"] == 0.13
    assert results["absolute_lift"] > 0
    assert results["relative_lift"] > 0


def test_conversion_analysis_returns_p_value():
    data = pd.DataFrame(
        {
            "variant": ["A", "B"],
            "users": [1000, 1000],
            "purchasers": [100, 130],
        }
    )

    results = calculate_conversion_results(data)

    assert 0 <= results["p_value"] <= 1


def test_confidence_interval_is_valid():
    data = pd.DataFrame(
        {
            "variant": ["A", "B"],
            "users": [1000, 1000],
            "purchasers": [100, 130],
        }
    )

    results = calculate_conversion_results(data)

    assert (
        results["confidence_interval_low"]
        < results["confidence_interval_high"]
    )