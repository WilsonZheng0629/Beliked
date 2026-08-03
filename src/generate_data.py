from pathlib import Path

import numpy as np
import pandas as pd


RANDOM_SEED = 42
N_USERS = 20_000


def generate_experiment_data() -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED)

    user_ids = np.arange(1, N_USERS + 1)
    variants = rng.choice(["A", "B"], size=N_USERS, p=[0.5, 0.5])
    devices = rng.choice(["mobile", "desktop"], size=N_USERS, p=[0.65, 0.35])
    customer_types = rng.choice(
        ["new", "returning"], size=N_USERS, p=[0.6, 0.4]
    )

    base_conversion = np.where(devices == "mobile", 0.105, 0.135)
    base_conversion += np.where(customer_types == "returning", 0.035, 0)

    variant_effect = np.where(variants == "B", 0.009, 0)
    mobile_variant_effect = np.where(
        (variants == "B") & (devices == "mobile"), 0.006, 0
    )

    conversion_probability = (
        base_conversion + variant_effect + mobile_variant_effect
    )

    purchased = rng.binomial(1, conversion_probability)

    order_value = np.where(
        purchased == 1,
        rng.normal(
            loc=np.where(variants == "A", 82, 80),
            scale=22,
            size=N_USERS,
        ),
        0,
    )
    order_value = np.maximum(order_value, 0).round(2)

    checkout_error_probability = np.where(variants == "A", 0.030, 0.036)
    checkout_error = rng.binomial(1, checkout_error_probability)

    abandonment_probability = np.where(variants == "A", 0.280, 0.260)
    cart_abandoned = rng.binomial(1, abandonment_probability)

    refund_probability = np.where(
        purchased == 1,
        np.where(variants == "A", 0.045, 0.052),
        0,
    )
    refunded = rng.binomial(1, refund_probability)

    experiment_dates = pd.date_range(
        start="2026-06-01",
        end="2026-06-14",
        freq="D",
    )
    assigned_dates = rng.choice(experiment_dates, size=N_USERS)

    data = pd.DataFrame(
        {
            "user_id": user_ids,
            "variant": variants,
            "assigned_date": assigned_dates,
            "device_type": devices,
            "customer_type": customer_types,
            "purchased": purchased,
            "order_value": order_value,
            "checkout_error": checkout_error,
            "cart_abandoned": cart_abandoned,
            "refunded": refunded,
        }
    )

    # Add a small number of realistic data-quality issues.
    data.loc[rng.choice(data.index, 15, replace=False), "device_type"] = None

    duplicate_rows = data.sample(10, random_state=RANDOM_SEED)
    data = pd.concat([data, duplicate_rows], ignore_index=True)

    return data


def save_data(data: pd.DataFrame) -> None:
    output_path = Path("data/raw/checkout_experiment.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(output_path, index=False)

    print(f"Generated {len(data):,} rows")
    print(f"Saved data to {output_path}")


if __name__ == "__main__":
    experiment_data = generate_experiment_data()
    save_data(experiment_data)