# Beliked

Beliked is an experiment decision intelligence platform that helps businesses decide whether a product experiment should be launched, monitored, extended, rejected, or investigated. The project goes beyond basic A/B testing by combining statistical evidence, experiment health, business impact, guardrail metrics, and segment performance into one final recommendation.

## Business Problem

An online retailer is testing a simplified checkout flow.

* Variant A: Existing checkout flow
* Variant B: Simplified checkout flow
* Primary metric: Purchase conversion rate
* Secondary metrics: Revenue per visitor and average order value
* Guardrails: Checkout error rate, refund rate, and cart abandonment
* Segments: Device type and customer type

The main question is:

> Based on the data, should Variant B be launched?

## Key Results

* Variant A conversion rate: 13.16%
* Variant B conversion rate: 14.31%
* Relative conversion lift: 8.74%
* p-value: 0.0182
* Estimated net annual value: $279,545
* Final recommendation: Launch

## Features

* Synthetic experiment data generation
* ETL and data validation
* SQLite database
* SQL analytical views
* Experiment health checks
* Sample ratio mismatch testing
* Conversion hypothesis testing
* Confidence intervals
* Absolute and relative lift
* Business impact modeling
* Guardrail analysis
* Segment analysis
* Explainable recommendation engine
* Interactive Streamlit dashboard
* Automated tests

## Technology Stack

* Python
* SQL
* SQLite
* Pandas
* SciPy
* Statsmodels
* Plotly
* Streamlit
* Pytest
* Git / GitHub

## Analytics Pipeline

Raw Experiment Data
↓
Data Validation and Cleaning
↓
SQLite Database
↓
SQL Analytical Views
↓
Statistical Analysis
↓
Business Impact Analysis
↓
Recommendation Engine
↓
Streamlit Dashboard

## Project Structure

```text
Beliked/
├── app/
│   ├── app.py
│   └── pages/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── sql/
│   ├── schema.sql
│   └── analytics_views.sql
├── src/
│   ├── generate_data.py
│   ├── etl_pipeline.py
│   ├── create_views.py
│   ├── experiment_health.py
│   ├── statistical_analysis.py
│   ├── business_impact.py
│   └── recommendation_engine.py
├── tests/
├── requirements.txt
└── README.md
```

## Run the Project

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Generate the dataset:

```bash
python3 src/generate_data.py
```

Build the database:

```bash
python3 src/etl_pipeline.py
```

Create the analytical views:

```bash
python3 src/create_views.py
```

Run the dashboard:

```bash
streamlit run app/app.py
```

Run tests:

```bash
python3 -m pytest -v
```

## Analytical Decision Framework

Beliked does not treat statistical significance as enough evidence to launch an experiment.

The final recommendation also considers:

* Data quality
* Sample ratio mismatch
* Conversion lift
* Statistical significance
* Financial impact
* Checkout error rate
* Refund rate

Possible outcomes include:

* Launch
* Launch with monitoring
* Hold and collect more data
* Do not launch
* Investigate experiment quality

## Current Recommendation

Variant B increased conversion while maintaining acceptable guardrail performance and producing positive projected financial value.

**Recommendation: Launch**
