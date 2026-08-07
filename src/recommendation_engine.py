from pathlib import Path
import sqlite3

import pandas as pd

from business_impact import calculate_business_impact
from experiment_health import (
    check_data_quality,
    check_sample_ratio_mismatch,
)
from statistical_analysis import calculate_conversion_results


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "beliked.db"


def load_event_data() -> pd.DataFrame:
    with sqlite3.connect(DATABASE_PATH) as connection:
        return pd.read_sql_query(
            "SELECT * FROM experiment_events;",
            connection,
        )


def load_variant_metrics() -> pd.DataFrame:
    with sqlite3.connect(DATABASE_PATH) as connection:
        return pd.read_sql_query(
            "SELECT * FROM variant_metrics ORDER BY variant;",
            connection,
        )


def build_recommendation() -> dict:
    events = load_event_data()
    metrics = load_variant_metrics()

    quality = check_data_quality(events)
    ratio = check_sample_ratio_mismatch(events)

    statistical_data = metrics[
        ["variant", "assigned_users", "purchasers"]
    ].rename(
        columns={
            "assigned_users": "users",
        }
    )

    statistics = calculate_conversion_results(
        statistical_data
    )

    impact = calculate_business_impact(metrics)

    control = metrics.loc[
        metrics["variant"] == "A"
    ].iloc[0]

    treatment = metrics.loc[
        metrics["variant"] == "B"
    ].iloc[0]

    checkout_error_increase = (
        treatment["checkout_error_rate"]
        - control["checkout_error_rate"]
    )

    refund_rate_increase = (
        treatment["refund_rate"]
        - control["refund_rate"]
    )

    rules = {
        "data_quality_passed": (
            quality["duplicate_users"] == 0
            and quality["missing_dates"] == 0
            and quality["invalid_variants"] == 0
            and quality["negative_order_values"] == 0
        ),
        "sample_ratio_passed": (
            not ratio["sample_ratio_mismatch"]
        ),
        "statistical_significance_passed": (
            statistics["statistically_significant"]
        ),
        "positive_conversion_lift": (
            statistics["absolute_lift"] > 0
        ),
        "positive_net_value": (
            impact["net_annual_value"] > 0
        ),
        "checkout_error_guardrail_passed": (
            checkout_error_increase <= 0.005
        ),
        "refund_guardrail_passed": (
            refund_rate_increase <= 0.002
        ),
    }

    if not rules["data_quality_passed"]:
        recommendation = "Investigate experiment quality"
    elif not rules["sample_ratio_passed"]:
        recommendation = "Investigate experiment quality"
    elif not rules["positive_conversion_lift"]:
        recommendation = "Do not launch"
    elif not rules["positive_net_value"]:
        recommendation = "Do not launch"
    elif not rules["statistical_significance_passed"]:
        recommendation = "Hold and collect more data"
    elif (
        not rules["checkout_error_guardrail_passed"]
        or not rules["refund_guardrail_passed"]
    ):
        recommendation = "Launch with monitoring"
    else:
        recommendation = "Launch"

    return {
        "recommendation": recommendation,
        "rules": rules,
        "statistics": statistics,
        "business_impact": impact,
        "checkout_error_increase": float(
            checkout_error_increase
        ),
        "refund_rate_increase": float(
            refund_rate_increase
        ),
    }


def run_recommendation_engine() -> None:
    results = build_recommendation()

    print("FINAL RECOMMENDATION")
    print(results["recommendation"])

    print("\nDECISION RULES")
    for rule, passed in results["rules"].items():
        print(f"{rule}: {passed}")

    print("\nKEY EVIDENCE")
    print(
        "relative_conversion_lift: "
        f"{results['statistics']['relative_lift']:.2%}"
    )
    print(
        "p_value: "
        f"{results['statistics']['p_value']:.4f}"
    )
    print(
        "net_annual_value: "
        f"${results['business_impact']['net_annual_value']:,.2f}"
    )
    print(
        "checkout_error_increase: "
        f"{results['checkout_error_increase']:.2%}"
    )
    print(
        "refund_rate_increase: "
        f"{results['refund_rate_increase']:.2%}"
    )


if __name__ == "__main__":
    run_recommendation_engine()