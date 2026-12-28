"""Ziel 24 - plans, subscriptions, e-mail preferences, newsletter.

Public:   GET  /api/plans
          POST /api/email/unsubscribe          (token from the mail link)
User:     GET/POST/DELETE /api/users/me/subscription
          GET/PUT         /api/users/me/email-preferences
Admin:    GET  /api/admin/subscriptions?status=pending
          PUT  /api/admin/subscriptions/<id>/activate
          GET  /api/admin/newsletter/subscribers
The rules live in subscriptions.py.
"""
from flask import Blueprint, g, jsonify, request

from auth import admin_required, login_required, verified_required
from db import execute, fetch_all, fetch_one
from subscriptions import (NOTIFY_COLUMNS, PLAN_COLUMNS, PREFERENCE_FIELDS,
                           activate_subscription, current_plan_code,
                           current_subscription, get_email_preferences,
                           get_plan, newsletter_recipients,
                           pending_subscription)
from translations import localize_row, localize_rows

bp = Blueprint("subscriptions", __name__, url_prefix="/api")


def _plan_out(plan):
    return localize_row(plan, ("name", "description"))


# ---------- plans ----------

@bp.get("/plans")
def list_plans():
    return jsonify(localize_rows(fetch_all(
        f"SELECT {PLAN_COLUMNS} FROM plans p WHERE p.is_active=TRUE "
        f"ORDER BY p.sort_order"), ("name", "description")))


# ---------- my subscription ----------

def _my_subscription_state(uid):
    return {
        "plan": _plan_out(get_plan(current_plan_code(uid))),
        "subscription": current_subscription(uid),   # null on basic
        "pending": pending_subscription(uid),         # waiting for payment
    }


@bp.get("/users/me/subscription")
@login_required
def my_subscription():
    return jsonify(_my_subscription_state(g.user["user_id"]))


@bp.post("/users/me/subscription")
@login_required
@verified_required
def request_plan():
    """{"plan": "premium"} -> a 'pending' subscription that payment
    (or an admin) activates. {"plan": "basic"} = cancel premium."""
    uid = g.user["user_id"]
    code = (request.get_json(silent=True) or {}).get("plan")
    plan = get_plan(code) if code else None
    if plan is None:
        return jsonify({"error": "Unknown plan"}), 400
    if code == "basic":
        return cancel_subscription()
    if current_plan_code(uid) == code:
        return jsonify({"error": "You already have this plan"}), 409
    pending = pending_subscription(uid)
    if pending:                                   # don't create duplicates
        return jsonify(_my_subscription_state(uid))
    execute("INSERT INTO user_subscriptions (user_id, plan_id) VALUES (%s,%s)",
            (uid, plan["plan_id"]))
    return jsonify(_my_subscription_state(uid)), 201


@bp.delete("/users/me/subscription")
@login_required
def cancel_subscription():
    """Cancel: open requests are dropped; an active premium stays usable
    until ends_at (it was paid) and then turns into basic by itself."""
    uid = g.user["user_id"]
    execute("UPDATE user_subscriptions SET status='canceled', "
            "canceled_at=UTC_TIMESTAMP() "
            "WHERE user_id=%s AND status IN ('pending','active')", (uid,))
    return jsonify(_my_subscription_state(uid))


# ---------- e-mail preferences ----------

def _prefs_out(prefs):
    return {
        **{k: prefs[k] for k in (*PREFERENCE_FIELDS,
                                "newsletter_changed_at", "updated_at")},
        "preferred_language": prefs.get("preferred_language", "de"),
    }


@bp.get("/users/me/email-preferences")
@login_required
def my_email_preferences():
    return jsonify(_prefs_out(get_email_preferences(g.user["user_id"])))


@bp.put("/users/me/email-preferences")
@login_required
def update_email_preferences():
    """Send only what changes, e.g. {"newsletter": true, "notify_offers": false}"""
    uid = g.user["user_id"]
    d = request.get_json(silent=True) or {}
    updates = {k: d[k] for k in PREFERENCE_FIELDS if k in d}
    if not updates and "preferred_language" not in d:
        return jsonify({"error": "Nothing to update",
                        "fields": list(PREFERENCE_FIELDS)}), 400
    if any(not isinstance(v, bool) for v in updates.values()):
        return jsonify({"error": "Values must be true or false"}), 400
    if "preferred_language" in d:
        if d["preferred_language"] not in ("de", "sq", "en"):
            return jsonify({"error": "Unsupported language"}), 400
        updates["preferred_language"] = d["preferred_language"]

    old = get_email_preferences(uid)
    sets = ", ".join(f"{k}=%s" for k in updates)
    if "newsletter" in updates and updates["newsletter"] != old["newsletter"]:
        sets += ", newsletter_changed_at=UTC_TIMESTAMP()"
    execute(f"UPDATE email_preferences SET {sets} WHERE user_id=%s",
            (*updates.values(), uid))
    return jsonify(_prefs_out(get_email_preferences(uid)))


@bp.post("/email/unsubscribe")
def unsubscribe():
    """From the link in a mail, no login: {"token": "...", "all": false}
    all=false -> only the newsletter; all=true -> every optional mail."""
    d = request.get_json(silent=True) or {}
    token = d.get("token") or ""
    row = fetch_one("SELECT user_id FROM email_preferences "
                    "WHERE unsubscribe_token=%s", (token,)) \
        if len(token) == 64 else None
    if row is None:
        return jsonify({"error": "Invalid link"}), 404
    sets = ("newsletter=FALSE, newsletter_changed_at="
            "IF(newsletter, UTC_TIMESTAMP(), newsletter_changed_at)")
    if d.get("all") is True:
        sets += "".join(f", {c}=FALSE" for c in sorted(set(NOTIFY_COLUMNS.values())))
    execute(f"UPDATE email_preferences SET {sets} WHERE user_id=%s",
            (row["user_id"],))
    return jsonify({"unsubscribed": "all" if d.get("all") is True
                    else "newsletter"})


# ---------- admin ----------

@bp.get("/admin/subscriptions")
@admin_required
def admin_subscriptions():
    status = request.args.get("status")
    sql = ("SELECT s.subscription_id, s.user_id, u.first_name, u.last_name, "
           "       u.email, p.code AS plan_code, s.status, s.created_at, "
           "       s.started_at, s.ends_at, s.canceled_at, s.payment_reference "
           "FROM user_subscriptions s "
           "JOIN users u ON u.user_id = s.user_id "
           "JOIN plans p ON p.plan_id = s.plan_id")
    params = ()
    if status in ("pending", "active", "canceled", "expired"):
        sql += " WHERE s.status=%s"
        params = (status,)
    return jsonify(fetch_all(sql + " ORDER BY s.subscription_id DESC LIMIT 200",
                             params))


@bp.put("/admin/subscriptions/<int:subscription_id>/activate")
@admin_required
def admin_activate(subscription_id):
    """Until Paysera is connected: admin confirms the payment by hand.
    Body (optional): {"payment_reference": "cash 02.12."}"""
    ref = (request.get_json(silent=True) or {}).get("payment_reference")
    if not activate_subscription(subscription_id, ref):
        return jsonify({"error": "No pending subscription with this id"}), 404
    return jsonify({"activated": subscription_id})


@bp.get("/admin/newsletter/subscribers")
@admin_required
def admin_newsletter_subscribers():
    return jsonify(newsletter_recipients())
