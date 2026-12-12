<script>
    import { beforeNavigate } from '$app/navigation';
    import { API_URL } from '$lib/api.js';
    import * as m from '$lib/paraglide/messages.js';

    let { data } = $props();

    const languages = [
        { code: 'de', label: 'Deutsch' },
        { code: 'en', label: 'English' },
        { code: 'sq', label: 'Shqip' }
    ];

    // Nur der Hero (oben auf der Startseite) ist bearbeitbar
    const fields = [
        { key: 'home_hero_title1', label: 'Titel Zeile 1' },
        { key: 'home_hero_title2', label: 'Titel Zeile 2' },
        { key: 'home_hero_description1', label: 'Text Zeile 1' },
        { key: 'home_hero_description2', label: 'Text Zeile 2' }
    ];

    // Das Hero-Foto gilt für alle Sprachen (lang = 'all')
    const imageFallback = '/images/creative-work.jpg';

    let lang = $state('de');
    let values = $state({ de: {}, en: {}, sq: {}, all: {} }); // was im Formular steht
    let saved = $state({ de: {}, en: {}, sq: {}, all: {} }); // was in der Datenbank steht
    let message = $state('');
    let busy = $state(false);
    let showUrl = $state(false);

    // Standardtext aus Paraglide (wenn noch nichts gespeichert ist)
    function defaultText(key, code) {
        return m[key]({}, { locale: code });
    }

    // Formular einmal beim Laden füllen
    // svelte-ignore state_referenced_locally
    const loaded = data.content ?? {};

    for (const l of languages) {
        for (const field of fields) {
            const value = loaded[l.code]?.[field.key] ?? defaultText(field.key, l.code);
            values[l.code][field.key] = value;
            saved[l.code][field.key] = value;
        }
    }
    values.all.hero_image = loaded.de?.hero_image ?? imageFallback;
    saved.all.hero_image = values.all.hero_image;

    // Felder der aktuellen Sprache, die noch nicht gespeichert sind
    const changed = $derived(fields.filter((f) => values[lang][f.key] !== saved[lang][f.key]));

    // Gibt es irgendwo (alle Sprachen) ungespeicherte Änderungen?
    const anyChanges = $derived(
        languages.some((l) => fields.some((f) => values[l.code][f.key] !== saved[l.code][f.key]))
    );

    // Warnung, wenn man die Seite mit ungespeicherten Änderungen verlässt
    beforeNavigate(({ type, cancel }) => {
        if (!anyChanges) return;
        if (type === 'leave') cancel(); // Browser zeigt seine eigene Warnung
        else if (!confirm('Ungespeicherte Änderungen verwerfen?')) cancel();
    });

    async function putContent(key, saveLang, value) {
        const response = await fetch(`${API_URL}/api/content/${key}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                Authorization: `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({ lang: saveLang, value })
        });
        if (!response.ok) throw new Error(`Fehler ${response.status}`);
    }

    // Alle geänderten Texte der aktuellen Sprache speichern
    async function saveTexts() {
        const empty = changed.find((f) => !values[lang][f.key].trim());
        if (empty) {
            message = `"${empty.label}" darf nicht leer sein.`;
            return;
        }

        busy = true;
        message = 'Speichert ...';
        try {
            for (const field of changed) {
                const value = values[lang][field.key].trim();
                await putContent(field.key, lang, value);
                saved[lang][field.key] = value;
            }
            message = 'Gespeichert. Die Startseite zeigt jetzt die neuen Texte.';
        } catch (error) {
            message = `Speichern fehlgeschlagen (${error.message}).`;
        }
        busy = false;
    }

