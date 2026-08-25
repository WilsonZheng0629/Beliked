import pandas as pd

from src.etl_pipeline import clean_data, validate_data


def test_clean_data_removes_duplicate_users():
    data = pd.DataFrame(
        {
            "user_id": [1, 1, 2],
            "variant": ["A", "A", "B"],
            "assigned_date": ["2026-06-01"] * 3,
            "device_type": ["mobile", "mobile", "desktop"],
            "customer_type": ["new", "new", "returning"],
            "purchased": [0, 0, 1],
            "order_value": [0, 0, 50],
            "checkout_error": [0, 0, 0],
            "cart_abandoned": [1, 1, 0],
            "refunded": [0, 0, 0],
        }
    )

    cleaned = clean_data(data)

    assert len(cleaned) == 2
    assert cleaned["user_id"].nunique() == 2


def test_clean_data_fills_missing_device():
    data = pd.DataFrame(
        {
            "user_id": [1],
            "variant": ["A"],
            "assigned_date": ["2026-06-01"],
            "device_type": [None],
            "customer_type": ["new"],
            "purchased": [0],
            "order_value": [0],
            "checkout_error": [0],
            "cart_abandoned": [1],
            "refunded": [0],
        }
    )

    cleaned = clean_data(data)

    assert cleaned.iloc[0]["device_type"] == "unknown"


def test_validate_data_accepts_valid_dataset():
    data = pd.DataFrame(
        {
            "user_id": [1],
            "variant": ["A"],
            "assigned_date": ["2026-06-01"],
            "device_type": ["mobile"],
            "customer_type": ["new"],
            "purchased": [1],
            "order_value": [75],
            "checkout_error": [0],
            "cart_abandoned": [0],
            "refunded": [0],
        }
    )

    validate_data(data)