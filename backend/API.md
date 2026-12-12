# NextJob REST API — Contract

**Try every endpoint live:** `https://nextjob.htl-cloud.com/api/docs`
(locally: `http://localhost:5000/api/docs`)

Base URL: `/api` · all responses are JSON · errors: `{"error": "..."}`

**Authentication:** register/login return a token. Send it on every protected
request as `Authorization: Bearer <token>`.
🔒 = login · 👷 = worker profile · 🛡 = admin · ✉ = email must be confirmed, otherwise 403 `{code: "email_unverified"}`

**Conventions**
- The database is English. Category names (`Plumber`, …) are translation keys;
  the frontend shows Albanian/German.
- Locations are IDs from `GET /neighborhoods` (Shkodër only), never free text.
- Prices and budgets are in Lek.
- A wrong `category_id` / `neighborhood_id`, a budget ≤ 0, an unknown
  `urgency` etc. are rejected by the database → `400 {"error": "Unknown …" / "Invalid …"}`.
- **All times are UTC.** The API sends them like `"Sun, 29 Nov 2026 18:16:58 GMT"`;
  `new Date(value)` in the browser shows the local time incl. summer/winter
  time. Never add or subtract hours in the frontend.

## Fixed lists
| Method | Endpoint | Returns |
|---|---|---|
| GET | `/categories` | `[{category_id, name}]` |
| GET | `/neighborhoods` | `[{neighborhood_id, name, is_city_quarter, city}]` — quarters first, then the units around the city |

## Auth
| Method | Endpoint | Body | Returns |
|---|---|---|---|
| POST | `/auth/register` | first_name, last_name, email, password (min. 8), **account_type** (`jobgeber` \| `jobnehmer`), phone?, neighborhood_id? | 201 `{user_id, token, is_verified:false, account_type, is_worker}` — a jobnehmer gets an empty worker profile automatically; sends the confirmation mail |
| POST | `/auth/login` | email, password | `{user_id, token, is_verified, account_type}` |
| GET 🔒 | `/auth/me` | – | current user incl. `neighborhood_id`, `neighborhood`, `account_type`, `is_worker`, `is_verified`, `is_admin`, `followers_count`, `following_count`, `followers[]`, `following[]` |
| POST 🔒 | `/auth/verify/request` | – | resends the confirmation mail (429 within 60 s) |
| POST | `/auth/verify` | token | `{verified:true}` |
| POST | `/auth/forgot-password` | email | always `{sent:true}` |
| POST | `/auth/reset-password` | token, password | new `{user_id, token}`; older tokens stop working |
| PUT 🔒 | `/auth/change-password` | current_password, new_password (min. 8, not the same as now) | `{changed:true, token}` + new cookie — **store the new token**: the old one and every other session are logged out, open reset links stop working · 403 `{code:"wrong_password"}` |

## Users
| Method | Endpoint | Body / Params | Returns |
|---|---|---|---|
| GET 🔒 | `/users?q=…` | q (min. 2 chars, first/last/full name), account_type?, page?, per_page? (max 50) | `{items:[{user_id, id, first_name, last_name, account_type, avatar_path, neighborhood}], page, per_page, total, pages}` — active users only, no admins, no email/phone |
| GET | `/users/<id>` | – | public profile (no email/phone) + `followers_count`, `following_count`, `is_following` (null when not logged in) |
| PUT 🔒 | `/users/me` | first_name?, last_name?, phone?, neighborhood_id? | updated fields |
| POST 🔒 | `/users/me/avatar` | multipart `avatar` | `{avatar_path}` |
| DELETE 🔒 | `/users/me` | password | `{deleted:true}`, cookie cleared — **deletes the account for good** with everything that belongs to it (own jobs + photos, offers, reviews written and received, messages on both sides, follows, bookmarks, subscriptions, settings). Jobs the user was doing as a worker go back to `open` and the customer gets a notification. 403 `{code:"wrong_password"}` · 403 `{code:"admin_account"}` for admins |
| GET 🔒 | `/users/me/saved-workers` | – | bookmarked workers with rating/price/speed |
| POST / DELETE 🔒 | `/users/me/saved-workers/<id>` | – | 201 / 200 |

