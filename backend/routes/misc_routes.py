from flask import Blueprint, g, jsonify, request

from auth import admin_required, login_required, verified_required, worker_required
from db import call_proc, execute, fetch_all, fetch_one
from routes.user_routes import save_image
from translations import localize_rows
from email_notifications import notify_safely

bp = Blueprint("misc", __name__, url_prefix="/api")


# ---------- fixed lists (dropdowns) ----------

@bp.get("/categories")
def categories():
    rows = fetch_all(
        "SELECT category_id, name, name_translations "
        "FROM categories ORDER BY name"
    )
    return jsonify(localize_rows(rows, ("name",)))


@bp.get("/neighborhoods")
def neighborhoods():
    """City quarters first, then the villages/units around the city."""
    return jsonify(fetch_all(
        "SELECT n.neighborhood_id, n.name, n.is_city_quarter, c.name AS city "
        "FROM neighborhoods n JOIN cities c ON c.city_id = n.city_id "
        "ORDER BY c.name, n.is_city_quarter DESC, n.name"))


# ---------- offers (accept / withdraw) ----------

@bp.put("/offers/<int:offer_id>/accept")
@login_required
def accept_offer(offer_id):
    row = fetch_one(
        "SELECT p.customer_id, o.worker_id, o.problem_id FROM offers o "
        "JOIN problems p ON p.problem_id = o.problem_id "
        "WHERE o.offer_id=%s", (offer_id,))
    if row is None:
        return jsonify({"error": "Offer not found"}), 404
    if row["customer_id"] != g.user["user_id"]:
        return jsonify({"error": "Only the problem owner can accept"}), 403
    # sp_accept_offer assigns the worker + rejects all other offers
    pending_offers = fetch_all(
        "SELECT offer_id, worker_id FROM offers "
        "WHERE problem_id=%s AND offer_id<>%s AND status='pending'",
        (row["problem_id"], offer_id),
    )

    call_proc("sp_accept_offer", (offer_id,))

    notify_safely(row["worker_id"], "offer_accepted")

    for offer in pending_offers:
        updated = fetch_one(
            "SELECT status FROM offers WHERE offer_id=%s",
            (offer["offer_id"],),
        )
        if updated and updated["status"] == "rejected":
            notify_safely(offer["worker_id"], "offer_rejected")

    return jsonify({"accepted": offer_id})


@bp.put("/offers/<int:offer_id>/withdraw")
@worker_required
def withdraw_offer(offer_id):
    offer = fetch_one("SELECT worker_id, status FROM offers WHERE offer_id=%s",
                      (offer_id,))
    if offer is None:
        return jsonify({"error": "Offer not found"}), 404
    if offer["worker_id"] != g.user["user_id"]:
        return jsonify({"error": "Not your offer"}), 403
    if offer["status"] != "pending":
        return jsonify({"error": "Only pending offers can be withdrawn"}), 400
    execute("UPDATE offers SET status='withdrawn' WHERE offer_id=%s",
            (offer_id,))
    return jsonify({"withdrawn": offer_id})


# ---------- messages ----------

@bp.get("/messages/conversations")
@login_required
def conversations():
    """One row per chat partner with the newest message."""
    uid = g.user["user_id"]
    return jsonify(localize_rows(fetch_all(
        "SELECT partner_id, CONCAT(u.first_name,' ',u.last_name) AS partner, "
        "       m.content AS last_message, m.content_translations AS last_message_translations, m.sent_at, "
        "       (SELECT COUNT(*) FROM messages "
        "        WHERE sender_id = partner_id AND receiver_id = %s "
        "        AND is_read = FALSE) AS unread "
        "FROM ( "
        "  SELECT IF(sender_id=%s, receiver_id, sender_id) AS partner_id, "
        "         MAX(message_id) AS last_id "
        "  FROM messages WHERE sender_id=%s OR receiver_id=%s "
        "  GROUP BY partner_id "
        ") t "
        "JOIN messages m ON m.message_id = t.last_id "
        "JOIN users u ON u.user_id = t.partner_id "
        "ORDER BY m.sent_at DESC", (uid, uid, uid, uid)), ('last_message',)))


