"""Posts of a jobgeber (Ziel 11, "Beiträge" tab on the Jobgeber dashboard).

Short public posts: title, caption, hashtags, optional photo. Jobs
themselves stay in the problems table. Same style as problem_routes:
writing needs a verified jobgeber account, only the owner may change or
delete a post. Photos go through the shared save_image helper and are
removed from disk again when they are replaced or the post is deleted."""

from flask import Blueprint, g, jsonify, request

from auth import login_required, verified_required
from db import execute, fetch_all, fetch_one
from routes.user_routes import delete_upload, save_image

bp = Blueprint("posts", __name__, url_prefix="/api/posts")

POST_SELECT = (
    "SELECT p.post_id, p.user_id, p.title, p.caption, p.hashtags, "
    "       p.image_path, p.created_at, p.updated_at, "
    "       CONCAT(u.first_name,' ',u.last_name) AS author "
    "FROM posts p JOIN users u ON u.user_id = p.user_id ")

# multipart sends everything as text: "false" must not count as yes
YES = ("1", "true", "on", "yes")


def clean_hashtags(raw):
    """'bau, #shkoder bau' -> '#bau #shkoder'. Unique, max 40 characters
    per tag, max 300 in total. Nothing left -> None."""
    if isinstance(raw, list):
        raw = " ".join(str(t) for t in raw)
    tags = []
    for word in str(raw or "").replace(",", " ").split():
        tag = ("#" + word.lstrip("#"))[:40]
        if len(tag) == 1 or tag in tags:
            continue
        if len(" ".join(tags + [tag])) > 300:
            break
        tags.append(tag)
    return " ".join(tags) or None


def owned_post_or_404(post_id):
    p = fetch_one("SELECT * FROM posts WHERE post_id=%s", (post_id,))
    if p is None:
        return None, (jsonify({"error": "Post not found"}), 404)
    if p["user_id"] != g.user["user_id"]:
        return None, (jsonify({"error": "Not your post"}), 403)
    return p, None


def read_form():
    """Accepts multipart (with image) and plain JSON.
    Returns (title, caption, all fields) or an error response."""
    if request.is_json:
        d = request.get_json(silent=True) or {}
    else:
        d = request.form.to_dict()
    title = str(d.get("title") or "").strip()
    caption = str(d.get("caption") or "").strip()
    if not title:
        return None, None, None, (jsonify({"error": "Required: title"}), 400)
    if len(title) > 100 or len(caption) > 600:
        return None, None, None, (jsonify(
            {"error": "Title max 100, caption max 600 characters"}), 400)
    return title, caption, d, None


def save_post_image():
    """Optional multipart file "image" -> (path or None, error)."""
    file = request.files.get("image")
    if not file or not file.filename:
        return None, None
    path = save_image(file, "posts")
    if path is None:
        return None, (jsonify({"error": "Only png/jpg/jpeg/webp allowed"}), 400)
    return path, None


@bp.get("")
def list_posts():
    """Public feed, newest first. ?user_id= limits it to one jobgeber.
    Posts of blocked (deactivated) users are hidden."""
    user_id = request.args.get("user_id", type=int)
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = max(min(request.args.get("per_page", 20, type=int), 50), 1)
    sql, params = POST_SELECT + "WHERE u.is_active = TRUE", []
    if user_id:
        sql += " AND p.user_id=%s"
        params.append(user_id)
    sql += " ORDER BY p.created_at DESC, p.post_id DESC LIMIT %s OFFSET %s"
    params += [per_page, (page - 1) * per_page]
    return jsonify(fetch_all(sql, tuple(params)))


@bp.get("/mine")
@login_required
def my_posts():
    return jsonify(fetch_all(
        POST_SELECT + "WHERE p.user_id=%s "
        "ORDER BY p.created_at DESC, p.post_id DESC", (g.user["user_id"],)))


@bp.post("")
@verified_required
def create_post():
    if g.user["account_type"] != "jobgeber":
        return jsonify({"error": "Only jobgeber accounts can post"}), 403
    title, caption, d, err = read_form()
    if err:
        return err
    image_path, err = save_post_image()
    if err:
        return err
    post_id = execute(
        "INSERT INTO posts (user_id, title, caption, hashtags, image_path) "
        "VALUES (%s,%s,%s,%s,%s)",
        (g.user["user_id"], title, caption or None,
         clean_hashtags(d.get("hashtags")), image_path))
    return jsonify({"post_id": post_id, "image_path": image_path}), 201


@bp.put("/<int:post_id>")
@verified_required
def update_post(post_id):
    """Same fields as create; title, caption and hashtags are replaced.
    New file "image" replaces the photo, remove_image=true removes it."""
    p, err = owned_post_or_404(post_id)
    if err:
        return err
    title, caption, d, err = read_form()
    if err:
        return err
    new_image, err = save_post_image()
    if err:
        return err

    old_image = p["image_path"]
    image_path = old_image
    if str(d.get("remove_image")).lower() in YES:
        image_path = None
    if new_image:
        image_path = new_image

    execute("UPDATE posts SET title=%s, caption=%s, hashtags=%s, image_path=%s "
            "WHERE post_id=%s",
            (title, caption or None, clean_hashtags(d.get("hashtags")),
             image_path, post_id))
    if old_image and old_image != image_path:
        delete_upload(old_image)          # replaced or removed -> file goes
    return jsonify({"updated": post_id, "image_path": image_path})


@bp.delete("/<int:post_id>")
@login_required
def delete_post(post_id):
    p, err = owned_post_or_404(post_id)
    if err:
        return err
    execute("DELETE FROM posts WHERE post_id=%s", (post_id,))
    delete_upload(p["image_path"])
    return jsonify({"deleted": post_id})
