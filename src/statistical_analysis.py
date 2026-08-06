from pathlib import Path
import sqlite3

import pandas as pd
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "beliked.db"


def load_variant_data() -> pd.DataFrame:
    with sqlite3.connect(DATABASE_PATH) as connection:
        return pd.read_sql_query(
            """
            SELECT
                variant,
                COUNT(*) AS users,
                SUM(purchased) AS purchasers
            FROM experiment_events
            GROUP BY variant
            ORDER BY variant;
            """,
            connection,
        )


def calculate_conversion_results(data: pd.DataFrame) -> dict:
    control = data.loc[data["variant"] == "A"].iloc[0]
    treatment = data.loc[data["variant"] == "B"].iloc[0]

    control_rate = control["purchasers"] / control["users"]
    treatment_rate = treatment["purchasers"] / treatment["users"]

    absolute_lift = treatment_rate - control_rate
    relative_lift = absolute_lift / control_rate

    counts = [
        treatment["purchasers"],
        control["purchasers"],
    ]

    observations = [
        treatment["users"],
        control["users"],
    ]

    z_statistic, p_value = proportions_ztest(
        count=counts,
        nobs=observations,
        alternative="two-sided",
    )

    confidence_low, confidence_high = confint_proportions_2indep(
        count1=treatment["purchasers"],
        nobs1=treatment["users"],
        count2=control["purchasers"],
        nobs2=control["users"],
        method="wald",
        compare="diff",
        alpha=0.05,
    )

    return {
        "control_conversion_rate": float(control_rate),
        "treatment_conversion_rate": float(treatment_rate),
        "absolute_lift": float(absolute_lift),
        "relative_lift": float(relative_lift),
        "z_statistic": float(z_statistic),
        "p_value": float(p_value),
        "confidence_interval_low": float(confidence_low),
        "confidence_interval_high": float(confidence_high),
        "statistically_significant": bool(p_value < 0.05),
    }


def run_analysis() -> None:
    data = load_variant_data()
    results = calculate_conversion_results(data)

    print("CONVERSION ANALYSIS")

    for key, value in results.items():
        if isinstance(value, float):
            print(f"{key}: {value:.4f}")
        else:
            print(f"{key}: {value}")


if __name__ == "__main__":
    run_analysis()