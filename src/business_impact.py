from pathlib import Path
import sqlite3

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "beliked.db"

ANNUAL_VISITORS = 1_000_000
CONTRIBUTION_MARGIN_RATE = 0.35
IMPLEMENTATION_COST = 40_000


def load_metrics() -> pd.DataFrame:
    with sqlite3.connect(DATABASE_PATH) as connection:
        return pd.read_sql_query(
            """
            SELECT
                variant,
                assigned_users,
                conversion_rate,
                revenue_per_visitor,
                average_order_value
            FROM variant_metrics
            ORDER BY variant;
            """,
            connection,
        )


def calculate_business_impact(data: pd.DataFrame) -> dict:
    control = data.loc[data["variant"] == "A"].iloc[0]
    treatment = data.loc[data["variant"] == "B"].iloc[0]

    conversion_lift = (
        treatment["conversion_rate"]
        - control["conversion_rate"]
    )

    incremental_conversions = (
        ANNUAL_VISITORS * conversion_lift
    )

    incremental_revenue = (
        incremental_conversions
        * treatment["average_order_value"]
    )

    incremental_margin = (
        incremental_revenue
        * CONTRIBUTION_MARGIN_RATE
    )

    net_annual_value = (
        incremental_margin
        - IMPLEMENTATION_COST
    )

    monthly_margin = incremental_margin / 12

    if monthly_margin > 0:
        break_even_months = (
            IMPLEMENTATION_COST / monthly_margin
        )
    else:
        break_even_months = None

    return {
        "annual_visitors": ANNUAL_VISITORS,
        "conversion_lift": float(conversion_lift),
        "incremental_conversions": float(
            incremental_conversions
        ),
        "incremental_revenue": float(
            incremental_revenue
        ),
        "incremental_margin": float(
            incremental_margin
        ),
        "implementation_cost": IMPLEMENTATION_COST,
        "net_annual_value": float(net_annual_value),
        "break_even_months": (
            float(break_even_months)
            if break_even_months is not None
            else None
        ),
    }


def run_business_impact() -> None:
    data = load_metrics()
    results = calculate_business_impact(data)

    print("BUSINESS IMPACT")

    for key, value in results.items():
        if key == "annual_visitors":
            print(f"{key}: {value:,}")
        elif key == "conversion_lift":
            print(f"{key}: {value:.2%}")
        elif key == "incremental_conversions":
            print(f"{key}: {value:,.0f}")
        elif key == "implementation_cost":
            print(f"{key}: ${value:,.2f}")
        elif key == "break_even_months":
            print(f"{key}: {value:.2f}")
        else:
            print(f"{key}: ${value:,.2f}")


if __name__ == "__main__":
    run_business_impact()