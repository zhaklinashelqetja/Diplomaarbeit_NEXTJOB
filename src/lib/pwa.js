import { writable } from 'svelte/store';
import { API_URL } from '$lib/api.js';

export const installPrompt = writable(null);
export const isInstalled = writable(false);
export const isOnline = writable(true);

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

    let connectionController = null;
    let disposed = false;

    async function updateConnection() {
        connectionController?.abort();

        if (!navigator.onLine) {
            isOnline.set(false);
            return;
        }

        const controller = new AbortController();
        connectionController = controller;

        const timeout = setTimeout(
            () => controller.abort(),
            5000
        );

        try {
            const url = new URL('/api/plans', API_URL);
            url.searchParams.set('_check', Date.now());

            const response = await fetch(url, {
                cache: 'no-store',
                credentials: 'omit',
                signal: controller.signal
            });

            if (!disposed && connectionController === controller) {
                isOnline.set(response.ok);
            }
        } catch {
            if (!disposed && connectionController === controller) {
                isOnline.set(false);
            }
        } finally {
            clearTimeout(timeout);
        }
    }

    const connectionInterval = setInterval(() => {
        if (!document.hidden) {
            updateConnection();
        }
    }, 15000);

    function handleVisibility() {
        if (!document.hidden) {
            updateConnection();
        }
    }

    document.addEventListener(
        'visibilitychange',
        handleVisibility
    );

    updateConnection();
    updateStatus();

    window.addEventListener('online', updateConnection);
    window.addEventListener('offline', updateConnection);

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
        disposed = true;
        connectionController?.abort();
        clearInterval(connectionInterval);

        document.removeEventListener(
            'visibilitychange',
            handleVisibility
        );

        window.removeEventListener('online', updateConnection);
        window.removeEventListener('offline', updateConnection);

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
