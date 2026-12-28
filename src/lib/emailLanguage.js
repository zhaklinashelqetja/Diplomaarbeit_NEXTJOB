import { API_URL } from '$lib/api.js';

export async function saveEmailLanguage(locale) {
    if (typeof localStorage === 'undefined') return false;
    if (!['de', 'sq', 'en'].includes(locale)) return false;

    const token = localStorage.getItem('token');
    if (!token) return false;

    try {
        const response = await fetch(
            `${API_URL}/api/users/me/email-preferences`,
            {
                method: 'PUT',
                headers: {
                    Authorization: `Bearer ${token}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    preferred_language: locale
                })
            }
        );

        return response.ok;
    } catch {
        return false;
    }
}