@bp.get("/messages/<int:partner_id>")
@login_required
def thread(partner_id):
    uid = g.user["user_id"]
    execute("UPDATE messages SET is_read=TRUE "
            "WHERE sender_id=%s AND receiver_id=%s", (partner_id, uid))
    # Opening the chat = the messages are read, so the 'message'
    # notifications from THIS partner are read too. Other notifications
    # (offers, reviews, other chats) stay as they are; nothing is deleted.
    execute("UPDATE notifications SET is_read=TRUE "
            "WHERE user_id=%s AND type='message' AND sender_id=%s "
            "AND is_read=FALSE", (uid, partner_id))
    return jsonify(localize_rows(fetch_all(
        "SELECT message_id, sender_id, content, content_translations, problem_id, sent_at "
        "FROM messages WHERE (sender_id=%s AND receiver_id=%s) "
        "   OR (sender_id=%s AND receiver_id=%s) "
        "ORDER BY sent_at", (uid, partner_id, partner_id, uid)), ('content',)))


@bp.post("/messages/<int:partner_id>")
@verified_required
def send_message(partner_id):
    d = request.get_json(silent=True) or {}
    content = (d.get("content") or "").strip()
    if not content:
        return jsonify({"error": "content required"}), 400
    if partner_id == g.user["user_id"]:
        return jsonify({"error": "Cannot message yourself"}), 400
    if not fetch_one("SELECT user_id FROM users WHERE user_id=%s "
                     "AND is_active=TRUE", (partner_id,)):
        return jsonify({"error": "User not found"}), 404
    msg_id = execute(
        "INSERT INTO messages (sender_id, receiver_id, content, problem_id) "
        "VALUES (%s,%s,%s,%s)",
        (g.user["user_id"], partner_id, content, d.get("problem_id")))
    sender_name = g.user["first_name"]
    execute(
        "INSERT INTO notifications "
        "(user_id, type, message_id, sender_id, message, message_translations) "
        "VALUES (%s,'message',%s,%s,%s,JSON_OBJECT('de',%s,'sq',%s,'en',%s))",
        (
            partner_id,
            msg_id,
            g.user["user_id"],
            f"New message from {sender_name}",
            f"Neue Nachricht von {sender_name}",
            f"Mesazh i ri nga {sender_name}",
            f"New message from {sender_name}"
        )
    )
    return jsonify({"message_id": msg_id}), 201


# ---------- notifications ----------

@bp.get("/notifications")
@login_required
def notifications():
    """Newest 50 notifications. For chat messages and new followers they
    also say WHO caused them (sender_*), and chat_url says where the
    frontend should go on click (/chat/<sender_id> = the chat page)."""
    unread_only = request.args.get("unread") == "1"
    sql = ("SELECT n.notification_id, n.type, n.message, n.message_translations, "
           "       n.is_read, n.created_at, n.message_id, n.sender_id, "
           "       s.first_name AS sender_first_name, "
           "       s.last_name  AS sender_last_name, "
           "       s.avatar_path AS sender_avatar_path "
           "FROM notifications n "
           "LEFT JOIN users s ON s.user_id = n.sender_id "
           "WHERE n.user_id=%s")
    if unread_only:
        sql += " AND n.is_read=FALSE"
    sql += " ORDER BY n.created_at DESC, n.notification_id DESC LIMIT 50"
    rows = localize_rows(fetch_all(sql, (g.user["user_id"],)), ("message",))
    for r in rows:
        r["chat_url"] = (f"/chat/{r['sender_id']}"
                         if r["type"] == "message" and r["sender_id"] else None)
    return jsonify(rows)


