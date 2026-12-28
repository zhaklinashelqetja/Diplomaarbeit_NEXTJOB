"""NextJob - localized notification email preparation."""

from flask import current_app, render_template

from email_content import get_email_content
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

    plain_text = "\\n\\n".join([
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
