-- SQLite funnel analysis
-- The events table is loaded by run_sql.py.
-- Each temporary table holds one step of the analysis.

-- 1. Find each user's first page view.
-- Rank page views by time. Event ID breaks ties for attribution.


CREATE TEMP TABLE ranked_views AS
SELECT
    user_id,
    traffic_source,
    event_time,
    ROW_NUMBER() OVER (
        PARTITION BY user_id
        ORDER BY event_time, event_id
    ) AS view_rank
FROM events
WHERE event_type = 'page_view';

-- 2. Keep one page view per user.
-- This also fixes the traffic source used throughout the funnel.
CREATE TEMP TABLE page_views AS
SELECT
    user_id,
    traffic_source,
    event_time
FROM ranked_views
WHERE view_rank = 1;

-- 3. Find the first cart event after the page view.
-- The join requires the same user and a strictly later timestamp.
-- MIN picks the earliest qualifying cart event.
CREATE TEMP TABLE carts AS
SELECT
    p.user_id,
    p.traffic_source,
    MIN(e.event_time) AS event_time
FROM page_views AS p
JOIN events AS e
    ON e.user_id = p.user_id
    AND e.event_type = 'add_to_cart'
    AND e.event_time > p.event_time
GROUP BY p.user_id, p.traffic_source;

-- 4. Find the first checkout after the cart.
-- Starting from carts excludes users who never reached the cart.
CREATE TEMP TABLE checkouts AS
SELECT
    c.user_id,
    c.traffic_source,
    MIN(e.event_time) AS event_time
FROM carts AS c
JOIN events AS e
    ON e.user_id = c.user_id
    AND e.event_type = 'checkout_start'
    AND e.event_time > c.event_time
GROUP BY c.user_id, c.traffic_source;

-- 5. Find the first payment information event after checkout.
CREATE TEMP TABLE payments AS
SELECT
    c.user_id,
    c.traffic_source,
    MIN(e.event_time) AS event_time
FROM checkouts AS c
JOIN events AS e
    ON e.user_id = c.user_id
    AND e.event_type = 'payment_info'
    AND e.event_time > c.event_time
GROUP BY c.user_id, c.traffic_source;

-- 6. Find the first purchase after payment information.
CREATE TEMP TABLE purchases AS
SELECT
    p.user_id,
    p.traffic_source,
    MIN(e.event_time) AS event_time
FROM payments AS p
JOIN events AS e
    ON e.user_id = p.user_id
    AND e.event_type = 'purchase'
    AND e.event_time > p.event_time
GROUP BY p.user_id, p.traffic_source;

-- 7. Put all reached stages into one table.
-- Each user appears once per reached stage. Stage numbers set the order.
CREATE TEMP TABLE reached AS
SELECT user_id, traffic_source, 0 AS stage FROM page_views
UNION ALL
SELECT user_id, traffic_source, 1 FROM carts
UNION ALL
SELECT user_id, traffic_source, 2 FROM checkouts
UNION ALL
SELECT user_id, traffic_source, 3 FROM payments
UNION ALL
SELECT user_id, traffic_source, 4 FROM purchases;

-- 8. Prepare overall and traffic-source rows.
-- NULL identifies the overall group.
CREATE TEMP TABLE scopes AS
SELECT NULL AS source, user_id, stage FROM reached
UNION ALL
SELECT traffic_source, user_id, stage FROM reached;

-- 9. List all stages and sources so zero-count stages remain visible.
CREATE TEMP TABLE stage_names (stage INTEGER, name TEXT);
INSERT INTO stage_names VALUES
    (0, 'page_view'),
    (1, 'add_to_cart'),
    (2, 'checkout_start'),
    (3, 'payment_info'),
    (4, 'purchase');

CREATE TEMP TABLE sources AS
SELECT NULL AS source
UNION
SELECT DISTINCT traffic_source FROM page_views;

-- 10. Count users for every source and stage.
-- CROSS JOIN creates every combination. LEFT JOIN keeps empty groups.
-- SQLite IS matches NULL to NULL for the overall group.
CREATE TEMP TABLE counts AS
SELECT
    s.source,
    n.stage,
    n.name,
    COUNT(r.user_id) AS users
FROM sources AS s
CROSS JOIN stage_names AS n
LEFT JOIN scopes AS r
    ON r.source IS s.source
    AND r.stage = n.stage
GROUP BY s.source, n.stage, n.name;

-- 11. Add the denominators within each source.
-- FIRST_VALUE gives the page-view count. LAG gives the previous count.
CREATE TEMP TABLE denominators AS
SELECT
    *,
    FIRST_VALUE(users) OVER (
        PARTITION BY source ORDER BY stage
    ) AS base,
    LAG(users) OVER (
        PARTITION BY source ORDER BY stage
    ) AS previous
FROM counts;

-- FINAL RESULT
-- Share of first uses page views. Progression uses the previous stage.
-- Multiplying by 1.0 gives decimal division. NULLIF handles zero counts.
-- Drop-off is the previous count minus the current count.
SELECT
    source,
    name AS stage,
    users,
    1.0 * users / NULLIF(base, 0) AS share_of_first,
    1.0 * users / NULLIF(previous, 0) AS progression,
    previous - users AS dropped_from_previous
FROM denominators
ORDER BY source, denominators.stage;
