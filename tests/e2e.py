"""End-to-end test of the NextJob API against the real seed (run against gunicorn)."""
import sys, requests
B = "http://127.0.0.1:8000"
ok = fail = 0
def check(name, cond, info=""):
    global ok, fail
    if cond: ok += 1
    else: fail += 1; print("FAIL", name, info)
def call(m, path, tok=None, **kw):
    h = {"Authorization": f"Bearer {tok}"} if tok else {}
    r = requests.request(m, B + path, headers=h, timeout=20, **kw)
    try: body = r.json()
    except Exception: body = r.text
    return r.status_code, body
def login(email, pw="test1234"):
    s, b = call("POST", "/api/auth/login", json={"email": email, "password": pw}); return b["token"]

# --- lookups / public
s, b = call("GET", "/api/health"); check("health", s == 200)
s, b = call("GET", "/api/categories"); check("categories no icon", s == 200 and len(b) == 15 and "icon" not in b[0])
s, b = call("GET", "/api/neighborhoods"); check("neighborhoods", s == 200 and len(b) == 38 and b[0]["is_city_quarter"] == 1, b[:1])
check("utf8 names", any(n["name"] == "Parrucë" for n in b))
s, b = call("GET", "/api/docs"); check("docs page", s == 200 and "<html" in b.lower() if isinstance(b, str) else False, s)

# --- auth
s, b = call("POST", "/api/auth/register", json={"first_name": "Test", "last_name": "Geber", "email": "t.geber@example.com", "password": "12345678"})
check("register needs account_type", s == 400 and "account_type" in b["error"], b)
s, b = call("POST", "/api/auth/register", json={"first_name": "Test", "last_name": "Geber", "email": "t.geber@example.com", "password": "12345678", "account_type": "admin"})
check("register bad account_type", s == 400, b)
s, b = call("POST", "/api/auth/register", json={"first_name": "Test", "last_name": "Geber", "email": "t.geber@example.com", "password": "12345678", "account_type": "jobgeber", "neighborhood_id": 999})
check("register bad neighborhood -> 400", s == 400 and "neighborhood_id" in b["error"], b)
s, b = call("POST", "/api/auth/register", json={"first_name": "Test", "last_name": "Geber", "email": "T.Geber@example.com", "password": "12345678", "account_type": "jobgeber", "neighborhood_id": 2})
check("register jobgeber", s == 201 and b["is_worker"] is False, b); tg = b["token"]
s, b = call("POST", "/api/auth/register", json={"first_name": "Test", "last_name": "Nehmer", "email": "t.nehmer@example.com", "password": "12345678", "account_type": "jobnehmer", "neighborhood_id": 3})
check("register jobnehmer -> worker", s == 201 and b["is_worker"] is True, b); tn = b["token"]
s, b = call("POST", "/api/auth/register", json={"first_name": "X", "last_name": "Y", "email": "t.geber@example.com", "password": "12345678", "account_type": "jobgeber"})
check("duplicate email 409", s == 409)
s, b = call("GET", "/api/auth/me", tg); check("me jobgeber", s == 200 and b["neighborhood"] == "Parrucë" and b["is_worker"] is False and "token_version" not in b, b)
s, b = call("GET", "/api/auth/me", tn); check("me jobnehmer", b["is_worker"] is True and b["account_type"] == "jobnehmer", b)
s, b = call("POST", "/api/auth/login", json={"email": "admin@nextjob.al", "password": "wrong"}); check("wrong pw 401", s == 401)
s, b = call("POST", "/api/auth/login", json={"email": "admin@nextjob.al", "password": "test1234"}); check("login returns account_type", s == 200 and b["account_type"] == "jobgeber", b)
admin = b["token"]
s, b = call("GET", "/api/auth/me"); check("me without token 401", s == 401)
s, b = call("POST", "/api/auth/forgot-password", json={"email": "nobody@example.com"}); check("forgot pw no oracle", s == 200 and b["sent"])
s, b = call("POST", "/api/auth/verify", json={"token": "nope"}); check("verify bad token", s == 400)
s, b = call("POST", "/api/auth/verify/request", tg); check("resend verify cooldown 429", s == 429, b)

# --- users
s, b = call("PUT", "/api/users/me", tg, json={"neighborhood_id": 5, "phone": "0691234567"}); check("update me", s == 200 and "neighborhood_id" in b["updated"], b)
s, b = call("PUT", "/api/users/me", tg, json={"neighborhood_id": 777}); check("update me bad nb", s == 400 and "neighborhood_id" in b["error"], b)
s, b = call("PUT", "/api/users/me", tg, json={"location": "Shkoder"}); check("old field ignored", s == 400)
s, b = call("GET", "/api/users/2"); check("public profile", s == 200 and b["neighborhood"] == "Perash" and "email" not in b, b)
s, b = call("POST", "/api/users/me/saved-workers/2", tg); check("save worker", s == 201)
s, b = call("GET", "/api/users/me/saved-workers", tg); check("saved workers list", s == 200 and b[0]["worker_id"] == 2 and "neighborhood" in b[0], b)
s, b = call("DELETE", "/api/users/me/saved-workers/2", tg); check("unsave worker", s == 200)

