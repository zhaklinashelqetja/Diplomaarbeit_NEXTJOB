-- ============================================================
-- NextJob - Ziel 11: posts of a jobgeber (Jobgeber dashboard, "Beiträge")
-- Loaded by deploy/reset_db.sh after 09.
-- On the running server run it ONCE:
--   sudo mysql nextjob < database/10_posts.sql
--
--   posts  short public posts: title, caption, hashtags, optional photo
--
-- Rules:
--   * Jobs themselves stay in the problems table.
--   * Only verified jobgeber accounts write posts (checked in post_routes.py).
--   * Deleting the user deletes his posts (ON DELETE CASCADE); the API
--     removes the photo files from disk.
-- All DATETIMEs are UTC (db.py connects with time_zone '+00:00').
-- ============================================================
USE nextjob;

CREATE TABLE IF NOT EXISTS posts (
    post_id    INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT          NOT NULL,
    title      VARCHAR(100) NOT NULL,
    caption    VARCHAR(600) NULL,
    hashtags   VARCHAR(300) NULL,            -- "#bau #shkoder", space separated
    image_path VARCHAR(255) NULL,            -- /uploads/posts/<file>
    created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
                            ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_posts_user FOREIGN KEY (user_id)
        REFERENCES users (user_id) ON DELETE CASCADE,
    INDEX idx_posts_user (user_id, created_at)
);
