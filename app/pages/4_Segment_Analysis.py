from pathlib import Path
import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "beliked.db"


st.set_page_config(
    page_title="Segment Analysis | Beliked",
    page_icon="👥",
    layout="wide",
)


@st.cache_data
def load_segment_metrics() -> pd.DataFrame:
    with sqlite3.connect(DATABASE_PATH) as connection:
        return pd.read_sql_query(
            """
            SELECT *
            FROM segment_metrics
            ORDER BY device_type, customer_type, variant;
            """,
            connection,
        )


data = load_segment_metrics()


st.title("Segment Analysis")

st.write(
    """
    Evaluate whether the experiment performs consistently across
    important customer groups.
    """
)


st.subheader("Conversion Rate by Device")

device_data = (
    data.groupby(["device_type", "variant"])
    .agg(
        assigned_users=("assigned_users", "sum"),
        purchasers=("purchasers", "sum"),
    )
    .reset_index()
)

device_data["conversion_rate"] = (
    device_data["purchasers"]
    / device_data["assigned_users"]
)

fig_device = px.bar(
    device_data,
    x="device_type",
    y="conversion_rate",
    color="variant",
    barmode="group",
    labels={
        "device_type": "Device",
        "conversion_rate": "Conversion Rate",
        "variant": "Variant",
    },
)

fig_device.update_yaxes(tickformat=".1%")

st.plotly_chart(
    fig_device,
    use_container_width=True,
)


st.subheader("Conversion Rate by Customer Type")

customer_data = (
    data.groupby(["customer_type", "variant"])
    .agg(
        assigned_users=("assigned_users", "sum"),
        purchasers=("purchasers", "sum"),
    )
    .reset_index()
)

customer_data["conversion_rate"] = (
    customer_data["purchasers"]
    / customer_data["assigned_users"]
)

fig_customer = px.bar(
    customer_data,
    x="customer_type",
    y="conversion_rate",
    color="variant",
    barmode="group",
    labels={
        "customer_type": "Customer Type",
        "conversion_rate": "Conversion Rate",
        "variant": "Variant",
    },
)

fig_customer.update_yaxes(tickformat=".1%")

st.plotly_chart(
    fig_customer,
    use_container_width=True,
)


st.subheader("Detailed Segment Metrics")

display_data = data[
    [
        "variant",
        "device_type",
        "customer_type",
        "assigned_users",
        "conversion_rate",
        "average_order_value",
        "checkout_error_rate",
        "abandonment_rate",
        "refund_rate",
    ]
].copy()

st.dataframe(
    display_data,
    use_container_width=True,
    hide_index=True,
)