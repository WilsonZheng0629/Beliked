from pathlib import Path
import sqlite3

import pandas as pd


RAW_DATA_PATH = Path("data/raw/checkout_experiment.csv")
DATABASE_PATH = Path("data/processed/beliked.db")
SCHEMA_PATH = Path("sql/schema.sql")


def load_raw_data() -> pd.DataFrame:
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Raw data file not found: {RAW_DATA_PATH}"
        )

    return pd.read_csv(RAW_DATA_PATH)


def validate_data(data: pd.DataFrame) -> None:
    required_columns = {
        "user_id",
        "variant",
        "assigned_date",
        "device_type",
        "customer_type",
        "purchased",
        "order_value",
        "checkout_error",
        "cart_abandoned",
        "refunded",
    }

    missing_columns = required_columns - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )


def create_database(connection: sqlite3.Connection) -> None:
    schema = SCHEMA_PATH.read_text()
    connection.executescript(schema)


def insert_experiment(connection: sqlite3.Connection) -> int:
    cursor = connection.execute(
        """
        INSERT INTO experiments (
            experiment_name,
            start_date,
            end_date,
            control_variant,
            treatment_variant,
            primary_metric,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "Simplified Checkout Flow",
            "2026-06-01",
            "2026-06-14",
            "A",
            "B",
            "purchase_conversion_rate",
            "completed",
        ),
    )

    return cursor.lastrowid


def insert_events(
    connection: sqlite3.Connection,
    data: pd.DataFrame,
    experiment_id: int,
) -> None:
    events = data.copy()
    events.insert(0, "experiment_id", experiment_id)

    events.to_sql(
        "experiment_events",
        connection,
        if_exists="append",
        index=False,
    )


def run_pipeline() -> None:
    data = load_raw_data()
    validate_data(data)

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DATABASE_PATH) as connection:
        create_database(connection)
        experiment_id = insert_experiment(connection)
        insert_events(connection, data, experiment_id)
        connection.commit()

    print(f"Loaded {len(data):,} rows")
    print(f"Created database at {DATABASE_PATH}")


if __name__ == "__main__":
    run_pipeline()