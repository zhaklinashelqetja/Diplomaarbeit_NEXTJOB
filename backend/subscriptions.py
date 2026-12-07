"""Ziel 24 - plans, subscriptions and e-mail preferences (shared helpers).

Used by routes/subscription_routes.py and by whoever sends mails:

    from subscriptions import can_email, unsubscribe_url
    if can_email(user_id, "message"):
        send_mail(to, subject, body + "\\n\\nAbmelden: " + unsubscribe_url(token))

Rules (see database/08_subscriptions.sql):
  * no active premium subscription -> the user is on "basic"
  * premium starts as 'pending' and becomes 'active' after payment
    (activate_subscription - called by an admin now, by the Paysera
    payment hook later)
  * cancelling keeps premium until ends_at
  * a 'pending' request that is canceled never counts (started_at NULL)
"""
import secrets

from flask import current_app

from db import execute, fetch_all, fetch_one

# notification type -> column in email_preferences
NOTIFY_COLUMNS = {
    "message":   "notify_messages",
    "offer":     "notify_offers",
    "job":       "notify_jobs",
    "job_match": "notify_jobs",
    "review":    "notify_reviews",
    "follow":    "notify_follows",
}
PREFERENCE_FIELDS = ("newsletter", *sorted(set(NOTIFY_COLUMNS.values())))

PLAN_COLUMNS = ("p.plan_id, p.code, p.name, p.name_translations, p.description, "
                "p.description_translations, p.price_lek, p.billing_period")


# ------------------------------------------------------------- plans

def _expire_old():
    """Premium whose paid time is over -> 'expired'. Cheap UPDATE on an
    index, run before every read so nobody needs a cron job."""
    execute("UPDATE user_subscriptions SET status='expired' "
            "WHERE status IN ('active','canceled') "
            "AND ends_at IS NOT NULL AND ends_at <= UTC_TIMESTAMP()")


def get_plan(code):
    return fetch_one(f"SELECT {PLAN_COLUMNS} FROM plans p "
                     f"WHERE p.code=%s AND p.is_active=TRUE", (code,))


def current_subscription(user_id):
    """The subscription that gives the user premium right now, or None.
    'canceled' still counts until ends_at (it was paid) - but only if it
    was ever activated: a request that was canceled while still 'pending'
    also ends up as 'canceled', with started_at NULL, and was never paid."""
    _expire_old()
    return fetch_one(
        "SELECT s.subscription_id, s.status, s.started_at, s.ends_at, "
        "       s.canceled_at, p.code AS plan_code "
        "FROM user_subscriptions s JOIN plans p ON p.plan_id = s.plan_id "
        "WHERE s.user_id=%s AND s.status IN ('active','canceled') "
        "AND s.started_at IS NOT NULL "
        "ORDER BY s.started_at DESC LIMIT 1", (user_id,))


def pending_subscription(user_id):
    return fetch_one(
        "SELECT s.subscription_id, s.status, s.created_at, p.code AS plan_code, "
        "       p.price_lek, p.billing_period "
        "FROM user_subscriptions s JOIN plans p ON p.plan_id = s.plan_id "
        "WHERE s.user_id=%s AND s.status='pending' "
        "ORDER BY s.subscription_id DESC LIMIT 1", (user_id,))


def current_plan_code(user_id):
    sub = current_subscription(user_id)
    return sub["plan_code"] if sub else "basic"


def is_premium(user_id):
    """Use this to lock premium features: if not is_premium(uid): 403"""
    return current_plan_code(user_id) == "premium"


def activate_subscription(subscription_id, payment_reference=None):
    """pending -> active for one billing period, starting now (UTC).
    Returns the number of rows changed (0 = not found / not pending)."""
    row = fetch_one(
        "SELECT s.subscription_id, p.billing_period "
        "FROM user_subscriptions s JOIN plans p ON p.plan_id = s.plan_id "
        "WHERE s.subscription_id=%s AND s.status='pending'", (subscription_id,))
    if row is None:
        return 0
    interval = {"month": "INTERVAL 1 MONTH", "year": "INTERVAL 1 YEAR"} \
        .get(row["billing_period"])
    ends = f"UTC_TIMESTAMP() + {interval}" if interval else "NULL"
    execute(f"UPDATE user_subscriptions SET status='active', "
            f"started_at=UTC_TIMESTAMP(), ends_at={ends}, "
            f"payment_reference=%s WHERE subscription_id=%s",
            (payment_reference, subscription_id))
    return 1


# ------------------------------------------------- e-mail preferences

def get_email_preferences(user_id):
    """Row for this user; created with the defaults on first use."""
    execute("INSERT IGNORE INTO email_preferences (user_id, unsubscribe_token) "
            "VALUES (%s,%s)", (user_id, secrets.token_hex(32)))
    row = fetch_one("SELECT * FROM email_preferences WHERE user_id=%s",
                    (user_id,))
    for f in PREFERENCE_FIELDS:
        row[f] = bool(row[f])
    return row


def can_email(user_id, kind):
    """kind = 'newsletter' or a notification type ('message', 'offer', ...).
    False for deactivated or unverified accounts. Unknown kinds (e.g.
    'system') are allowed - they are not switchable."""
    user = fetch_one("SELECT is_active, is_verified FROM users "
                     "WHERE user_id=%s", (user_id,))
    if not user or not user["is_active"] or not user["is_verified"]:
        return False
    prefs = get_email_preferences(user_id)
    column = "newsletter" if kind == "newsletter" else NOTIFY_COLUMNS.get(kind)
    return True if column is None else prefs[column]


def unsubscribe_url(token):
    """Link for the bottom of every mail. The frontend page reads ?token=
    and calls POST /api/email/unsubscribe (never unsubscribe on GET:
    mail scanners open links automatically)."""
    return f"{current_app.config['FRONTEND_URL']}/unsubscribe?token={token}"


def newsletter_recipients():
    """Everyone who opted in, with what a newsletter mail needs."""
    return fetch_all(
        "SELECT u.user_id, u.email, u.first_name, u.last_name, "
        "       e.unsubscribe_token "
        "FROM email_preferences e JOIN users u ON u.user_id = e.user_id "
        "WHERE e.newsletter = TRUE AND u.is_active = TRUE "
        "AND u.is_verified = TRUE ORDER BY u.user_id")