@bp.put("/notifications/read")
@login_required
def mark_read():
    ids = (request.get_json(silent=True) or {}).get("ids")
    if ids:
        placeholders = ",".join(["%s"] * len(ids))
        execute(f"UPDATE notifications SET is_read=TRUE WHERE user_id=%s "
                f"AND notification_id IN ({placeholders})",
                (g.user["user_id"], *ids))
    else:   # no ids -> mark everything read
        execute("UPDATE notifications SET is_read=TRUE WHERE user_id=%s",
                (g.user["user_id"],))
    return jsonify({"read": ids or "all"})


# ---------- admin ----------

@bp.get("/admin/stats")
@admin_required
def admin_stats():
    totals = fetch_one(
        "SELECT (SELECT COUNT(*) FROM users) AS total_users, "
        "       (SELECT COUNT(*) FROM problems "
        "        WHERE status IN ('open','assigned','in_progress')) AS active_jobs, "
        "       (SELECT COUNT(*) FROM offers) AS total_offers, "
        "       (SELECT COUNT(*) FROM reviews WHERE is_flagged) AS reported_content")
    return jsonify({
        **totals,
        "jobs_per_month":      fetch_all("SELECT * FROM v_jobs_per_month"),
        "neighborhood_demand": fetch_all("SELECT * FROM v_neighborhood_demand"),
        "category_demand": localize_rows(fetch_all(
            "SELECT v.*, c.name_translations "
            "FROM v_category_demand v "
            "JOIN categories c ON c.category_id = v.category_id "
            "ORDER BY v.open_problems DESC"
        ), ("name",)),
        "top_searches":        fetch_all("SELECT * FROM v_top_searches LIMIT 20"),
        # review analysis (ml/), reviews flagged as fake left out
        "review_sentiment": fetch_one(
            "SELECT COUNT(*) AS analyzed_reviews, "
            "       COUNT(CASE WHEN ra.sentiment = 'positive' THEN 1 END) AS positive, "
            "       COUNT(CASE WHEN ra.sentiment = 'negative' THEN 1 END) AS negative, "
            "       COUNT(CASE WHEN ra.sentiment = 'mixed'    THEN 1 END) AS mixed, "
            "       COUNT(CASE WHEN ra.sentiment = 'neutral'  THEN 1 END) AS neutral "
            "FROM review_analysis ra "
            "JOIN reviews r ON r.review_id = ra.review_id "
            "WHERE r.is_flagged = FALSE"),
        "review_categories":   fetch_all("SELECT * FROM v_platform_category_stats"),
        "registration_growth": fetch_all("SELECT * FROM v_registration_growth"),
        "top_problems": localize_rows(fetch_all(
            "SELECT v.*, p.title_translations, "
            "c.name_translations AS category_translations "
            "FROM v_problem_statistics v "
            "JOIN problems p ON p.problem_id = v.problem_id "
            "JOIN categories c ON c.category_id = p.category_id "
            "ORDER BY v.total_offers DESC LIMIT 20"
        ), ("title", "category")),

        "top_workers": localize_rows(fetch_all(
            "SELECT v.*, wp.headline_translations "
            "FROM v_worker_search v "
            "JOIN worker_profiles wp ON wp.user_id = v.worker_id "
            "ORDER BY v.avg_rating DESC LIMIT 20"
        ), ("headline",)),
    })


@bp.get("/admin/stats/jobs-per-month")
@admin_required
def jobs_per_month():
    """Posted / completed / cancelled problems per month (dashboard chart)."""
    return jsonify(fetch_all("SELECT * FROM v_jobs_per_month"))


@bp.post("/admin/reviews/detect-fakes")
@admin_required
def detect_fakes():
    call_proc("sp_detect_fake_reviews", ())
    rows = fetch_all(
        "SELECT review_id, worker_id, customer_id, flag_reason, flag_reason_translations, created_at "
        "FROM reviews WHERE is_flagged=TRUE")
    return jsonify(localize_rows(rows, ("flag_reason",)))


