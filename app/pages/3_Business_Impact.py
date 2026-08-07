from pathlib import Path
import sys

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT / "src"))

from business_impact import (
    calculate_business_impact,
    load_metrics,
)


st.set_page_config(
    page_title="Business Impact | Beliked",
    page_icon="💰",
    layout="wide",
)


data = load_metrics()
results = calculate_business_impact(data)


st.title("Business Impact")

st.write(
    """
    Translate experiment performance into estimated financial value.
    """
)


col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Annual Visitors",
        f"{results['annual_visitors']:,}",
    )

with col2:
    st.metric(
        "Incremental Conversions",
        f"{results['incremental_conversions']:,.0f}",
    )

with col3:
    st.metric(
        "Net Annual Value",
        f"${results['net_annual_value']:,.0f}",
    )

with col4:
    st.metric(
        "Break-even",
        f"{results['break_even_months']:.2f} months",
    )


st.divider()

st.subheader("Financial Estimates")

st.write(
    f"""
    **Conversion lift:** {results['conversion_lift']:.2%}

    **Incremental revenue:** ${results['incremental_revenue']:,.2f}

    **Incremental contribution margin:** ${results['incremental_margin']:,.2f}

    **Implementation cost:** ${results['implementation_cost']:,.2f}

    **Net annual value:** ${results['net_annual_value']:,.2f}
    """
)


st.subheader("Business Interpretation")

if results["net_annual_value"] > 0:
    st.success(
        "The experiment is projected to create positive annual value."
    )
else:
    st.error(
        "The experiment is not projected to create positive annual value."
    )

st.write(
    f"""
    At an assumed annual traffic level of
    **{results['annual_visitors']:,} visitors**, the observed conversion
    improvement would generate approximately
    **{results['incremental_conversions']:,.0f} additional conversions**
    per year.

    After applying the assumed contribution margin and implementation
    cost, the estimated net annual value is
    **${results['net_annual_value']:,.0f}**.
    """
)