
import { apiRequest } from './client';

export function getUsers(accessToken) {
    return apiRequest('/users', {
        token: accessToken,
    });
}

export function getUser(accessToken, userId) {
    return apiRequest(`/users/${userId}`, {
        token: accessToken,
    });
}

export function createManager(accessToken, managerData) {
    return apiRequest('/users', {
        method: 'POST',
        token: accessToken,
        body: managerData,
    });
}

export function updateUser(accessToken, userId, fullName) {
    return apiRequest(`/users/${userId}`, {
        method: 'PATCH',
        token: accessToken,
        body: { full_name: fullName },
    });
}

export function updateUserStatus(accessToken, userId, isActive) {
    return apiRequest(`/users/${userId}/status`, {
        method: 'PATCH',
        token: accessToken,
        body: { is_active: isActive },
    });
}

export function resetUserPassword(accessToken, userId, newPassword) {
    return apiRequest(`/users/${userId}/reset-password`, {
        method: 'POST',
        token: accessToken,
        body: { new_password: newPassword },
    });
}
