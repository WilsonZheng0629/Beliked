from pathlib import Path
import sqlite3

import pandas as pd
from scipy.stats import chisquare


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "beliked.db"


def load_events() -> pd.DataFrame:
    with sqlite3.connect(DATABASE_PATH) as connection:
        return pd.read_sql_query(
            "SELECT * FROM experiment_events;",
            connection,
        )


def check_sample_ratio_mismatch(data: pd.DataFrame) -> dict:
    counts = data["variant"].value_counts().sort_index()

    observed = counts.values
    expected = [len(data) / 2, len(data) / 2]

    chi_square, p_value = chisquare(
        f_obs=observed,
        f_exp=expected,
    )

    return {
        "variant_a_users": int(counts.get("A", 0)),
        "variant_b_users": int(counts.get("B", 0)),
        "chi_square": round(float(chi_square), 4),
        "p_value": round(float(p_value), 4),
        "sample_ratio_mismatch": p_value < 0.05,
    }


def check_data_quality(data: pd.DataFrame) -> dict:
    return {
        "total_rows": len(data),
        "unique_users": data["user_id"].nunique(),
        "duplicate_users": int(data["user_id"].duplicated().sum()),
        "missing_device_values": int(
            (data["device_type"] == "unknown").sum()
        ),
        "missing_dates": int(data["assigned_date"].isna().sum()),
        "invalid_variants": int(
            (~data["variant"].isin(["A", "B"])).sum()
        ),
        "negative_order_values": int(
            (data["order_value"] < 0).sum()
        ),
    }


def check_daily_traffic(data: pd.DataFrame) -> pd.DataFrame:
    return (
        data.groupby(["assigned_date", "variant"])
        .size()
        .reset_index(name="assigned_users")
        .sort_values(["assigned_date", "variant"])
    )


def run_health_checks() -> None:
    data = load_events()

    quality_results = check_data_quality(data)
    ratio_results = check_sample_ratio_mismatch(data)
    daily_traffic = check_daily_traffic(data)

    print("DATA QUALITY")
    for key, value in quality_results.items():
        print(f"{key}: {value}")

    print("\nSAMPLE RATIO CHECK")
    for key, value in ratio_results.items():
        print(f"{key}: {value}")

    print("\nDAILY TRAFFIC")
    print(daily_traffic.head(10))


if __name__ == "__main__":
    run_health_checks()