@bp.put("/admin/users/<int:user_id>/deactivate")
@admin_required
def deactivate_user(user_id):
    execute("UPDATE users SET is_active=FALSE WHERE user_id=%s", (user_id,))
    return jsonify({"deactivated": user_id})


@bp.put("/admin/users/<int:user_id>/activate")
@admin_required
def activate_user(user_id):
    execute("UPDATE users SET is_active=TRUE WHERE user_id=%s", (user_id,))
    return jsonify({"activated": user_id})

# ---------- homepage content (CMS, admin page /admin/inhalte) ----------
# Only the hero is editable. Text keys have the same names as in Paraglide
# (messages/*.json), so a missing row = the homepage shows the normal text.

TEXT_KEYS = {"home_hero_title1", "home_hero_title2",
             "home_hero_description1", "home_hero_description2"}
IMAGE_KEYS = {"hero_image"}                 # one photo for all languages
CONTENT_LANGS = {"de", "en", "sq"}
DEFAULT_HERO_IMAGE = "/images/creative-work.jpg"


def _content_key_error(key, lang):
    """None if key + lang fit together, otherwise the error text."""
    if key in TEXT_KEYS:
        return None if lang in CONTENT_LANGS else "lang must be de, en or sq"
    if key in IMAGE_KEYS:
        return None if lang == "all" else "lang must be 'all' for images"
    return "Unknown key"


@bp.get("/content")
def get_content():
    """Public. {key: value} for one language plus the images (lang='all').
    Empty table -> {} with 200."""
    lang = request.args.get("lang")
    if lang not in CONTENT_LANGS:
        return jsonify({"error": "Unknown lang"}), 400
    rows = fetch_all("SELECT `key`, value FROM site_content "
                     "WHERE lang IN (%s, 'all')", (lang,))
    return jsonify({r["key"]: r["value"] for r in rows})


@bp.put("/content/<key>")
@admin_required
def put_content(key):
    d = request.get_json(silent=True) or {}
    lang = d.get("lang")
    err = _content_key_error(key, lang)
    if err:
        return jsonify({"error": err}), 400
    value = d.get("value")
    value = value.strip() if isinstance(value, str) else ""
    if not value:
        return jsonify({"error": "value required"}), 400
    if len(value) > 1000:
        return jsonify({"error": "value too long (max 1000)"}), 400
    if key in IMAGE_KEYS and not (value.startswith("https://")
                                  or value == DEFAULT_HERO_IMAGE):
        return jsonify({"error": "Image must be an https:// URL "
                                 f"or {DEFAULT_HERO_IMAGE}"}), 400
    # insert or replace (PK = key + lang)
    execute("INSERT INTO site_content (`key`, lang, value) VALUES (%s,%s,%s) "
            "ON DUPLICATE KEY UPDATE value = VALUES(value)", (key, lang, value))
    return jsonify({"key": key, "lang": lang, "value": value})


@bp.delete("/content/<key>")
@admin_required
def delete_content(key):
    """Removes the row -> the homepage shows the normal text again."""
    lang = request.args.get("lang")
    err = _content_key_error(key, lang)
    if err:
        return jsonify({"error": err}), 400
    execute("DELETE FROM site_content WHERE `key`=%s AND lang=%s", (key, lang))
    return jsonify({"deleted": key, "lang": lang})


@bp.post("/content/upload")
@admin_required
def upload_content_image():
    """Only stores the photo. The frontend then saves the URL with
    PUT /content/hero_image (lang='all'). 8 MB limit = MAX_CONTENT_LENGTH."""
    file = request.files.get("photo")
    if not file:
        return jsonify({"error": "No file in field 'photo'"}), 400
    path = save_image(file, "content")
    if path is None:
        return jsonify({"error": "Only png/jpg/jpeg/webp allowed"}), 400
    return jsonify({"url": path}), 201