# --- workers
s, b = call("GET", "/api/workers?category=1&neighborhood=5"); check("search plumbers serving Perash", s == 200 and len(b) >= 1, b)
s, b2 = call("GET", "/api/workers?category=1"); check("neighborhood filter narrows", len(b2) >= len(b))
s, b = call("GET", "/api/workers?sort=avg_job_price&order=asc&per_page=5"); check("sort", s == 200 and len(b) == 5)
s, b = call("GET", "/api/workers/2"); check("worker profile", s == 200 and b["service_areas"] and b["categories"] and "reviews" in b, list(b)[:5])
s, b = call("GET", "/api/workers/999"); check("worker 404", s == 404)
s, b = call("PUT", "/api/workers/me/categories", tn, json={"category_ids": [1, 1, 15]}); check("set categories (dedupe)", s == 200 and b["category_ids"] == [1, 15], b)
s, b = call("PUT", "/api/workers/me/categories", tn, json={"category_ids": [1, 99]}); check("bad category -> 400, list kept", s == 400, b)
s, b = call("GET", "/api/workers/%d" % 101 if False else "/api/auth/me", tn); my_id = b["user_id"]
s, b = call("GET", f"/api/workers/{my_id}"); check("categories unchanged after failed replace", sorted(c["category_id"] for c in b["categories"]) == [1, 15], b["categories"])
s, b = call("PUT", "/api/workers/me/areas", tn, json={"neighborhood_ids": [1, 3, 5, 18]}); check("set areas", s == 200, b)
s, b = call("PUT", "/api/workers/me/areas", tn, json={"neighborhood_ids": []}); check("empty areas 400", s == 400)
s, b = call("PUT", "/api/workers/me/areas", tg, json={"neighborhood_ids": [1]}); check("areas need worker", s == 403)
s, b = call("PUT", "/api/workers/me", tn, json={"headline": "Hidraulik i ri", "years_experience": 3}); check("update worker", s == 200)
s, b = call("PUT", "/api/workers/me", tn, json={"years_experience": -2}); check("negative exp -> 400", s == 400 and "years_experience" in b["error"], b)
s, b = call("GET", "/api/workers/me/feed", tn); check("feed", s == 200 and isinstance(b, list) and (not b or ("score" in b[0] and "neighborhood" in b[0])), b[:1])
feed = b
s, b = call("POST", "/api/workers/me", tn); check("become worker twice 409", s == 409)

# --- problems (customer = tg)
# --- email verification gate (verified_required)
import re, time
s, b = call("POST", "/api/problems", tg, json={"category_id": 1, "neighborhood_id": 5, "title": "x", "description": "x", "contact_phone": "1"})
check("unverified cannot post problem", s == 403 and b.get("code") == "email_unverified", b)
s, b = call("POST", "/api/messages/2", tg, json={"content": "hi"}); check("unverified cannot message", s == 403 and b.get("code") == "email_unverified", b)
s, b = call("GET", "/api/problems?per_page=1"); pid0 = b[0]["problem_id"] if isinstance(b, list) else b["items"][0]["problem_id"]
s, b = call("POST", f"/api/problems/{pid0}/offers", tn, json={"price": 100}); check("unverified cannot offer", s == 403 and b.get("code") == "email_unverified", b)
s, b = call("GET", "/api/auth/me", tg); check("unverified can still use /me", s == 200 and b["is_verified"] is False)
def link_token(email):
    time.sleep(0.5)
    log = open("/tmp/gu.log", encoding="utf-8").read()
    i = log.rfind("mail to " + email)
    m = re.search(r"verify-email\?token=([\w\-]+)", log[i:]); return m.group(1) if m else None
for email, tok in (("t.geber@example.com", tg), ("t.nehmer@example.com", tn)):
    vt = link_token(email); check("verify link in mail " + email, vt is not None and "nextjob.htl-cloud.com/verify-email" in open("/tmp/gu.log").read())
    s, b = call("POST", "/api/auth/verify", json={"token": vt}); check("verify ok " + email, s == 200 and b["verified"], b)
    s, b = call("POST", "/api/auth/verify", json={"token": vt}); check("link single use", s == 400)
    s, b = call("GET", "/api/auth/me", tok); check("me verified " + email, b["is_verified"] is True, b)

