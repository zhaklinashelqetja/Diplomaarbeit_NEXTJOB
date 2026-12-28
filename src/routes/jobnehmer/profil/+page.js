import { API_URL } from '$lib/api.js';
import * as m from '$lib/paraglide/messages.js';
import { browser } from '$app/environment';

export async function load({ fetch }) {
    if (!browser) {
        return { user: null, error: null };
    }

    const token = localStorage.getItem('token');

    if (!token) {
        return {
            user: null,
            error: m.profile_login_required()
        };
    }

    try {
        const response = await fetch(`${API_URL}/api/auth/me`, {
            headers: {
                Authorization: `Bearer ${token}`
            }
        });

        if (!response.ok) {
            return {
                user: null,
                error:
                    response.status === 401
                        ? m.session_expired()
                        : m.profile_load_failed()
            };
        }

        const userData = await response.json();

        return {
            user: userData.user ?? userData,
            error: null
        };
    } catch (error) {
        console.error('Profil konnte nicht geladen werden:', error);

        return {
            user: null,
            error: m.common_server_error()
        };
    }
}