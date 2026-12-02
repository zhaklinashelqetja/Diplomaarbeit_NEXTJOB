-- ============================================================
-- NextJob - Ziel 24: plans, subscriptions, e-mail preferences
-- Loaded by deploy/reset_db.sh after 07.
-- On the running server run it ONCE:
--   sudo mysql nextjob < database/08_subscriptions.sql
--
--   plans               the offer: basic (free) and premium
--   user_subscriptions  who has / asked for which plan (history kept)
--   email_preferences   newsletter + which notification mails a user wants
--
-- Plan rules:
--   * Nobody needs a row to be "basic": no active premium = basic.
--   * Asking for premium creates a 'pending' subscription. It becomes
--     'active' only after payment (Paysera, with Ester) - until that
--     exists an admin activates it (PUT /api/admin/subscriptions/<id>/activate).
--   * Cancelling keeps premium until ends_at (already paid), then it
--     simply is no longer counted -> basic again.
-- All DATETIMEs are UTC (db.py connects with time_zone '+00:00').
-- ============================================================
USE nextjob;

-- ---------- plans ----------
CREATE TABLE plans (
    plan_id                  INT AUTO_INCREMENT PRIMARY KEY,
    code                     VARCHAR(30)  NOT NULL UNIQUE,   -- 'basic', 'premium'
    name                     VARCHAR(60)  NOT NULL,          -- English, like categories
    name_translations        JSON NULL,
    description              VARCHAR(255) NULL,
    description_translations JSON NULL,
    price_lek                INT NOT NULL DEFAULT 0,
    billing_period           ENUM('none','month','year') NOT NULL DEFAULT 'month',
    is_active                BOOLEAN NOT NULL DEFAULT TRUE,  -- FALSE = no longer offered
    sort_order               INT NOT NULL DEFAULT 0,
    CONSTRAINT chk_plans_price CHECK (price_lek >= 0)
);

-- Prices are placeholders: final price + payment flow with Ester.
INSERT INTO plans (code, name, name_translations, description,
                   description_translations, price_lek, billing_period, sort_order)
VALUES
('basic', 'Basic',
 JSON_OBJECT('de','Basic','sq','Bazë','en','Basic'),
 'Post problems, make offers and chat - free.',
 JSON_OBJECT('de','Aufträge erstellen, Angebote machen und chatten - kostenlos.',
             'sq','Posto kërkesa, bëj oferta dhe bisedo - falas.',
             'en','Post problems, make offers and chat - free.'),
 0, 'none', 1),
('premium', 'Premium',
 JSON_OBJECT('de','Premium','sq','Premium','en','Premium'),
 'Everything in Basic plus premium features.',
 JSON_OBJECT('de','Alles aus Basic plus Premium-Funktionen.',
             'sq','Gjithçka nga Bazë plus funksione Premium.',
             'en','Everything in Basic plus premium features.'),
 1000, 'month', 2);

-- ---------- user_subscriptions ----------
CREATE TABLE user_subscriptions (
    subscription_id   INT AUTO_INCREMENT PRIMARY KEY,
    user_id           INT NOT NULL,
    plan_id           INT NOT NULL,
    status            ENUM('pending','active','canceled','expired')
                      NOT NULL DEFAULT 'pending',
    started_at        DATETIME NULL,          -- when it became active
    ends_at           DATETIME NULL,          -- paid until (NULL = no end)
    canceled_at       DATETIME NULL,
    payment_reference VARCHAR(100) NULL,      -- Paysera order id (later, Ester)
    created_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                      ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_sub_user_status (user_id, status),
    CONSTRAINT fk_sub_user FOREIGN KEY (user_id)
        REFERENCES users (user_id) ON DELETE CASCADE,
    CONSTRAINT fk_sub_plan FOREIGN KEY (plan_id)
        REFERENCES plans (plan_id)
);

-- ---------- email_preferences ----------
-- One row per user, created automatically the first time it is needed
-- (backend/subscriptions.py get_email_preferences), so old users work too.
-- Transactional mails (verify email, reset password) are ALWAYS sent and
-- are not part of these settings.
CREATE TABLE email_preferences (
    user_id           INT PRIMARY KEY,
    newsletter        BOOLEAN NOT NULL DEFAULT FALSE,   -- opt-in, never default on
    notify_messages   BOOLEAN NOT NULL DEFAULT TRUE,    -- notification type 'message'
    notify_offers     BOOLEAN NOT NULL DEFAULT TRUE,    -- 'offer'
    notify_jobs       BOOLEAN NOT NULL DEFAULT TRUE,    -- 'job', 'job_match'
    notify_reviews    BOOLEAN NOT NULL DEFAULT TRUE,    -- 'review'
    notify_follows    BOOLEAN NOT NULL DEFAULT TRUE,    -- 'follow'
    -- random secret for the "unsubscribe" link in every mail (works
    -- without login). Stored readable on purpose: the mail sender has to
    -- put it into the link. It can only switch mails OFF, nothing else.
    unsubscribe_token CHAR(64) NOT NULL UNIQUE,
    newsletter_changed_at DATETIME NULL,                -- last opt-in / opt-out
    updated_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                      ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_email_pref_user FOREIGN KEY (user_id)
        REFERENCES users (user_id) ON DELETE CASCADE
);
