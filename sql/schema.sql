PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS experiment_events;
DROP TABLE IF EXISTS experiments;

CREATE TABLE experiments (
    experiment_id INTEGER PRIMARY KEY,
    experiment_name TEXT NOT NULL UNIQUE,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    control_variant TEXT NOT NULL,
    treatment_variant TEXT NOT NULL,
    primary_metric TEXT NOT NULL,
    status TEXT NOT NULL
        CHECK (
            status IN (
                'planned',
                'running',
                'completed',
                'investigating'
            )
        ),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE experiment_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    experiment_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    variant TEXT NOT NULL
        CHECK (variant IN ('A', 'B')),
    assigned_date TEXT NOT NULL,
    device_type TEXT NOT NULL
        CHECK (
            device_type IN (
                'mobile',
                'desktop',
                'unknown'
            )
        ),
    customer_type TEXT NOT NULL
        CHECK (
            customer_type IN (
                'new',
                'returning'
            )
        ),
    purchased INTEGER NOT NULL
        CHECK (purchased IN (0, 1)),
    order_value REAL NOT NULL
        CHECK (order_value >= 0),
    checkout_error INTEGER NOT NULL
        CHECK (checkout_error IN (0, 1)),
    cart_abandoned INTEGER NOT NULL
        CHECK (cart_abandoned IN (0, 1)),
    refunded INTEGER NOT NULL
        CHECK (refunded IN (0, 1)),
    FOREIGN KEY (experiment_id)
        REFERENCES experiments(experiment_id)
);

CREATE INDEX idx_events_experiment
ON experiment_events(experiment_id);

CREATE INDEX idx_events_variant
ON experiment_events(variant);

CREATE INDEX idx_events_user
ON experiment_events(user_id);

CREATE INDEX idx_events_date
ON experiment_events(assigned_date);

CREATE INDEX idx_events_segments
ON experiment_events(device_type, customer_type);