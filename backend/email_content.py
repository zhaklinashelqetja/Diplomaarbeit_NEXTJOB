COMMON = {
    "de": {
        "greeting": "Hallo {first_name},",
        "closing": "Viele Grüße",
        "team_label": "Dein NextJob-Team",
        "automatic_notice": "Diese E-Mail wurde automatisch erstellt. Bitte antworte nicht darauf.",
        "settings_label": "E-Mail-Einstellungen",
        "unsubscribe_label": "E-Mails abbestellen",
    },
    "sq": {
        "greeting": "Përshëndetje {first_name},",
        "closing": "Me përshëndetje",
        "team_label": "Ekipi i NextJob",
        "automatic_notice": "Ky email është dërguar automatikisht. Ju lutemi, mos iu përgjigjni.",
        "settings_label": "Cilësimet e emailit",
        "unsubscribe_label": "Çregjistrohu",
    },
    "en": {
        "greeting": "Hello {first_name},",
        "closing": "Best regards",
        "team_label": "Your NextJob team",
        "automatic_notice": "This email was sent automatically. Please do not reply.",
        "settings_label": "Email preferences",
        "unsubscribe_label": "Unsubscribe",
    },
}

EVENTS = {
    "new_offer": {
        "de": (
            "Du hast ein neues Angebot!",
            "Du hast ein neues Angebot für deinen Auftrag erhalten.",
            "Angebot ansehen",
        ),
        "sq": (
            "Ke një ofertë të re!",
            "Ke marrë një ofertë të re për punën tënde.",
            "Shiko ofertën",
        ),
        "en": (
            "You have a new offer!",
            "You have received a new offer for your job.",
            "View offer",
        ),
    },
    "offer_accepted": {
        "de": (
            "Dein Angebot wurde angenommen!",
            "Ein Auftraggeber hat dein Angebot angenommen.",
            "Auftrag ansehen",
        ),
        "sq": (
            "Oferta jote është pranuar!",
            "Një punëdhënës ka pranuar ofertën tënde.",
            "Shiko punën",
        ),
        "en": (
            "Your offer has been accepted!",
            "An employer has accepted your offer.",
            "View job",
        ),
    },
    "offer_rejected": {
        "de": (
            "Dein Angebotsstatus wurde aktualisiert",
            "Dein Angebot wurde leider nicht angenommen.",
            "Angebote ansehen",
        ),
        "sq": (
            "Statusi i ofertës është përditësuar",
            "Fatkeqësisht, oferta jote nuk është pranuar.",
            "Shiko ofertat",
        ),
        "en": (
            "Your offer status has changed",
            "Unfortunately, your offer was not accepted.",
            "View offers",
        ),
    },
    "job_match": {
        "de": (
            "Ein neuer Auftrag passt zu dir!",
            "Auf NextJob gibt es einen neuen Auftrag, der zu deinem Profil passt.",
            "Auftrag entdecken",
        ),
        "sq": (
            "Një punë e re të përshtatet!",
            "Në NextJob ka një punë të re që përputhet me profilin tënd.",
            "Zbulo punën",
        ),
        "en": (
            "A new job matches your profile!",
            "There is a new job on NextJob that matches your profile.",
            "Discover job",
        ),
    },
    "job_update": {
        "de": (
            "Dein Auftrag wurde aktualisiert",
            "Es gibt Neuigkeiten zu deinem Auftrag auf NextJob.",
            "Details ansehen",
        ),
        "sq": (
            "Puna jote është përditësuar",
            "Ka të reja rreth punës tënde në NextJob.",
            "Shiko detajet",
        ),
        "en": (
            "Your job has been updated",
            "There is an update regarding your job on NextJob.",
            "View details",
        ),
    },
    "unread_messages": {
        "de": (
            "Du hast ungelesene Nachrichten",
            "In deinem NextJob-Postfach warten ungelesene Nachrichten auf dich.",
            "Nachrichten lesen",
        ),
        "sq": (
            "Ke mesazhe të palexuara",
            "Në NextJob ke mesazhe që ende nuk i ke lexuar.",
            "Lexo mesazhet",
        ),
        "en": (
            "You have unread messages",
            "You have unread messages waiting for you on NextJob.",
            "Read messages",
        ),
    },
}


def get_email_content(event, language, first_name):
    if language not in COMMON:
        language = "de"

    title, message, action_label = EVENTS[event][language]

    content = dict(COMMON[language])
    content["greeting"] = content["greeting"].format(
        first_name=first_name
    )

    return {
        **content,
        "language": language,
        "title": title,
        "message": message,
        "action_label": action_label,
    }