## Follow
Any active user can follow any other. Following sends the other user a `follow` notification.

| Method | Endpoint | Body / Params | Returns |
|---|---|---|---|
| POST 🔒 | `/users/<id>/follow` | – | 201 new · 200 already following → `{following, followers_count, following_count}` · 400 yourself · 404 unknown |
| DELETE 🔒 | `/users/<id>/follow` | – | `{unfollowed, followers_count, following_count}` |
| GET 🔒 | `/users/<id>/followers` | page?, per_page? (max 100) | `[{user_id, id, first_name, last_name, account_type, avatar_path, neighborhood, followed_at}]` |
| GET 🔒 | `/users/<id>/following` | page?, per_page? | same as above |

## Workers
| Method | Endpoint | Body / Params | Returns |
|---|---|---|---|
| GET | `/workers` | ?category, ?neighborhood (= serves there), ?sort (avg_rating \| avg_job_price \| avg_response_hours \| completed_jobs \| years_experience), ?order, ?page, ?per_page | worker directory |
| GET | `/workers/<id>` | – | profile + categories + service_areas + last 20 reviews |
| POST 🔒 | `/workers/me` | headline?, bio?, years_experience? | become a worker (jobgeber), 409 if already one |
| PUT 👷 | `/workers/me` | headline?, bio?, years_experience?, is_available? | updated fields |
| PUT 👷 | `/workers/me/categories` | `{category_ids:[...]}` | replaces the trades (all or nothing) |
| PUT 👷 | `/workers/me/areas` | `{neighborhood_ids:[...]}` | replaces where the worker takes jobs |
| GET 👷 | `/workers/me/feed` | – | **For You**: open problem cards + `score` (trade 60 + area 30 + available 10) |
| GET 👷 | `/workers/me/offers` | – | my offers |
| GET 👷 | `/workers/me/jobs` | – | my assigned jobs incl. phone + address |
| GET 👷 | `/workers/me/saved-problems` | – | bookmarked problem cards |
| POST / DELETE 👷 | `/workers/me/saved-problems/<id>` | – | 201 / 200 |

## Problems
A **problem card** (lists, feed, saved) = `problem_id, title, budget, urgency, status, created_at, category_id, category, neighborhood_id, neighborhood, offer_count, cover_photo`.

| Method | Endpoint | Body / Params | Returns |
|---|---|---|---|
| GET | `/problems` | ?status (default open), ?q, ?category, ?neighborhood, ?urgency, ?page, ?per_page | problem cards (search is logged) |
| GET | `/problems/<id>` | – | full detail + photos; `contact_phone` and `address` only for the owner and the assigned worker (view is logged) |
| GET 🔒 | `/problems/mine` | – | my problem cards |
| POST 🔒✉ | `/problems` | **category_id, neighborhood_id, title, description, contact_phone**, address?, budget?, urgency?, preferred_date? | 201 `{problem_id}` |
| POST 🔒✉ | `/problems/<id>/photos` | multipart `photos` (several) | 201 saved paths |
| PUT 🔒 | `/problems/<id>` | any of the fields above (owner, only while open) | updated fields |
| DELETE 🔒 | `/problems/<id>` | – | cancels (never deletes) |
| GET 🔒 | `/problems/<id>/offers` | – | offers with worker rating, jobs, response time (owner) |
| POST 👷✉ | `/problems/<id>/offers` | price, message? | 201 `{offer_id}` — `sp_make_offer` |
| PUT 🔒 | `/problems/<id>/start` | – | assigned → in_progress |
| PUT 🔒 | `/problems/<id>/complete` | – | → completed — `sp_complete_problem` |
| POST 🔒 | `/problems/<id>/review` | rating 1–5, text? | 201 — `sp_leave_review`; the review is analyzed right away (see Review analysis) |

## Offers
| Method | Endpoint | Returns |
|---|---|---|
| PUT 🔒 | `/offers/<id>/accept` | assigns the worker, rejects the other offers (owner) |
| PUT 👷 | `/offers/<id>/withdraw` | pending → withdrawn (own offer) |

