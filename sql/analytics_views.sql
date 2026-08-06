DROP VIEW IF EXISTS variant_metrics;
DROP VIEW IF EXISTS daily_metrics;
DROP VIEW IF EXISTS segment_metrics;

CREATE VIEW variant_metrics AS
SELECT
    experiment_id,
    variant,
    COUNT(*) AS assigned_users,
    SUM(purchased) AS purchasers,
    ROUND(AVG(purchased), 4) AS conversion_rate,
    ROUND(SUM(order_value), 2) AS total_revenue,
    ROUND(AVG(order_value), 2) AS revenue_per_visitor,
    ROUND(
        AVG(
            CASE
                WHEN purchased = 1 THEN order_value
            END
        ),
        2
    ) AS average_order_value,
    ROUND(AVG(checkout_error), 4) AS checkout_error_rate,
    ROUND(AVG(cart_abandoned), 4) AS abandonment_rate,
    ROUND(AVG(refunded), 4) AS refund_rate
FROM experiment_events
GROUP BY experiment_id, variant;


CREATE VIEW daily_metrics AS
SELECT
    experiment_id,
    assigned_date,
    variant,
    COUNT(*) AS assigned_users,
    SUM(purchased) AS purchasers,
    ROUND(AVG(purchased), 4) AS conversion_rate,
    ROUND(SUM(order_value), 2) AS total_revenue,
    ROUND(AVG(order_value), 2) AS revenue_per_visitor,
    ROUND(AVG(checkout_error), 4) AS checkout_error_rate,
    ROUND(AVG(cart_abandoned), 4) AS abandonment_rate,
    ROUND(AVG(refunded), 4) AS refund_rate
FROM experiment_events
GROUP BY experiment_id, assigned_date, variant;


CREATE VIEW segment_metrics AS
SELECT
    experiment_id,
    variant,
    device_type,
    customer_type,
    COUNT(*) AS assigned_users,
    SUM(purchased) AS purchasers,
    ROUND(AVG(purchased), 4) AS conversion_rate,
    ROUND(SUM(order_value), 2) AS total_revenue,
    ROUND(AVG(order_value), 2) AS revenue_per_visitor,
    ROUND(
        AVG(
            CASE
                WHEN purchased = 1 THEN order_value
            END
        ),
        2
    ) AS average_order_value,
    ROUND(AVG(checkout_error), 4) AS checkout_error_rate,
    ROUND(AVG(cart_abandoned), 4) AS abandonment_rate,
    ROUND(AVG(refunded), 4) AS refund_rate
FROM experiment_events
GROUP BY
    experiment_id,
    variant,
    device_type,
    customer_type;