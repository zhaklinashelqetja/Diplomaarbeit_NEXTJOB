-- ============================================================
-- NextJob - test data for follows, subscriptions, newsletter
-- Loaded by deploy/reset_db.sh after 53.
-- On the running server it is safe to run (also more than once):
--   sudo mysql nextjob < database/54_follow_subscription_data.sql
-- Rows that already exist are skipped, users that don't exist
-- are skipped, real user settings are never overwritten.
-- ============================================================
USE nextjob;

-- All dates in this file are UTC, like the API (db.py).
SET time_zone = '+00:00';

-- ---------- 1. follows: customers follow workers they rated 5 stars ----------
-- First 45 such pairs, followed 2 hours after the first 5-star review.
INSERT IGNORE INTO follows (follower_id, followed_id, created_at)
SELECT customer_id, worker_id, MIN(created_at) + INTERVAL 2 HOUR
FROM reviews
WHERE rating = 5
  AND is_flagged = FALSE
  AND customer_id <> worker_id
GROUP BY customer_id, worker_id
ORDER BY MIN(created_at)
LIMIT 45;

-- ---------- 2. follows: workers follow colleagues from the same trade ----------
INSERT IGNORE INTO follows (follower_id, followed_id, created_at)
SELECT p.follower_id, p.followed_id, UTC_TIMESTAMP() - INTERVAL p.days_ago DAY
FROM (
              SELECT  3 AS follower_id,  2 AS followed_id, 40 AS days_ago  -- plumbers
    UNION ALL SELECT  2,  4, 35
    UNION ALL SELECT  8,  7, 50                                            -- electricians
    UNION ALL SELECT 10,  8, 22
    UNION ALL SELECT  9, 13, 18                                            -- HVAC
    UNION ALL SELECT 13, 12, 12
    UNION ALL SELECT 16, 15, 30                                            -- painters
    UNION ALL SELECT 15, 17,  9
    UNION ALL SELECT 21, 20, 27                                            -- masons
    UNION ALL SELECT 20, 22, 14
    UNION ALL SELECT 27, 26, 33                                            -- cleaners
    UNION ALL SELECT 26, 28,  6
    UNION ALL SELECT 25, 24, 20                                            -- welders
    UNION ALL SELECT 23, 21,  4                                            -- tiler -> mason
) AS p
JOIN worker_profiles a ON a.user_id = p.follower_id   -- skip if not a worker
JOIN worker_profiles b ON b.user_id = p.followed_id;

-- ---------- 3. subscriptions: active, canceled and pending premium ----------
-- Dates are relative to "now", so active ones are valid after loading.
-- active   = paid, premium until ends_at (1 month after started_at)
-- canceled = still premium until ends_at, then 'expired' (subscriptions.py)
-- pending  = chose premium, not paid yet -> admin can test "activate"
INSERT INTO user_subscriptions
    (user_id, plan_id, status, started_at, ends_at, canceled_at,
     payment_reference, created_at, updated_at)
SELECT s.user_id,
       p.plan_id,
       s.status,
       UTC_TIMESTAMP() - INTERVAL s.started_days_ago DAY,
       UTC_TIMESTAMP() - INTERVAL s.started_days_ago DAY + INTERVAL 1 MONTH,
       UTC_TIMESTAMP() - INTERVAL s.canceled_days_ago DAY,
       s.payment_reference,
       UTC_TIMESTAMP() - INTERVAL s.created_days_ago DAY,
       UTC_TIMESTAMP()
FROM (
              SELECT  3 AS user_id, 'active' AS status, 21 AS started_days_ago,
                      NULL AS canceled_days_ago, 'SEED-TEST-0003' AS payment_reference,
                      21 AS created_days_ago
    UNION ALL SELECT  8, 'active',   14, NULL, 'SEED-TEST-0008', 15
    UNION ALL SELECT 13, 'active',    9, NULL, 'SEED-TEST-0013',  9
    UNION ALL SELECT 19, 'active',    5, NULL, 'SEED-TEST-0019',  6
    UNION ALL SELECT 25, 'active',    2, NULL, 'SEED-TEST-0025',  2
    UNION ALL SELECT 30, 'active',   17, NULL, 'SEED-TEST-0030', 18
    UNION ALL SELECT 16, 'canceled', 20,    4, 'SEED-TEST-0016', 20
    UNION ALL SELECT  7, 'pending',  NULL, NULL, NULL, 3
    UNION ALL SELECT 21, 'pending',  NULL, NULL, NULL, 1
    UNION ALL SELECT 55, 'pending',  NULL, NULL, NULL, 2
) AS s
JOIN users u ON u.user_id = s.user_id                -- skip unknown users
JOIN plans p ON p.code = 'premium'
WHERE NOT EXISTS (                                    -- skip users who already
    SELECT 1 FROM user_subscriptions x                -- have a subscription
    WHERE x.user_id = s.user_id
);

-- ---------- 4. newsletter: 10 users opted in ----------
-- INSERT IGNORE: a user who already has settings keeps them.
-- unsubscribe_token: 64 random hex characters, like secrets.token_hex(32).
INSERT IGNORE INTO email_preferences
    (user_id, newsletter, newsletter_changed_at, unsubscribe_token, updated_at)
SELECT u.user_id,
       TRUE,
       UTC_TIMESTAMP() - INTERVAL (u.user_id MOD 30) DAY,
       SHA2(CONCAT(UUID(), u.user_id), 256),
       UTC_TIMESTAMP()
FROM users u
WHERE u.user_id IN (2, 5, 9, 14, 18, 26, 41, 52, 57, 77)
  AND u.is_active = TRUE
  AND u.is_verified = TRUE;