s, b = call("POST", "/api/problems", tg, json={"category_id": 1, "title": "Test", "description": "d", "contact_phone": "069"}); check("create needs neighborhood", s == 400 and "neighborhood_id" in b["error"])
s, b = call("POST", "/api/problems", tg, json={"category_id": 1, "neighborhood_id": 5, "title": "Rrjedh rubineti", "description": "Pikon", "contact_phone": "0691234567", "budget": -5})
check("negative budget 400", s == 400 and "budget" in b["error"], b)
s, b = call("POST", "/api/problems", tg, json={"category_id": 1, "neighborhood_id": 5, "title": "Rrjedh rubineti", "description": "Pikon", "contact_phone": "0691234567", "urgency": "asap"})
check("bad urgency 400", s == 400 and "urgency" in b["error"], b)
s, b = call("POST", "/api/problems", tg, json={"category_id": 77, "neighborhood_id": 5, "title": "x", "description": "x", "contact_phone": "1"})
check("bad category 400", s == 400 and "category_id" in b["error"], b)
s, b = call("POST", "/api/problems", tg, json={"category_id": 1, "neighborhood_id": 5, "address": "Rruga Studenti 4", "title": "Rrjedh rubineti", "description": "Pikon gjithë kohën", "contact_phone": "0691234567", "budget": 2500, "urgency": "high"})
check("create problem", s == 201, b); pid = b["problem_id"]
s, b = call("GET", f"/api/problems?neighborhood=5&category=1", tg); check("list filter", s == 200 and any(p["problem_id"] == pid for p in b), b[:1])
check("card fields", {"neighborhood", "category", "offer_count", "cover_photo"} <= set(b[0]))
s, b = call("GET", f"/api/problems/{pid}"); check("detail hides phone anon", s == 200 and "contact_phone" not in b and "address" not in b and b["neighborhood"] == "Perash", list(b))
s, b = call("GET", f"/api/problems/{pid}", tg); check("detail shows phone owner", "contact_phone" in b and b["address"])
s, b = call("GET", "/api/problems/mine", tg); check("mine", s == 200 and b[0]["problem_id"] == pid)
s, b = call("PUT", f"/api/problems/{pid}", tg, json={"neighborhood_id": 3, "budget": 3000}); check("update problem", s == 200)
s, b = call("PUT", f"/api/problems/{pid}", tn, json={"budget": 1}); check("update not owner 403", s == 403)
s, b = call("GET", "/api/workers/me/feed", tn); check("new problem in new worker's feed (Rus, plumber)", any(p["problem_id"] == pid and float(p["score"]) == 100 for p in b), [(p["problem_id"], p["score"]) for p in b][:5])
# offers
s, b = call("POST", f"/api/problems/{pid}/offers", tn, json={"price": "abc"}); check("bad price 400", s == 400)
s, b = call("POST", f"/api/problems/{pid}/offers", tn, json={"price": 2800, "message": "Vij sot"}); check("make offer", s == 201, b); oid = b["offer_id"]
s, b = call("POST", f"/api/problems/{pid}/offers", tn, json={"price": 2800}); check("duplicate offer 400", s == 400 and "exists" in b["error"], b)
t2 = login("gjergj.prendi@example.com") if False else None
s, b = call("POST", f"/api/problems/{pid}/offers", tg, json={"price": 100}); check("jobgeber cannot offer 403", s == 403)
s, b = call("GET", f"/api/problems/{pid}/offers", tg); check("list offers", s == 200 and b[0]["worker"] == "Test Nehmer" and "avg_response_hours" in b[0], b)
s, b = call("GET", f"/api/problems/{pid}/offers", tn); check("offers only owner", s == 403)
s, b = call("PUT", f"/api/offers/{oid}/accept", tn); check("accept only owner", s == 403)
s, b = call("PUT", f"/api/offers/{oid}/accept", tg); check("accept", s == 200)
s, b = call("GET", f"/api/problems/{pid}", tn); check("assigned worker sees phone", "contact_phone" in b and b["status"] == "assigned")
s, b = call("GET", "/api/workers/me/jobs", tn); check("my jobs", s == 200 and b[0]["problem_id"] == pid and b[0]["address"], b[:1])
s, b = call("GET", "/api/workers/me/offers", tn); check("my offers", s == 200 and b[0]["status"] == "accepted" and b[0]["neighborhood"] == "Rus", b[:1])
s, b = call("PUT", f"/api/problems/{pid}/start", tn); check("start", s == 200)
s, b = call("POST", f"/api/problems/{pid}/review", tg, json={"rating": 5}); check("review before complete 400", s == 400)
s, b = call("PUT", f"/api/problems/{pid}/complete", tg); check("complete", s == 200)
s, b = call("POST", f"/api/problems/{pid}/review", tg, json={"rating": 9}); check("rating range", s == 400)
s, b = call("POST", f"/api/problems/{pid}/review", tg, json={"rating": 5, "text": "Erdhi në kohë dhe punoi shumë pastër."}); check("review", s == 201, b)
s, b = call("POST", f"/api/problems/{pid}/review", tg, json={"rating": 5}); check("review twice 400", s == 400)
s, b = call("GET", f"/api/workers/{my_id}"); check("review on profile", b["review_count"] == 1 and float(b["avg_rating"]) == 5)
s, b = call("GET", f"/api/analysis/workers/{my_id}")
check("new review analyzed automatically", s == 200 and b["sentiment"]["analyzed_reviews"] == 1
      and {c["category"] for c in b["strengths"]} == {"punctual", "high_quality"} and b["weaknesses"] == [], b)
# cancel + photos
s, b = call("POST", "/api/problems", tg, json={"category_id": 2, "neighborhood_id": 1, "title": "Priza", "description": "x", "contact_phone": "1"}); p2 = b["problem_id"]
png = b"\x89PNG\r\n\x1a\n" + b"0" * 30
s, b = call("POST", f"/api/problems/{p2}/photos", tg, files=[("photos", ("a.png", png, "image/png")), ("photos", ("b.png", png, "image/png"))]); check("photos", s == 201 and len(b["photos"]) == 2, b)
s, b = call("POST", f"/api/problems/{p2}/photos", tg, files=[("photos", ("c.exe", b"x", "application/octet-stream"))]); check("photo type", s == 400)
s, b = call("DELETE", f"/api/problems/{p2}", tg); check("cancel", s == 200)
s, b = call("DELETE", f"/api/problems/{p2}", tg); check("cancel twice", s == 400)
# saved problems
s, b = call("POST", "/api/workers/me/saved-problems/140", tn); check("save problem", s == 201)
s, b = call("GET", "/api/workers/me/saved-problems", tn); check("saved problems card", s == 200 and b[0]["problem_id"] == 140 and "saved_at" in b[0] and "neighborhood" in b[0], b[:1])
s, b = call("DELETE", "/api/workers/me/saved-problems/140", tn); check("unsave problem", s == 200)
s, b = call("POST", "/api/workers/me/saved-problems/9999", tn); check("save unknown 404", s == 404)

