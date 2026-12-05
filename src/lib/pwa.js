import { writable } from 'svelte/store';

export const installPrompt = writable(null);
export const isInstalled = writable(false);

export function initPWA() {
    if (typeof window === 'undefined') return;

    const media = window.matchMedia(
        '(display-mode: standalone)'
    );

    function updateStatus() {
        isInstalled.set(
            media.matches ||
            navigator.standalone === true
        );
    }

    function handlePrompt(event) {
        event.preventDefault();
        installPrompt.set(event);
    }

    function handleInstalled() {
        installPrompt.set(null);
        isInstalled.set(true);
    }

    updateStatus();

    window.addEventListener(
        'beforeinstallprompt',
        handlePrompt
    );

    window.addEventListener(
        'appinstalled',
        handleInstalled
    );

    media.addEventListener('change', updateStatus);

    return () => {
        window.removeEventListener(
            'beforeinstallprompt',
            handlePrompt
        );

        window.removeEventListener(
            'appinstalled',
            handleInstalled
        );

        media.removeEventListener(
            'change',
            updateStatus
        );
    };
}
