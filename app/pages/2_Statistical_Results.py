from pathlib import Path
import sys

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT / "src"))

from statistical_analysis import (
    calculate_conversion_results,
    load_variant_data,
)


st.set_page_config(
    page_title="Statistical Results | Beliked",
    page_icon="📈",
    layout="wide",
)


data = load_variant_data()
results = calculate_conversion_results(data)


st.title("Statistical Results")

st.write(
    """
    Evaluate whether Variant B's conversion improvement is
    statistically meaningful.
    """
)


col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Variant A Conversion",
        f"{results['control_conversion_rate']:.2%}",
    )

with col2:
    st.metric(
        "Variant B Conversion",
        f"{results['treatment_conversion_rate']:.2%}",
    )

with col3:
    st.metric(
        "Relative Lift",
        f"{results['relative_lift']:.2%}",
    )

with col4:
    st.metric(
        "p-value",
        f"{results['p_value']:.4f}",
    )


st.divider()

st.subheader("95% Confidence Interval")

low = results["confidence_interval_low"]
high = results["confidence_interval_high"]

st.write(
    f"""
    Estimated absolute conversion lift:

    **{results['absolute_lift']:.2%}**

    95% confidence interval:

    **{low:.2%} to {high:.2%}**
    """
)


if results["statistically_significant"]:
    st.success(
        "The conversion difference is statistically significant "
        "at the 5% level."
    )
else:
    st.warning(
        "The result is not statistically significant at the 5% level."
    )


st.subheader("Business Interpretation")

st.write(
    f"""
    Variant B increased conversion by
    **{results['relative_lift']:.2%} relative to Variant A**.

    Because the p-value is **{results['p_value']:.4f}**, the observed
    difference would be unlikely under a no-difference assumption.

    Statistical significance alone does not determine whether the
    experiment should launch. Business impact and guardrail metrics
    must also be considered.
    """
)