# --- messages / notifications
s, b = call("POST", f"/api/messages/{my_id}", tg, json={"content": "Faleminderit!", "problem_id": pid}); check("send msg", s == 201)
s, b = call("GET", "/api/messages/conversations", tn); check("conversations", s == 200 and b[0]["unread"] == 1, b[:1])
s, b = call("GET", f"/api/messages/{call('GET','/api/auth/me',tg)[1]['user_id']}", tn); check("thread", s == 200 and b[-1]["content"] == "Faleminderit!")
s, b = call("GET", "/api/notifications?unread=1", tn); check("notifications", s == 200 and len(b) >= 3, len(b))
s, b = call("PUT", "/api/notifications/read", tn, json={}); check("mark read", s == 200)
s, b = call("GET", "/api/notifications?unread=1", tn); check("all read", b == [])

# --- admin
s, b = call("GET", "/api/admin/stats", tg); check("admin only", s == 403)
s, b = call("GET", "/api/admin/stats", admin); check("admin stats", s == 200 and {"total_users", "active_jobs", "total_offers", "reported_content", "jobs_per_month", "neighborhood_demand", "category_demand"} <= set(b), list(b))
s, b = call("GET", "/api/admin/stats/jobs-per-month", admin); check("jobs per month", s == 200 and len(b) >= 10 and {"month", "posted", "completed", "cancelled"} <= set(b[0]), b[:1])
s, b = call("POST", "/api/admin/reviews/detect-fakes", admin); check("detect fakes", s == 200 and any(r["customer_id"] == 99 for r in b), b[:2])
s, b = call("PUT", f"/api/admin/users/{my_id}/deactivate", admin); check("deactivate", s == 200)
s, b = call("GET", "/api/auth/me", tn); check("deactivated -> 401", s == 401)
s, b = call("PUT", f"/api/admin/users/{my_id}/activate", admin); check("activate", s == 200)

# --- review analysis (Albanian model 2.0)
s, b = call("POST", "/api/analysis/preview", tg, json={"text": "Erdhi me dy orë vonesë dhe foli ashpër."})
check("preview: late + rude", s == 200 and {c["category"] for c in b["categories"]} == {"late", "rude"} and b["sentiment"] == "negative", b)
s, b = call("POST", "/api/analysis/preview", tg, json={"text": "Nuk ishte i shtrenjtë, por u vonua."})
check("preview: negation + mixed", {c["category"] for c in b["categories"]} == {"price_fair", "late"} and b["sentiment"] == "mixed", b)
s, b = call("POST", "/api/analysis/preview", tg, json={"text": "Faleminderit!", "rating": 5})
check("preview: no category -> stars", b["categories"] == [] and b["sentiment"] == "positive" and b["model_version"] == "2.0", b)
s, b = call("POST", "/api/analysis/preview", tg, json={"text": "ok", "rating": 9}); check("preview bad rating 400", s == 400)
s, b = call("POST", "/api/analysis/preview", tg, json={}); check("preview no text 400", s == 400)
s, b = call("POST", "/api/analysis/run", tg); check("run admin only", s == 403)
s, b = call("POST", "/api/analysis/run", admin); check("run: the 100 seed reviews", s == 200 and b["analyzed"] == 100, b)
s, b = call("POST", "/api/analysis/run", admin); check("run again: nothing left", b["analyzed"] == 0, b)
s, b = call("GET", "/api/analysis/reviews/7", tg)
check("stored analysis", s == 200 and {c["category"] for c in b["categories"]} == {"overpriced", "slow_response"}
      and b["sentiment"] == "negative" and b["model_version"] == "2.0", b)
s, b = call("GET", "/api/analysis/workers/5"); w5 = call("GET", "/api/workers/5")[1]
check("fake reviews not in strengths", b["sentiment"]["analyzed_reviews"] == w5["review_count"], (b["sentiment"], w5["review_count"]))
s, b = call("GET", "/api/admin/stats", admin); rs = b["review_sentiment"]
check("admin stats: review sentiment", rs["analyzed_reviews"] > 90 and rs["positive"] + rs["negative"] + rs["mixed"] + rs["neutral"] == rs["analyzed_reviews"], rs)
check("admin stats: review categories", len(b["review_categories"]) == 10 and {"category", "polarity", "total_mentions"} <= set(b["review_categories"][0]), b["review_categories"][:1])

# --- timestamps are UTC (API says "GMT" -> must really be GMT)
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
gid = call("GET", "/api/auth/me", tg)[1]["user_id"]
call("PUT", "/api/notifications/read", tn, json={})
s, b = call("POST", f"/api/messages/{my_id}", tg, json={"content": "Ora?"}); check("send msg 2", s == 201); mid = b["message_id"]
s, b = call("GET", "/api/notifications?unread=1", tn); n_msg = b[0]
age = abs((datetime.now(timezone.utc) - parsedate_to_datetime(n_msg["created_at"])).total_seconds())
check("created_at is real UTC", age < 120, (n_msg["created_at"], age))

