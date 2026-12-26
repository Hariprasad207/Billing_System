import {
    useEffect,
    useState,
} from 'react';

import { AuthContext } from './AuthContextValue';

import {
    login as loginApi,
    getCurrentUser,
    refreshSession,
    logout as logoutApi,
} from '../api/authApi';

const ACCESS_TOKEN_KEY = 'access_token';
const REFRESH_TOKEN_KEY = 'refresh_token';

let restorePromise = null;

function saveTokens(accessToken, refreshToken) {
    sessionStorage.setItem(ACCESS_TOKEN_KEY, accessToken);
    sessionStorage.setItem(REFRESH_TOKEN_KEY, refreshToken);
}

function clearTokens() {
    sessionStorage.removeItem(ACCESS_TOKEN_KEY);
    sessionStorage.removeItem(REFRESH_TOKEN_KEY);
}

async function restoreSession() {
    if (restorePromise) {
        return restorePromise;
    }

    restorePromise = (async () => {
        const accessToken = sessionStorage.getItem(ACCESS_TOKEN_KEY);
        const refreshToken = sessionStorage.getItem(REFRESH_TOKEN_KEY);

        if (!accessToken || !refreshToken) {
            clearTokens();
            return null;
        }

        try {
            const user = await getCurrentUser(accessToken);
            return { user, accessToken };
        } catch (error) {
            if (error.status !== 401) {
                throw error;
            }

            try {
                const tokens = await refreshSession(refreshToken);

                saveTokens(
                    tokens.access_token,
                    tokens.refresh_token
                );

                const user = await getCurrentUser(tokens.access_token);

                return {
                    user,
                    accessToken: tokens.access_token,
                };
            } catch (refreshError) {
                clearTokens();
                throw refreshError;
            }
        }
    })().finally(() => {
        restorePromise = null;
    });

    return restorePromise;
}

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [accessToken, setAccessToken] = useState(null);
    const [isLoading, setIsLoading] = useState(true);
    const [authError, setAuthError] = useState(null);

    useEffect(() => {
        let active = true;

        restoreSession()
            .then((session) => {
                if (active && session) {
                    setUser(session.user);
                    setAccessToken(session.accessToken);
                }
            })
            .catch((error) => {
                if (active) {
                    setAuthError(error.message);
                }
            })
            .finally(() => {
                if (active) {
                    setIsLoading(false);
                }
            });

        return () => {
            active = false;
        };
    }, []);

    async function login(username, password) {
        setAuthError(null);

        const response = await loginApi(username, password);

        saveTokens(
            response.access_token,
            response.refresh_token
        );

        setAccessToken(response.access_token);
        setUser(response.user);

        return response.user;
    }

    async function logout() {
        const refreshToken = sessionStorage.getItem(REFRESH_TOKEN_KEY);

        try {
            if (refreshToken) {
                await logoutApi(refreshToken);
            }
        } finally {
            clearTokens();
            setUser(null);
            setAccessToken(null);
            setAuthError(null);
        }
    }

    const value = {
        user,
        accessToken,
        isLoading,
        authError,
        isAuthenticated: Boolean(user),
        login,
        logout,
    };

    return (
        <AuthContext.Provider value={value}>
            {children}
        </AuthContext.Provider>
    );
}