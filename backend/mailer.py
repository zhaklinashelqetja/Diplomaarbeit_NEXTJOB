"""Outgoing mail (verification + password reset).

Sending is done on a background thread so registration does not block
for the 1-3 seconds an SMTP round trip takes. If SMTP is not configured
the mail body is written to the log instead, so development works
without credentials.
"""
import smtplib
import ssl
from email.message import EmailMessage
from threading import Thread

from flask import current_app
from translations import get_locale


def _send(app, to, subject, body, html=None):
    with app.app_context():
        cfg = app.config
        if not cfg.get("SMTP_USER"):
            app.logger.warning(
                "SMTP not configured - mail to %s NOT sent:\n%s", to, body)
            return
        msg = EmailMessage()
        msg["From"] = cfg["MAIL_FROM"]
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)

        if html is not None:
            msg.add_alternative(html, subtype="html")
        try:
            with smtplib.SMTP(cfg["SMTP_HOST"], cfg["SMTP_PORT"],
                              timeout=15) as s:
                s.starttls(context=ssl.create_default_context())
                s.login(cfg["SMTP_USER"], cfg["SMTP_PASSWORD"])
                s.send_message(msg)
            app.logger.info("Mail sent to %s (%s)", to, subject)
        except Exception as e:                      # never break the request
            app.logger.error("Mail to %s failed: %s", to, e)


def send_mail(to, subject, body, html=None):
    """Fire and forget. Failures are logged, never returned to the client
    (otherwise the response would leak whether an address exists)."""
    app = current_app._get_current_object()
    Thread(target=_send, args=(app, to, subject, body, html), daemon=True).start()


def send_verification(to, first_name, token):
    link = f"{current_app.config['FRONTEND_URL']}/verify-email?token={token}"
    subject, greeting, instruction, validity, notice = {
        "de": (
            "Bestätige dein NextJob-Konto",
            "Hallo {name},",
            "Bestätige deine E-Mail-Adresse, damit du Aufträge veröffentlichen und Angebote abgeben kannst:",
            "Der Link ist 24 Stunden gültig.",
            "Falls du dich nicht bei NextJob registriert hast, kannst du diese E-Mail ignorieren.",
        ),
        "sq": (
            "Konfirmo llogarinë tënde në NextJob",
            "Përshëndetje {name},",
            "Konfirmo adresën tënde të emailit që të publikosh punë dhe të bësh oferta:",
            "Lidhja është e vlefshme për 24 orë.",
            "Nëse nuk je regjistruar në NextJob, mund ta shpërfillësh këtë email.",
        ),
        "en": (
            "Confirm your NextJob account",
            "Hi {name},",
            "Confirm your email address to start posting jobs and making offers:",
            "The link is valid for 24 hours.",
            "If you did not sign up for NextJob, ignore this mail.",
        ),
    }[get_locale()]
    body = "\n\n".join([
        greeting.format(name=first_name), instruction, link, validity, notice,
    ])
    send_mail(to, subject, body + "\n")


def send_password_reset(to, first_name, token):
    link = f"{current_app.config['FRONTEND_URL']}/reset-password?token={token}"
    subject, greeting, instruction, validity, notice = {
        "de": (
            "Setze dein NextJob-Passwort zurück",
            "Hallo {name},",
            "Für dein NextJob-Konto wurde ein neues Passwort angefordert. Hier kannst du es festlegen:",
            "Der Link ist eine Stunde gültig und kann nur einmal verwendet werden.",
            "Falls du das nicht angefordert hast, musst du nichts tun. Dein bisheriges Passwort bleibt gültig.",
        ),
        "sq": (
            "Rivendos fjalëkalimin tënd në NextJob",
            "Përshëndetje {name},",
            "Është kërkuar rivendosja e fjalëkalimit tënd në NextJob. Vendos një fjalëkalim të ri këtu:",
            "Lidhja është e vlefshme për një orë dhe mund të përdoret vetëm një herë.",
            "Nëse nuk e ke kërkuar ti, nuk ke nevojë të bësh asgjë. Fjalëkalimi aktual mbetet i vlefshëm.",
        ),
        "en": (
            "Reset your NextJob password",
            "Hi {name},",
            "Someone asked to reset your password. Set a new one here:",
            "The link is valid for 1 hour and can only be used once.",
            "If this was not you, no action is needed - your current password still works.",
        ),
    }[get_locale()]
    body = "\n\n".join([
        greeting.format(name=first_name), instruction, link, validity, notice,
    ])
    send_mail(to, subject, body + "\n")