# --- notifications linked to messages
check("notif has message link", n_msg["type"] == "message" and n_msg["message_id"] == mid and n_msg["sender_id"] == gid and n_msg["chat_url"] == f"/chat/{gid}" and n_msg["sender_first_name"] == "Test", n_msg)
s, b = call("POST", f"/api/users/{my_id}/follow", tg); check("follow", s == 201 and b["followers_count"] == 1, b)
s, b = call("GET", f"/api/messages/{gid}", tn); check("open chat", s == 200)
s, b = call("GET", "/api/notifications?unread=1", tn)
check("opening chat reads only its message notifs", [n["type"] for n in b] == ["follow"] and b[0]["sender_id"] == gid and b[0]["chat_url"] is None, b)
s, b = call("GET", "/api/notifications", tn); check("read notifs are kept", any(n["notification_id"] == n_msg["notification_id"] and n["is_read"] for n in b))

# --- follow / unfollow
s, b = call("POST", f"/api/users/{my_id}/follow", tg); check("follow twice = 200", s == 200 and b["followers_count"] == 1, b)
s, b = call("POST", f"/api/users/{gid}/follow", tg); check("follow self 400", s == 400)
s, b = call("POST", "/api/users/99999/follow", tg); check("follow unknown 404", s == 404)
s, b = call("GET", f"/api/users/{my_id}", tg); check("profile is_following", b["is_following"] is True and b["followers_count"] == 1, b)
s, b = call("GET", f"/api/users/{my_id}"); check("profile anon is_following null", b["is_following"] is None)
s, b = call("GET", "/api/auth/me", tn); check("me followers list", b["followers_count"] == 1 and b["followers"][0]["id"] == gid and "email" not in b["followers"][0], b.get("followers"))
s, b = call("GET", "/api/auth/me", tg); check("me following list", b["following_count"] == 1 and b["following"][0]["user_id"] == my_id)
s, b = call("GET", f"/api/users/{my_id}/followers", tg); check("followers endpoint", s == 200 and len(b) == 1)
s, b = call("DELETE", f"/api/users/{my_id}/follow", tg); check("unfollow", s == 200 and b["followers_count"] == 0, b)

# --- user search
s, b = call("GET", "/api/users?q=test", tg); check("search needs login", call("GET", "/api/users?q=test")[0] == 401)
check("search finds both account types", s == 200 and {u["account_type"] for u in b["items"]} == {"jobgeber", "jobnehmer"} and b["total"] == 2, b)
check("search public fields only", set(b["items"][0]) == {"user_id", "id", "first_name", "last_name", "account_type", "avatar_path", "neighborhood"}, b["items"][0])
s, b = call("GET", "/api/users?q=Nehmer%20Test", tg); check("search full name reversed", b["total"] == 1 and b["items"][0]["user_id"] == my_id, b)
s, b = call("GET", "/api/users?q=test&account_type=jobgeber&per_page=1", tg); check("search filter + pagination", b["total"] == 1 and b["pages"] == 1 and b["per_page"] == 1)
s, b = call("GET", "/api/users?q=a", tg); check("search min 2 chars", s == 400)
s, b = call("GET", "/api/users?q=%25%25", tg); check("search % is literal", s == 200 and b["total"] == 0)
s, b = call("GET", "/api/users?q=admin", tg); check("search hides admins", all(u["user_id"] != 1 for u in b["items"]))

