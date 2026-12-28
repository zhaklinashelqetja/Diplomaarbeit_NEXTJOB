-- NextJob - Ziel 24
-- Preferred language for automatic notification emails.

USE nextjob;

ALTER TABLE email_preferences
ADD COLUMN preferred_language
    ENUM('de', 'sq', 'en')
    NOT NULL DEFAULT 'de';
