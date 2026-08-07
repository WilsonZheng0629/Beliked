from pathlib import Path
import sqlite3
import sys

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "beliked.db"

sys.path.append(str(PROJECT_ROOT / "src"))

from recommendation_engine import build_recommendation


st.set_page_config(
    page_title="Beliked",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def load_variant_metrics() -> pd.DataFrame:
    with sqlite3.connect(DATABASE_PATH) as connection:
        return pd.read_sql_query(
            "SELECT * FROM variant_metrics ORDER BY variant;",
            connection,
        )


metrics = load_variant_metrics()
recommendation = build_recommendation()

control = metrics.loc[metrics["variant"] == "A"].iloc[0]
treatment = metrics.loc[metrics["variant"] == "B"].iloc[0]


st.title("Beliked")
st.caption("Experiment Decision Intelligence Platform")

st.subheader("Checkout Experiment")

st.write(
    """
    An online retailer is testing whether a simplified checkout
    experience should replace the existing checkout flow.
    """
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Variant A Conversion",
        f"{control['conversion_rate']:.2%}",
    )

with col2:
    st.metric(
        "Variant B Conversion",
        f"{treatment['conversion_rate']:.2%}",
    )

with col3:
    st.metric(
        "Relative Lift",
        f"{recommendation['statistics']['relative_lift']:.2%}",
    )

with col4:
    st.metric(
        "Net Annual Value",
        f"${recommendation['business_impact']['net_annual_value']:,.0f}",
    )


st.divider()

st.subheader("Decision")

st.success(
    f"Recommendation: {recommendation['recommendation']}"
)

st.write(
    f"""
    Variant B increased conversion by
    **{recommendation['statistics']['relative_lift']:.2%}**
    relative to Variant A.

    The result is statistically significant
    (**p = {recommendation['statistics']['p_value']:.4f}**)
    and is estimated to generate approximately
    **${recommendation['business_impact']['net_annual_value']:,.0f}**
    in net annual value.
    """
)


st.subheader("Decision Rules")

rules_df = pd.DataFrame(
    {
        "Rule": recommendation["rules"].keys(),
        "Passed": recommendation["rules"].values(),
    }
)

st.dataframe(
    rules_df,
    use_container_width=True,
    hide_index=True,
)