## Messages & notifications
| Method | Endpoint | Body | Returns |
|---|---|---|---|
| GET 🔒 | `/messages/conversations` | – | one row per partner, last message, unread |
| GET 🔒 | `/messages/<user_id>` | – | thread; marks incoming messages **and** the `message` notifications from this user as read |
| POST 🔒✉ | `/messages/<user_id>` | content, problem_id? | 201 `{message_id}` |
| GET 🔒 | `/notifications` | ?unread=1 | last 50: `notification_id, type, message, message_localized, is_read, created_at, message_id, sender_id, sender_first_name, sender_last_name, sender_avatar_path, chat_url` — `chat_url` = `/chat/<sender_id>` for `message` notifications, else null. Types: offer, job, message, review, job_match, system, follow |
| PUT 🔒 | `/notifications/read` | ids? (none = all) | – |

## Plans, subscription & e-mail (Ziel 24)
No active premium = **basic**. Premium starts `pending` and becomes `active` after payment
(until Paysera is connected: an admin activates it). Cancelling keeps premium until `ends_at`.
A request that is canceled while still `pending` was never paid and never counts as premium.

| Method | Endpoint | Body | Returns |
|---|---|---|---|
| GET | `/plans` | – | `[{plan_id, code, name, name_localized, description, description_localized, price_lek, billing_period}]` |
| GET 🔒 | `/users/me/subscription` | – | `{plan, subscription, pending}` — `subscription` = what gives premium now (null on basic), `pending` = waiting for payment |
| POST 🔒✉ | `/users/me/subscription` | plan (`premium` \| `basic`) | premium → 201 pending (200 if one is already pending, 409 if already premium) · basic = cancel |
| DELETE 🔒 | `/users/me/subscription` | – | cancel (pending dropped, active stays until `ends_at`) |
| GET 🔒 | `/users/me/email-preferences` | – | `{newsletter, notify_messages, notify_offers, notify_jobs, notify_reviews, notify_follows, newsletter_changed_at, updated_at}` — newsletter is off by default |
| PUT 🔒 | `/users/me/email-preferences` | any of the booleans above | the new preferences (400 if a value is not true/false) |
| POST | `/email/unsubscribe` | token, all? | no login, token from the mail link · `all:false` = only newsletter, `all:true` = every optional mail |
| GET 🛡 | `/admin/subscriptions` | ?status=pending\|active\|canceled\|expired | list with user + plan |
| PUT 🛡 | `/admin/subscriptions/<id>/activate` | payment_reference? | pending → active for one billing period |
| GET 🛡 | `/admin/newsletter/subscribers` | – | `[{user_id, email, first_name, last_name, unsubscribe_token}]` (opted in, active, verified) |

**Mails sent today:** only the confirmation mail and the password-reset mail. They are
transactional, so they are always sent and ignore these settings. No newsletter or
notification mail is sent yet.

**Sending mails** (backend, `subscriptions.py`): check `can_email(user_id, kind)` first
(`kind` = `newsletter` or a notification type), and put `unsubscribe_url(token)` into every
mail. The frontend page `/unsubscribe?token=…` must call `POST /email/unsubscribe`
(never unsubscribe on GET — mail scanners open links by themselves).

## Chatbot
| Method | Endpoint | Body | Returns |
|---|---|---|---|
| POST 🔒 | `/chat` | message, conversation_id? | `{reply, extracted, conversation_id}` — every question + answer is saved in `ai_conversations` / `ai_messages`; send the `conversation_id` back to continue |

## Review analysis
Albanian model (`backend/ml/`, version 2.0). It finds which of the 10 categories a review
talks about: `price_fair` / `overpriced`, `punctual` / `late`, `high_quality` / `poor_quality`,
`fast_response` / `slow_response`, `friendly` / `rude`. The `sentiment` follows from them
(only positive → positive, only negative → negative, both → mixed; none found → from the
stars: 4–5 positive, 1–2 negative, 3 neutral). Every new review is analyzed automatically;
German reviews are analyzed through their Albanian translation when there is one.
Reviews flagged as fake are left out of strengths, weaknesses and statistics.

