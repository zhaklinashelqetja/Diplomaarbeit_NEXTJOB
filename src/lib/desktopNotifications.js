import { writable } from 'svelte/store';

export const desktopEnabled = writable(false);
export const notificationPermission = writable('unsupported');

function storageKey(userId) {
    return `nextjob-desktop-notifications-${userId}`;
}

export function notificationsSupported() {
    return typeof window !== 'undefined' &&
        'Notification' in window &&
        window.isSecureContext;
}

export function loadDesktopSettings(userId) {
    if (!notificationsSupported()) {
        notificationPermission.set('unsupported');
        desktopEnabled.set(false);
        return;
    }

    notificationPermission.set(Notification.permission);

    desktopEnabled.set(
        Notification.permission === 'granted' &&
        localStorage.getItem(storageKey(userId)) === 'true'
    );
}

export async function enableDesktopNotifications(userId) {
    if (!notificationsSupported() || !userId) {
        return false;
    }

    try {
        const permission = await Notification.requestPermission();

        notificationPermission.set(permission);

        const enabled = permission === 'granted';

        localStorage.setItem(
            storageKey(userId),
            String(enabled)
        );

        desktopEnabled.set(enabled);

        return enabled;
    } catch {
        return false;
    }
}

export function disableDesktopNotifications(userId) {
    localStorage.setItem(storageKey(userId), 'false');
    desktopEnabled.set(false);
}

export function showDesktopNotification(
    userId,
    title,
    body,
    tag,
    onClick
) {
    if (
        !notificationsSupported() ||
        Notification.permission !== 'granted' ||
        localStorage.getItem(storageKey(userId)) !== 'true'
    ) {
        return false;
    }

    try {
        const notification = new Notification(title, {
            body,
            icon: '/images/nextjob-icon-192.png',
            tag
        });

        notification.onclick = () => {
            window.focus();
            notification.close();
            onClick?.();
        };

        return true;
    } catch (error) {
        console.error('Desktop notification failed:', error);
        return false;
    }
}
