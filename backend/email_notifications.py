"""NextJob - localized notification email preparation."""

import os

from flask import current_app, render_template

from email_content import get_email_content
from db import fetch_one
from mailer import send_mail
from subscriptions import (
    can_email,
    get_email_preferences,
    unsubscribe_url,
)


EVENT_KINDS = {
    "new_offer": "offer",
    "offer_accepted": "offer",
    "offer_rejected": "offer",
    "job_match": "job_match",
    "job_update": "job",
    "unread_messages": "message",
}


def prepare_notification_email(
    user_id,
    event,
    language,
    first_name,
    action_path,
):
    """Prepare an optional email without sending it."""

    if event not in EVENT_KINDS:
        raise ValueError("Unsupported email event")

    if (
        not action_path.startswith("/")
        or action_path.startswith("//")
        or chr(92) in action_path
        or any(ord(c) < 32 for c in action_path)
    ):
        raise ValueError("Invalid action path")

    if not can_email(user_id, EVENT_KINDS[event]):
        return None

    preferences = get_email_preferences(user_id)

    frontend_url = current_app.config[
        "FRONTEND_URL"
    ].rstrip("/")

    content = get_email_content(
        event,
        language,
        first_name,
    )

    context = {
        **content,
        "frontend_url": frontend_url,
        "action_url": frontend_url + action_path,
        "unsubscribe_url": unsubscribe_url(
            preferences["unsubscribe_token"]
        ),
    }

    html = render_template(
        "emails/notification.html",
        **context,
    )

    plain_text = "\n\n".join([
        content["greeting"],
        content["message"],
        content["action_label"] + ": " + context["action_url"],
        content["closing"],
        content["team_label"],
        content["automatic_notice"],
        content["settings_label"] + ": "
        + frontend_url + "/einstellungen/benachrichtigungen",
        content["unsubscribe_label"] + ": "
        + context["unsubscribe_url"],
    ])

    return {
        "subject": content["title"],
        "body": plain_text,
        "html": html,
    }


def send_notification_email(user_id, event, action_path):
    """Prepare and queue an optional notification email."""

    if event not in EVENT_KINDS:
        raise ValueError("Unsupported email event")

    user = fetch_one(
        "SELECT email, first_name FROM users WHERE user_id=%s",
        (user_id,),
    )

    if not user:
        return False

    if not can_email(user_id, EVENT_KINDS[event]):
        return False

    preferences = get_email_preferences(user_id)

    language = preferences.get("preferred_language", "de")

    email = prepare_notification_email(
        user_id=user_id,
        event=event,
        language=language,
        first_name=user["first_name"],
        action_path=action_path,
    )

    if email is None:
        return False

    send_mail(
        user["email"],
        email["subject"],
        email["body"],
        html=email["html"],
    )

    return True


def notify_safely(user_id, event, action_path="/benachrichtigungen"):
    """Email failures must not interrupt successful job operations."""

    if os.getenv(
        "ENABLE_NOTIFICATION_EMAILS", "false"
    ).lower() != "true":
        return False

    if not user_id:
        return False

    try:
        return send_notification_email(
            user_id, event, action_path
        )
    except Exception:
        current_app.logger.exception(
            "Notification email failed: %s", event
        )
        return False
