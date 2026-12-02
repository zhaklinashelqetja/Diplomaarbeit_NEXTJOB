-- ============================================================
-- NextJob - follow / unfollow
-- Loaded by deploy/reset_db.sh after 06.
-- On the running server run it ONCE:
--   sudo mysql nextjob < database/07_follows.sql
--
-- Any active user can follow any other active user
-- (jobgeber <-> jobnehmer, both directions).
-- follower_id follows followed_id.
-- ============================================================
USE nextjob;

CREATE TABLE follows (
    follower_id INT      NOT NULL,
    followed_id INT      NOT NULL,
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,   -- UTC (db.py)
    PRIMARY KEY (follower_id, followed_id),          -- follow once only
    INDEX idx_follows_followed (followed_id),        -- "who follows me"
    CONSTRAINT fk_follows_follower FOREIGN KEY (follower_id)
        REFERENCES users (user_id) ON DELETE CASCADE,
    CONSTRAINT fk_follows_followed FOREIGN KEY (followed_id)
        REFERENCES users (user_id) ON DELETE CASCADE,
    CONSTRAINT chk_follows_not_self CHECK (follower_id <> followed_id)
);
