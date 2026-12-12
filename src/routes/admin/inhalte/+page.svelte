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

