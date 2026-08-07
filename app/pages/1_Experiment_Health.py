from pathlib import Path
import sqlite3
import sys

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "beliked.db"

sys.path.append(str(PROJECT_ROOT / "src"))

from experiment_health import (
    check_data_quality,
    check_daily_traffic,
    check_sample_ratio_mismatch,
)


st.set_page_config(
    page_title="Experiment Health | Beliked",
    page_icon="🧪",
    layout="wide",
)


@st.cache_data
def load_events() -> pd.DataFrame:
    with sqlite3.connect(DATABASE_PATH) as connection:
        return pd.read_sql_query(
            "SELECT * FROM experiment_events;",
            connection,
        )


data = load_events()

quality = check_data_quality(data)
ratio = check_sample_ratio_mismatch(data)
daily_traffic = check_daily_traffic(data)


st.title("Experiment Health")

st.write(
    """
    Validate experiment quality before interpreting results.
    """
)


col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Unique Users",
        f"{quality['unique_users']:,}",
    )

with col2:
    st.metric(
        "Duplicate Users",
        quality["duplicate_users"],
    )

with col3:
    st.metric(
        "Missing Devices",
        quality["missing_device_values"],
    )

with col4:
    st.metric(
        "SRM p-value",
        f"{ratio['p_value']:.4f}",
    )


st.divider()

st.subheader("Sample Ratio Check")

if ratio["sample_ratio_mismatch"]:
    st.error("Potential sample ratio mismatch detected.")
else:
    st.success("No sample ratio mismatch detected.")

st.write(
    f"""
    Variant A: **{ratio['variant_a_users']:,} users**

    Variant B: **{ratio['variant_b_users']:,} users**

    Chi-square statistic: **{ratio['chi_square']:.4f}**

    p-value: **{ratio['p_value']:.4f}**
    """
)


st.subheader("Daily Experiment Traffic")

fig = px.line(
    daily_traffic,
    x="assigned_date",
    y="assigned_users",
    color="variant",
    markers=True,
    labels={
        "assigned_date": "Date",
        "assigned_users": "Assigned Users",
        "variant": "Variant",
    },
)

st.plotly_chart(
    fig,
    use_container_width=True,
)


st.subheader("Data Quality Checks")

quality_table = pd.DataFrame(
    [
        ["Duplicate users", quality["duplicate_users"]],
        ["Missing device values", quality["missing_device_values"]],
        ["Missing dates", quality["missing_dates"]],
        ["Invalid variants", quality["invalid_variants"]],
        ["Negative order values", quality["negative_order_values"]],
    ],
    columns=["Check", "Count"],
)

st.dataframe(
    quality_table,
    use_container_width=True,
    hide_index=True,
)