Result: `{sentiment, sentiment_confidence, categories: [{category, polarity, score}], model_version}`

| Method | Endpoint | Body | Returns |
|---|---|---|---|
| POST 🔒 | `/analysis/preview` | text, rating? | analysis of any text, nothing saved |
| GET | `/analysis/workers/<id>` | – | `{sentiment, strengths, weaknesses}` |
| GET 🔒 | `/analysis/reviews/<id>` | – | stored analysis of one review |
| POST 🛡 | `/analysis/reviews/<id>` | – | analyze + save one review again |
| POST 🛡 | `/analysis/run` | – | `{analyzed}` — every review without a result or with a result from an older model version |

## Posts (Jobgeber dashboard, Ziel 11)
Short public posts of a jobgeber ("Beiträge"). Each post:
`post_id, user_id, author, title, caption, hashtags, image_path, created_at, updated_at`.

| Method | Endpoint | Body | Returns |
|---|---|---|---|
| GET | `/posts` | `?user_id=` `?page=` `?per_page=` (max 50) | newest first · posts of blocked users are hidden |
| GET 🔒 | `/posts/mine` | – | my posts, newest first |
| POST 🔒✉ | `/posts` | multipart: title (max 100), caption? (max 600), hashtags?, file `image`? — or JSON without image | 201 `{post_id, image_path}` · only jobgeber accounts (403) · hashtags `"bau, #shkoder"` → `"#bau #shkoder"` |
| PUT 🔒✉ | `/posts/<id>` | same fields + `remove_image`? | `{updated, image_path}` · title, caption, hashtags are replaced · new `image` replaces the photo, `remove_image=true` removes it · not the owner 403, missing 404 |
| DELETE 🔒 | `/posts/<id>` | – | `{deleted}` · post and photo are gone · not the owner 403, missing 404 |

## Homepage content (CMS)
Admin page `/admin/inhalte`. Only the hero is editable: `home_hero_title1`, `home_hero_title2`,
`home_hero_description1`, `home_hero_description2` (lang `de`/`en`/`sq`, same names as in Paraglide)
and `hero_image` (lang `all`). No row = the frontend shows the normal Paraglide text.

| Method | Endpoint | Body | Returns |
|---|---|---|---|
| GET | `/content?lang=de` | – | `{key: value}` for that language + the `lang='all'` rows · empty table `{}` · unknown lang 400 `{"error": "Unknown lang"}` |
| PUT 🛡 | `/content/<key>` | lang, value | `{key, lang, value}` · insert or replace · value 1–1000 chars · `hero_image` only `https://…` or `/images/creative-work.jpg` |
| DELETE 🛡 | `/content/<key>?lang=de` | – | `{deleted, lang}` → normal text again |
| POST 🛡 | `/content/upload` | multipart `photo` (png/jpg/jpeg/webp, max 8 MB) | 201 `{url: "/uploads/content/…"}` · writes nothing to `site_content` (frontend then calls the PUT) |

## Admin
| Method | Endpoint | Returns |
|---|---|---|
| GET 🛡 | `/admin/stats` | `total_users, active_jobs, total_offers, reported_content` + category_demand, neighborhood_demand, top_searches, registration_growth, jobs_per_month, top_problems, top_workers, `review_sentiment` `{analyzed_reviews, positive, negative, mixed, neutral}`, `review_categories` `[{category, polarity, total_mentions, avg_score}]` |
| GET 🛡 | `/admin/stats/jobs-per-month` | `[{month, posted, completed, cancelled}]` |
| POST 🛡 | `/admin/reviews/detect-fakes` | runs `sp_detect_fake_reviews`, returns flagged reviews |
| PUT 🛡 | `/admin/users/<id>/deactivate` · `/activate` | – |

## System
| GET | `/health` | `{status:"ok"}` · GET `/docs` = this documentation as a clickable page |
|---|---|---|
