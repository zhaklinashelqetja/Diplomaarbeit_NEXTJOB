-- ============================================================
-- NextJob - homepage CMS (admin page /admin/inhalte)
-- Loaded by deploy/reset_db.sh after 08.
-- On the running server run it ONCE:
--   sudo mysql nextjob < database/09_site_content.sql
--
--   site_content  texts / image URLs the admin changed on the homepage
--
-- Rules:
--   * Only the hero is editable (keys are checked in misc_routes.py).
--   * Text keys have the same names as in Paraglide (messages/*.json).
--     No row = the homepage shows the normal Paraglide text.
--   * lang is de / en / sq for texts, 'all' for images.
--   * The table may stay empty.
-- All DATETIMEs are UTC (db.py connects with time_zone '+00:00').
-- ============================================================
USE nextjob;

CREATE TABLE IF NOT EXISTS site_content (
    `key`      VARCHAR(64) NOT NULL,
    lang       VARCHAR(3)  NOT NULL,
    value      TEXT        NOT NULL,
    updated_at DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`key`, lang)
);
