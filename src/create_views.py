from pathlib import Path
import sqlite3

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "beliked.db"
VIEWS_PATH = PROJECT_ROOT / "sql" / "analytics_views.sql"


def create_views() -> None:
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.executescript(VIEWS_PATH.read_text())
        connection.commit()

        print("VARIANT METRICS")
        print(
            pd.read_sql_query(
                "SELECT * FROM variant_metrics;",
                connection,
            )
        )

        print("\nDAILY METRICS")
        print(
            pd.read_sql_query(
                "SELECT * FROM daily_metrics LIMIT 5;",
                connection,
            )
        )

        print("\nSEGMENT METRICS")
        print(
            pd.read_sql_query(
                "SELECT * FROM segment_metrics LIMIT 8;",
                connection,
            )
        )


if __name__ == "__main__":
    create_views()