# --- Ziel 24: plans / subscription / e-mail preferences
s, b = call("GET", "/api/plans?lang=sq"); check("plans", s == 200 and [p["code"] for p in b] == ["basic", "premium"] and b[0]["name_localized"] == "Bazë", b)
s, b = call("GET", "/api/users/me/subscription", tg); check("default basic", b["plan"]["code"] == "basic" and b["subscription"] is None)
s, b = call("POST", "/api/users/me/subscription", tg, json={"plan": "premium"}); check("premium -> pending", s == 201 and b["pending"]["status"] == "pending" and b["plan"]["code"] == "basic", b); sid = b["pending"]["subscription_id"]
s, b = call("POST", "/api/users/me/subscription", tg, json={"plan": "premium"}); check("no duplicate pending", s == 200 and b["pending"]["subscription_id"] == sid)
s, b = call("PUT", f"/api/admin/subscriptions/{sid}/activate", tg); check("activate admin only", s == 403)
s, b = call("PUT", f"/api/admin/subscriptions/{sid}/activate", admin, json={"payment_reference": "test"}); check("admin activates", s == 200)
s, b = call("GET", "/api/users/me/subscription", tg); check("now premium", b["plan"]["code"] == "premium" and b["subscription"]["ends_at"] and b["pending"] is None, b)
s, b = call("DELETE", "/api/users/me/subscription", tg); check("cancel keeps paid time", b["plan"]["code"] == "premium" and b["subscription"]["status"] == "canceled", b)
s, b = call("GET", "/api/users/me/email-preferences", tg); check("prefs default", s == 200 and b["newsletter"] is False and b["notify_messages"] is True and "unsubscribe_token" not in b, b)
s, b = call("PUT", "/api/users/me/email-preferences", tg, json={"newsletter": True, "notify_offers": False}); check("prefs update", b["newsletter"] is True and b["notify_offers"] is False and b["newsletter_changed_at"], b)
s, b = call("PUT", "/api/users/me/email-preferences", tg, json={"newsletter": 1}); check("prefs only booleans", s == 400)
s, b = call("GET", "/api/admin/newsletter/subscribers", admin); sub = [r for r in b if r["user_id"] == gid]; check("subscriber list", len(sub) == 1 and len(sub[0]["unsubscribe_token"]) == 64, b)
s, b = call("POST", "/api/email/unsubscribe", json={"token": "x" * 64}); check("unsubscribe bad token", s == 404)
s, b = call("POST", "/api/email/unsubscribe", json={"token": sub[0]["unsubscribe_token"]}); check("unsubscribe newsletter", s == 200 and b["unsubscribed"] == "newsletter")
s, b = call("GET", "/api/users/me/email-preferences", tg); check("newsletter off, rest kept", b["newsletter"] is False and b["notify_messages"] is True)
# a premium request canceled before payment must not count as premium
s, b = call("POST", "/api/users/me/subscription", tn, json={"plan": "premium"}); check("tn premium -> pending", s == 201 and b["pending"] is not None, b)
s, b = call("DELETE", "/api/users/me/subscription", tn); check("canceled pending is NOT premium", b["plan"]["code"] == "basic" and b["subscription"] is None and b["pending"] is None, b)
s, b = call("POST", "/api/users/me/subscription", tn, json={"plan": "premium"}); check("can ask for premium again", s == 201, b)
s, b = call("DELETE", "/api/users/me/subscription", tn); check("cancel again -> basic", b["plan"]["code"] == "basic")

# --- change password (tn has 12345678)
s, b = call("POST", "/api/auth/forgot-password", json={"email": "t.nehmer@example.com"}); time.sleep(0.5)
log = open("/tmp/gu.log", encoding="utf-8").read()
m = re.search(r"reset-password\?token=([\w\-]+)", log[log.rfind("mail to t.nehmer@example.com"):]); rt = m.group(1) if m else None
check("reset link in mail", rt is not None)
s, b = call("PUT", "/api/auth/change-password", json={"current_password": "12345678", "new_password": "neuesPasswort1"}); check("change pw needs login", s == 401)
s, b = call("PUT", "/api/auth/change-password", tn, json={"new_password": "neuesPasswort1"}); check("change pw both fields", s == 400)
s, b = call("PUT", "/api/auth/change-password", tn, json={"current_password": "12345678", "new_password": "kurz"}); check("change pw min 8", s == 400)
s, b = call("PUT", "/api/auth/change-password", tn, json={"current_password": "falsch123", "new_password": "neuesPasswort1"}); check("change pw wrong current 403", s == 403 and b["code"] == "wrong_password", b)
s, b = call("PUT", "/api/auth/change-password", tn, json={"current_password": "12345678", "new_password": "12345678"}); check("change pw must differ", s == 400)
r = requests.put(B + "/api/auth/change-password", headers={"Authorization": f"Bearer {tn}"}, json={"current_password": "12345678", "new_password": "neuesPasswort1"}, timeout=20)
check("change pw ok + new cookie", r.status_code == 200 and r.json()["changed"] is True and f"token={r.json()['token']}" in r.headers.get("Set-Cookie", ""), r.text)
tn_new = r.json()["token"]
s, b = call("GET", "/api/auth/me", tn); check("other sessions logged out", s == 401)
s, b = call("GET", "/api/auth/me", tn_new); check("new token works", s == 200 and b["user_id"] == my_id)
s, b = call("POST", "/api/auth/login", json={"email": "t.nehmer@example.com", "password": "12345678"}); check("old pw rejected", s == 401)
s, b = call("POST", "/api/auth/login", json={"email": "t.nehmer@example.com", "password": "neuesPasswort1"}); check("login with new pw", s == 200)
s, b = call("POST", "/api/auth/reset-password", json={"token": rt, "password": "nochEinPasswort1"}); check("open reset link burned", s == 400, b)

# --- delete my account (hard delete) - only users created right here
reg = lambda first, last, email, kind: call("POST", "/api/auth/register", json={"first_name": first, "last_name": last, "email": email, "password": "12345678", "account_type": kind})[1]
b = reg("Del", "Kunde", "d.kunde@example.com", "jobgeber"); dk, dk_id = b["token"], b["user_id"]
b = reg("Del", "Worker", "d.worker@example.com", "jobnehmer"); dw, dw_id = b["token"], b["user_id"]
for email in ("d.kunde@example.com", "d.worker@example.com"):
    s, b = call("POST", "/api/auth/verify", json={"token": link_token(email)}); check("verify " + email, s == 200)
