import os
import uuid

import mysql.connector
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename

from auth import clear_auth_cookie, login_required, optional_auth
from db import execute, fetch_all, fetch_one, get_db

bp = Blueprint("users", __name__, url_prefix="/api/users")

# Only these columns ever leave the API in search / follower lists:
# no email, no phone, no password data.
PUBLIC_USER_COLUMNS = (
    "u.user_id, u.user_id AS id, u.first_name, u.last_name, "
    "u.account_type, u.avatar_path, n.name AS neighborhood")


def escape_like(text):
    """'ana_b%' -> 'ana\\_b\\%': the user's text is searched literally,
    % and _ typed by the user are not SQL wildcards."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def follow_counts(user_id):
    return fetch_one(
        "SELECT (SELECT COUNT(*) FROM follows f JOIN users u "
        "        ON u.user_id = f.follower_id AND u.is_active "
        "        WHERE f.followed_id = %s) AS followers_count, "
        "       (SELECT COUNT(*) FROM follows f JOIN users u "
        "        ON u.user_id = f.followed_id AND u.is_active "
        "        WHERE f.follower_id = %s) AS following_count",
        (user_id, user_id))


def follow_list(user_id, direction, limit=50, offset=0):
    """direction='followers': who follows user_id
       direction='following': whom user_id follows
    Deactivated accounts are hidden."""
    me_col, other_col = (("followed_id", "follower_id")
                         if direction == "followers"
                         else ("follower_id", "followed_id"))
    return fetch_all(
        f"SELECT {PUBLIC_USER_COLUMNS}, f.created_at AS followed_at "
        f"FROM follows f "
        f"JOIN users u ON u.user_id = f.{other_col} AND u.is_active = TRUE "
        f"LEFT JOIN neighborhoods n ON n.neighborhood_id = u.neighborhood_id "
        f"WHERE f.{me_col} = %s "
        f"ORDER BY f.created_at DESC LIMIT %s OFFSET %s",
        (user_id, limit, offset))


# ---------- search ----------

@bp.get("")
@login_required
def search_users():
    """GET /api/users?q=ana&page=1&per_page=20[&account_type=jobnehmer]
    Finds active users (jobgeber AND jobnehmer) by first name, last name
    or full name ("Ana Kola" and "Kola Ana" both match). Admins are not
    listed. Names that START with q come first."""
    q = " ".join((request.args.get("q") or "").split())   # trim + 1 space
    if len(q) < 2:
        return jsonify({"error": "q needs at least 2 characters"}), 400
    account_type = request.args.get("account_type")
    page     = max(request.args.get("page", 1, type=int), 1)
    per_page = min(max(request.args.get("per_page", 20, type=int), 1), 50)

    where = ("WHERE u.is_active = TRUE AND u.is_admin = FALSE "
             "AND (CONCAT(u.first_name, ' ', u.last_name) LIKE %s "
             "     OR CONCAT(u.last_name, ' ', u.first_name) LIKE %s)")
    contains    = f"%{escape_like(q)}%"     # anywhere in the name
    starts_with = f"{escape_like(q)}%"      # for sorting the best hits first
    params = [contains, contains]
    if account_type in ("jobgeber", "jobnehmer"):
        where += " AND u.account_type = %s"
        params.append(account_type)

    total = fetch_one(f"SELECT COUNT(*) AS total FROM users u {where}",
                      tuple(params))["total"]
    items = fetch_all(
        f"SELECT {PUBLIC_USER_COLUMNS} FROM users u "
        f"LEFT JOIN neighborhoods n ON n.neighborhood_id = u.neighborhood_id "
        f"{where} "
        f"ORDER BY (u.first_name LIKE %s OR u.last_name LIKE %s) DESC, "
        f"         u.first_name, u.last_name, u.user_id "
        f"LIMIT %s OFFSET %s",
        (*params, starts_with, starts_with, per_page, (page - 1) * per_page))
    return jsonify({"items": items, "page": page, "per_page": per_page,
                    "total": total,
                    "pages": (total + per_page - 1) // per_page})


def save_image(file, subfolder):
    """Shared helper: validates + stores an uploaded image,
    returns the relative path saved in the DB."""
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in current_app.config["ALLOWED_IMAGES"]:
        return None
    folder = os.path.join(current_app.config["UPLOAD_FOLDER"], subfolder)
    os.makedirs(folder, exist_ok=True)
    name = secure_filename(f"{uuid.uuid4().hex}.{ext}")
    file.save(os.path.join(folder, name))
    return f"/uploads/{subfolder}/{name}"


def delete_upload(rel_path):
    """Opposite of save_image: '/uploads/avatars/x.jpg' -> file removed.
    Only touches files inside UPLOAD_FOLDER; a missing file is fine."""
    if not rel_path or not rel_path.startswith("/uploads/"):
        return
    root = os.path.realpath(current_app.config["UPLOAD_FOLDER"])
    path = os.path.realpath(os.path.join(root, rel_path[len("/uploads/"):]))
    if os.path.commonpath([root, path]) != root:     # "../" tricks
        return
    try:
        os.remove(path)
    except OSError:
        pass


@bp.get("/<int:user_id>")
@optional_auth
def public_profile(user_id):
    user = fetch_one(
        "SELECT u.user_id, u.first_name, u.last_name, u.account_type, "
        "       n.name AS neighborhood, u.avatar_path, u.created_at "
        "FROM users u "
        "LEFT JOIN neighborhoods n ON n.neighborhood_id = u.neighborhood_id "
        "WHERE u.user_id=%s AND u.is_active=TRUE", (user_id,))
    if user is None:
        return jsonify({"error": "User not found"}), 404
    user.update(follow_counts(user_id))
    # is_following: does the logged-in visitor follow this user?
    # (null when nobody is logged in)
    user["is_following"] = None
    if g.user:
        user["is_following"] = fetch_one(
            "SELECT 1 FROM follows WHERE follower_id=%s AND followed_id=%s",
            (g.user["user_id"], user_id)) is not None
    return jsonify(user)


# ---------- follow / unfollow ----------

@bp.post("/<int:user_id>/follow")
@login_required
def follow(user_id):
    me = g.user
    if user_id == me["user_id"]:
        return jsonify({"error": "Cannot follow yourself"}), 400
    if not fetch_one("SELECT user_id FROM users WHERE user_id=%s "
                     "AND is_active=TRUE", (user_id,)):
        return jsonify({"error": "User not found"}), 404
    already = fetch_one("SELECT 1 FROM follows WHERE follower_id=%s "
                        "AND followed_id=%s", (me["user_id"], user_id))
    if not already:
        execute("INSERT IGNORE INTO follows (follower_id, followed_id) "
                "VALUES (%s,%s)", (me["user_id"], user_id))
        name = f"{me['first_name']} {me['last_name']}"
        execute(
            "INSERT INTO notifications "
            "(user_id, type, sender_id, message, message_translations) "
            "VALUES (%s,'follow',%s,%s,JSON_OBJECT('de',%s,'sq',%s,'en',%s))",
            (user_id, me["user_id"],
             f"{name} started following you",
             f"{name} folgt dir jetzt",
             f"{name} filloi të të ndjekë",
             f"{name} started following you"))
    return jsonify({"following": user_id, **follow_counts(user_id)}), \
        (200 if already else 201)


@bp.delete("/<int:user_id>/follow")
@login_required
def unfollow(user_id):
    execute("DELETE FROM follows WHERE follower_id=%s AND followed_id=%s",
            (g.user["user_id"], user_id))
    return jsonify({"unfollowed": user_id, **follow_counts(user_id)})


@bp.get("/<int:user_id>/followers")
@login_required
def followers(user_id):
    page     = max(request.args.get("page", 1, type=int), 1)
    per_page = min(max(request.args.get("per_page", 50, type=int), 1), 100)
    return jsonify(follow_list(user_id, "followers", per_page,
                               (page - 1) * per_page))


@bp.get("/<int:user_id>/following")
@login_required
def following(user_id):
    page     = max(request.args.get("page", 1, type=int), 1)
    per_page = min(max(request.args.get("per_page", 50, type=int), 1), 100)
    return jsonify(follow_list(user_id, "following", per_page,
                               (page - 1) * per_page))


@bp.put("/me")
@login_required
def update_me():
    d = request.get_json(silent=True) or {}
    allowed = ("first_name", "last_name", "phone", "neighborhood_id")
    updates = {k: d[k] for k in allowed if k in d}
    if not updates:
        return jsonify({"error": "Nothing to update"}), 400
    sets = ", ".join(f"{k}=%s" for k in updates)
    execute(f"UPDATE users SET {sets} WHERE user_id=%s",
            (*updates.values(), g.user["user_id"]))
    return jsonify({"updated": list(updates)})


@bp.post("/me/avatar")
@login_required
def upload_avatar():
    file = request.files.get("avatar")
    if file is None:
        return jsonify({"error": "No file field 'avatar'"}), 400
    path = save_image(file, "avatars")
    if path is None:
        return jsonify({"error": "Only png/jpg/jpeg/webp allowed"}), 400
    execute("UPDATE users SET avatar_path=%s WHERE user_id=%s",
            (path, g.user["user_id"]))
    return jsonify({"avatar_path": path}), 201


# ---------- delete my account ----------

@bp.delete("/me")
@login_required
def delete_me():
    """Deletes the account for good. Body: {"password": "..."}.

    One DELETE on users; the database removes everything that belongs to
    the user through ON DELETE CASCADE: worker profile, own jobs with their
    photos, offers and reviews, offers made, reviews written and received,
    messages on both sides, notifications, follows, bookmarks,
    subscriptions, e-mail settings, chatbot history, mail links and posts.
    Search and view logs stay, without the user (ON DELETE SET NULL).
    Old tokens stop working because the user no longer exists."""
    me = g.user
    uid = me["user_id"]
    if me["is_admin"]:      # admins are managed by hand, never deleted here
        return jsonify({"error": "Admin accounts cannot be deleted here",
                        "code": "admin_account"}), 403
    password = (request.get_json(silent=True) or {}).get("password") or ""
    row = fetch_one("SELECT password_hash, avatar_path FROM users "
                    "WHERE user_id=%s", (uid,))
    # 403, not 401: the frontend treats 401 as "logged out"
    if not check_password_hash(row["password_hash"], password):
        return jsonify({"error": "Password is wrong",
                        "code": "wrong_password"}), 403

    # The rows disappear by themselves, the image files on disk do not:
    # remember them before the delete.
    files = [row["avatar_path"]] + [r["file_path"] for r in fetch_all(
        "SELECT pp.file_path FROM problem_photos pp "
        "JOIN problems p ON p.problem_id = pp.problem_id "
        "WHERE p.customer_id=%s", (uid,))] + [r["image_path"] for r in fetch_all(
        "SELECT image_path FROM posts WHERE user_id=%s "
        "AND image_path IS NOT NULL", (uid,))]

    db = get_db()
    cur = db.cursor()
    try:
        # Jobs this user was doing for other customers would stay
        # 'assigned' to nobody: tell the customer and open them again.
        cur.execute(
            "INSERT INTO notifications (user_id, type, message, "
            "                           message_translations) "
            "SELECT customer_id, 'job', "
            "  CONCAT('Job #', problem_id, ' is open again: the worker '"
            "         'deleted their account'), "
            "  JSON_OBJECT("
            "   'de', CONCAT('Auftrag #', problem_id, ' ist wieder offen: '"
            "                'der Handwerker hat sein Konto gelöscht'), "
            "   'sq', CONCAT('Puna #', problem_id, ' është përsëri e hapur: '"
            "                'mjeshtri e fshiu llogarinë'), "
            "   'en', CONCAT('Job #', problem_id, ' is open again: the '"
            "                'worker deleted their account')) "
            "FROM problems WHERE assigned_worker_id=%s "
            "AND status IN ('assigned','in_progress')", (uid,))
        cur.execute("UPDATE problems SET status='open', "
                    "assigned_worker_id=NULL WHERE assigned_worker_id=%s "
                    "AND status IN ('assigned','in_progress')", (uid,))
        cur.execute("DELETE FROM users WHERE user_id=%s", (uid,))
        db.commit()             # all or nothing
    except mysql.connector.Error:
        db.rollback()
        raise
    finally:
        cur.close()

    for path in files:
        delete_upload(path)
    return clear_auth_cookie(jsonify({"deleted": True}))


# ---------- saved workers (customer bookmarks) ----------

@bp.get("/me/saved-workers")
@login_required
def list_saved_workers():
    # v_worker_search already has name, neighborhood, rating, price, speed
    return jsonify(fetch_all(
        "SELECT sw.saved_at, ws.* FROM saved_workers sw "
        "JOIN v_worker_search ws ON ws.worker_id = sw.worker_id "
        "WHERE sw.customer_id=%s ORDER BY sw.saved_at DESC",
        (g.user["user_id"],)))


@bp.post("/me/saved-workers/<int:worker_id>")
@login_required
def save_worker(worker_id):
    if not fetch_one("SELECT user_id FROM worker_profiles WHERE user_id=%s",
                     (worker_id,)):
        return jsonify({"error": "Worker not found"}), 404
    execute("INSERT IGNORE INTO saved_workers (customer_id, worker_id) "
            "VALUES (%s,%s)", (g.user["user_id"], worker_id))
    return jsonify({"saved": worker_id}), 201


@bp.delete("/me/saved-workers/<int:worker_id>")
@login_required
def unsave_worker(worker_id):
    execute("DELETE FROM saved_workers WHERE customer_id=%s AND worker_id=%s",
            (g.user["user_id"], worker_id))
    return jsonify({"removed": worker_id})
