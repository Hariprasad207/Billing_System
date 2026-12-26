import { apiRequest } from './client';

export function login(username, password) {
    return apiRequest('/auth/login', {
        method: 'POST',
        body: { username, password },
    });
}

export function getCurrentUser(accessToken) {
    return apiRequest('/auth/me', {
        token: accessToken,
    });
}

export function refreshSession(refreshToken) {
    return apiRequest('/auth/refresh', {
        method: 'POST',
        body: { refresh_token: refreshToken },
    });
}

export function logout(refreshToken) {
    return apiRequest('/auth/logout', {
        method: 'POST',
        body: { refresh_token: refreshToken },
    });
}