s, b = call("POST", "/api/problems", dk, json={"category_id": 1, "neighborhood_id": 5, "title": "Del test", "description": "x", "contact_phone": "069"}); dpid = b["problem_id"]
s, b = call("POST", f"/api/problems/{dpid}/photos", dk, files=[("photos", ("a.png", png, "image/png"))]); dphoto = b["photos"][0]
s, b = call("POST", f"/api/problems/{dpid}/offers", dw, json={"price": 1500}); doid = b["offer_id"]
s, b = call("PUT", f"/api/offers/{doid}/accept", dk); check("delete setup: job assigned", s == 200)
s, b = call("POST", "/api/users/me/avatar", dw, files={"avatar": ("me.png", png, "image/png")}); davatar = b["avatar_path"]
s, b = call("POST", f"/api/messages/{dk_id}", dw, json={"content": "Vij nesër"}); check("delete setup: message", s == 201)
check("uploads there before delete", call("GET", davatar)[0] == 200 and call("GET", dphoto)[0] == 200)
s, b = call("DELETE", "/api/users/me", json={"password": "12345678"}); check("delete needs login", s == 401)
s, b = call("DELETE", "/api/users/me", dw, json={"password": "falsch123"}); check("delete wrong pw 403", s == 403 and b["code"] == "wrong_password", b)
s, b = call("DELETE", "/api/users/me", dw); check("delete without pw 403", s == 403)
s, b = call("DELETE", "/api/users/me", admin, json={"password": "test1234"}); check("admin cannot delete himself", s == 403 and b["code"] == "admin_account", b)
r = requests.delete(B + "/api/users/me", headers={"Authorization": f"Bearer {dw}"}, json={"password": "12345678"}, timeout=20)
check("delete worker + cookie cleared", r.status_code == 200 and r.json()["deleted"] is True and "token=;" in r.headers.get("Set-Cookie", ""), r.text)
s, b = call("GET", "/api/auth/me", dw); check("deleted user's token 401", s == 401)
s, b = call("POST", "/api/auth/login", json={"email": "d.worker@example.com", "password": "12345678"}); check("deleted user cannot log in", s == 401)
s, b = call("GET", f"/api/users/{dw_id}"); check("deleted profile 404", s == 404)
s, b = call("GET", f"/api/problems/{dpid}", dk); check("his job is open again", b["status"] == "open" and b["assigned_worker_id"] is None, b)
s, b = call("GET", "/api/notifications?lang=de", dk); check("customer is told", any("wieder offen" in (n.get("message_localized") or "") for n in b), b[:2])
s, b = call("GET", "/api/messages/conversations", dk); check("chat with deleted user gone", all(c["partner_id"] != dw_id for c in b), b)
check("avatar file removed", call("GET", davatar)[0] == 404)
r = requests.delete(B + "/api/users/me", headers={"Authorization": f"Bearer {dk}"}, json={"password": "12345678"}, timeout=20); check("delete customer", r.status_code == 200)
s, b = call("GET", f"/api/problems/{dpid}"); check("customer's jobs deleted", s == 404)
check("problem photo removed", call("GET", dphoto)[0] == 404)
b = reg("Del", "Worker", "d.worker@example.com", "jobnehmer"); check("email can be used again", "token" in b, b)

# --- homepage content (CMS) - expects an empty site_content (fresh reset_db)
s, b = call("GET", "/api/content?lang=fr"); check("content unknown lang 400", s == 400 and b["error"] == "Unknown lang", b)
s, b = call("GET", "/api/content"); check("content without lang 400", s == 400, b)
s, b = call("GET", "/api/content?lang=de"); check("content empty -> {}", s == 200 and b == {}, b)
s, b = call("PUT", "/api/content/home_hero_title1", json={"lang": "de", "value": "x"}); check("content put needs login", s == 401)
s, b = call("PUT", "/api/content/home_hero_title1", tg, json={"lang": "de", "value": "x"}); check("content put admin only", s == 403)
s, b = call("PUT", "/api/content/home_footer", admin, json={"lang": "de", "value": "x"}); check("content unknown key 400", s == 400, b)
s, b = call("PUT", "/api/content/home_hero_title1", admin, json={"lang": "all", "value": "x"}); check("text key needs de/en/sq", s == 400, b)
s, b = call("PUT", "/api/content/hero_image", admin, json={"lang": "de", "value": "https://example.com/a.jpg"}); check("image key needs all", s == 400, b)
s, b = call("PUT", "/api/content/home_hero_title1", admin, json={"lang": "de", "value": "   "}); check("content empty value 400", s == 400, b)
s, b = call("PUT", "/api/content/home_hero_title1", admin, json={"lang": "de", "value": "a" * 1001}); check("content too long 400", s == 400, b)
s, b = call("PUT", "/api/content/hero_image", admin, json={"lang": "all", "value": "http://example.com/a.jpg"}); check("image needs https", s == 400, b)
s, b = call("PUT", "/api/content/home_hero_title1", admin, json={"lang": "de", "value": "E2E Titel"}); check("content put", s == 200 and b == {"key": "home_hero_title1", "lang": "de", "value": "E2E Titel"}, b)
s, b = call("PUT", "/api/content/home_hero_title1", admin, json={"lang": "de", "value": "E2E Titel 2"}); check("content put replaces", s == 200 and b["value"] == "E2E Titel 2", b)
s, b = call("POST", "/api/content/upload", admin); check("upload no file 400", s == 400 and "photo" in b["error"], b)
s, b = call("POST", "/api/content/upload", admin, files={"photo": ("a.gif", png, "image/gif")}); check("upload wrong type 400", s == 400, b)
s, b = call("POST", "/api/content/upload", tg, files={"photo": ("a.png", png, "image/png")}); check("upload admin only", s == 403)
s, b = call("POST", "/api/content/upload", admin, files={"photo": ("a.png", png, "image/png")}); check("upload", s == 201 and b["url"].startswith("/uploads/content/"), b); hero = b["url"]
check("uploaded photo served", call("GET", hero)[0] == 200)
s, b = call("PUT", "/api/content/hero_image", admin, json={"lang": "all", "value": "https://nextjob.htl-cloud.com" + hero}); check("save hero image", s == 200, b)
s, b = call("PUT", "/api/content/hero_image", admin, json={"lang": "all", "value": "/images/creative-work.jpg"}); check("default image allowed", s == 200, b)
s, b = call("GET", "/api/content?lang=de"); check("content de", b == {"home_hero_title1": "E2E Titel 2", "hero_image": "/images/creative-work.jpg"}, b)
s, b = call("GET", "/api/content?lang=en"); check("content en: image yes, de text no", b == {"hero_image": "/images/creative-work.jpg"}, b)
s, b = call("DELETE", "/api/content/home_hero_title1?lang=de", tg); check("content delete admin only", s == 403)
s, b = call("DELETE", "/api/content/home_hero_title1?lang=de", admin); check("content delete", s == 200, b)
s, b = call("DELETE", "/api/content/hero_image?lang=all", admin); check("content delete image", s == 200, b)
s, b = call("GET", "/api/content?lang=de"); check("content back to default", s == 200 and b == {}, b)

