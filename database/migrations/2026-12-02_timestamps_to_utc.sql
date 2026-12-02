-- ============================================================
-- NextJob - one-time migration: existing timestamps -> UTC
--
-- WHY: until now the API connection used the server's local time
-- (MySQL time_zone = SYSTEM = Europe/Vienna), so CURRENT_TIMESTAMP
-- saved 19:16 for a message sent at 19:16 CET. Flask then sent it as
-- "19:16 GMT" and the browser showed 20:16.
-- From now on db.py opens every connection with time_zone = '+00:00',
-- so new rows are UTC. This script moves the OLD rows to UTC too.
--
-- Europe/Vienna (not a fixed +01:00) so summer rows (+02:00) and
-- winter rows (+01:00) are both converted correctly.
--
-- NOT converted:
--   auth_tokens.*                  already UTC (UTC_TIMESTAMP / Python UTC)
--   review_analysis.analyzed_at    TIMESTAMP type, MySQL converts it itself
--   problems.preferred_date        DATE chosen by the user, no time
--
-- HOW TO RUN (once, on the Schulserver):
--   sudo systemctl stop nextjob-api
--   sudo mysqldump --routines --triggers nextjob > ~/nextjob_before_utc.sql
--   sudo mysql nextjob < database/migrations/2026-12-02_timestamps_to_utc.sql
--   (deploy the new db.py)  then  sudo systemctl start nextjob-api
--
-- Safety:
--   * runs in ONE transaction: if anything fails, nothing is changed
--   * a second run stops at the INSERT into schema_migrations
--     (duplicate key), so rows can never be shifted twice
--   * if MySQL's time zone tables are missing, CONVERT_TZ returns NULL
--     and the first UPDATE fails (NOT NULL) -> nothing is changed.
--     Load them with:
--       mysql_tzinfo_to_sql /usr/share/zoneinfo | sudo mysql mysql
-- ============================================================

CREATE TABLE IF NOT EXISTS schema_migrations (
    name       VARCHAR(100) PRIMARY KEY,
    applied_at DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP())
);

SET @from_tz = 'Europe/Vienna';
SET @to_tz   = '+00:00';

START TRANSACTION;

-- fails on the second run -> the client stops, nothing below runs
INSERT INTO schema_migrations (name) VALUES ('2026-12-02_timestamps_to_utc');

-- tables with "ON UPDATE CURRENT_TIMESTAMP": updated_at must be set in
-- the SAME statement, otherwise MySQL would stamp every row with "now"
UPDATE users
   SET created_at = CONVERT_TZ(created_at, @from_tz, @to_tz),
       updated_at = CONVERT_TZ(updated_at, @from_tz, @to_tz);

UPDATE problems
   SET created_at = CONVERT_TZ(created_at, @from_tz, @to_tz),
       updated_at = CONVERT_TZ(updated_at, @from_tz, @to_tz);

UPDATE offers
   SET created_at = CONVERT_TZ(created_at, @from_tz, @to_tz),
       updated_at = CONVERT_TZ(updated_at, @from_tz, @to_tz);

-- tables with one timestamp
UPDATE worker_profiles  SET created_at   = CONVERT_TZ(created_at,   @from_tz, @to_tz);
UPDATE problem_photos   SET uploaded_at  = CONVERT_TZ(uploaded_at,  @from_tz, @to_tz);
UPDATE reviews          SET created_at   = CONVERT_TZ(created_at,   @from_tz, @to_tz);
UPDATE messages         SET sent_at      = CONVERT_TZ(sent_at,      @from_tz, @to_tz);
UPDATE notifications    SET created_at   = CONVERT_TZ(created_at,   @from_tz, @to_tz);
UPDATE saved_workers    SET saved_at     = CONVERT_TZ(saved_at,     @from_tz, @to_tz);
UPDATE saved_problems   SET saved_at     = CONVERT_TZ(saved_at,     @from_tz, @to_tz);
UPDATE problem_views    SET viewed_at    = CONVERT_TZ(viewed_at,    @from_tz, @to_tz);
UPDATE search_logs      SET searched_at  = CONVERT_TZ(searched_at,  @from_tz, @to_tz);
UPDATE ai_conversations SET started_at   = CONVERT_TZ(started_at,   @from_tz, @to_tz);
UPDATE ai_messages      SET sent_at      = CONVERT_TZ(sent_at,      @from_tz, @to_tz);
UPDATE recommendations  SET generated_at = CONVERT_TZ(generated_at, @from_tz, @to_tz);

COMMIT;

SELECT 'timestamps converted to UTC' AS result;