# --- posts (Ziel 11, Jobgeber dashboard "Beiträge"); tg = verified jobgeber, tn_new = jobnehmer
tg_id = call("GET", "/api/auth/me", tg)[1]["user_id"]
s, b = call("POST", "/api/posts", json={"title": "x"}); check("post needs login", s == 401)
s, b = call("POST", "/api/posts", tn_new, json={"title": "x"}); check("jobnehmer cannot post", s == 403, b)
s, b = call("POST", "/api/posts", tg, json={"caption": "no title"}); check("post needs title", s == 400 and "title" in b["error"], b)
s, b = call("POST", "/api/posts", tg, json={"title": "x" * 101}); check("post title max 100", s == 400, b)
s, b = call("POST", "/api/posts", tg, json={"title": "x", "caption": "y" * 601}); check("post caption max 600", s == 400, b)
s, b = call("POST", "/api/posts", tg, data={"title": "x"}, files={"image": ("a.gif", png, "image/gif")}); check("post wrong image type", s == 400, b)
s, b = call("POST", "/api/posts", tg, data={"title": "Renovim në Parrucë", "caption": "Kërkojmë elektricist", "hashtags": "renovim, #shkoder renovim"}, files={"image": ("a.png", png, "image/png")})
check("create post with image", s == 201 and str(b.get("image_path")).startswith("/uploads/posts/"), b); post1, post_img = b.get("post_id"), b.get("image_path")
check("post image served", call("GET", post_img)[0] == 200)
s, b = call("POST", "/api/posts", tg, json={"title": "Pa foto"}); check("create post json, no image", s == 201 and b["image_path"] is None, b); post2 = b.get("post_id")
s, b = call("GET", f"/api/posts?user_id={tg_id}")
check("feed newest first", s == 200 and [p["post_id"] for p in b] == [post2, post1] and {"post_id", "title", "caption", "hashtags", "image_path", "created_at"} <= set(b[0]), b)
check("hashtags cleaned", b[1]["hashtags"] == "#renovim #shkoder", b[1:])
s, b = call("GET", "/api/posts?per_page=-5"); check("bad per_page no 500", s == 200 and len(b) <= 1, b)
s, b = call("GET", "/api/posts/mine"); check("my posts need login", s == 401)
s, b = call("GET", "/api/posts/mine", tg); check("my posts", s == 200 and [p["post_id"] for p in b] == [post2, post1], b)
s, b = call("PUT", f"/api/posts/{post1}", tn_new, json={"title": "hack"}); check("edit other's post 403", s == 403, b)
s, b = call("PUT", "/api/posts/999999", tg, json={"title": "x"}); check("edit missing post 404", s == 404, b)
s, b = call("PUT", f"/api/posts/{post1}", tg, data={"title": "Renovim (ndryshuar)", "remove_image": "false"}); check("remove_image=false keeps photo", s == 200 and b["image_path"] == post_img, b)
s, b = call("PUT", f"/api/posts/{post1}", tg, data={"title": "Renovim", "remove_image": "true"}); check("remove_image=true removes photo", s == 200 and b["image_path"] is None, b)
check("old post photo deleted from disk", call("GET", post_img)[0] == 404)
s, b = call("DELETE", f"/api/posts/{post1}", tn_new); check("delete other's post 403", s == 403)
for pid in (post1, post2):
    s, b = call("DELETE", f"/api/posts/{pid}", tg); check("delete post", s == 200 and b["deleted"] == pid, b)
s, b = call("DELETE", f"/api/posts/{post1}", tg); check("delete again 404", s == 404)
s, b = call("GET", f"/api/posts?user_id={tg_id}"); check("posts gone", s == 200 and b == [], b)

# --- misc errors
s, b = call("GET", "/api/nope"); check("404 json", s == 404 and b["error"])
s, b = call("POST", "/api/categories"); check("405 json", s == 405)
print(f"\n{ok} passed, {fail} failed")
sys.exit(1 if fail else 0)
