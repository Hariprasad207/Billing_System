const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export class ApiError extends Error {
    constructor(message, status, detail) {
        super(message);
        this.name = 'ApiError';
        this.status = status;
        this.detail = detail;
    }
}

export async function apiRequest(
    endpoint,
    {
        method = 'GET',
        body,
        token,
        headers = {},
    } = {}
) {
    const requestHeaders = {
        ...headers,
    };

    if (body !== undefined) {
        requestHeaders['Content-Type'] = 'application/json';
    }

    if (token) {
        requestHeaders.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method,
        headers: requestHeaders,
        body: body !== undefined ? JSON.stringify(body) : undefined,
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {
        const detail = data?.detail;

        let message = 'Something went wrong.';

        if (typeof detail === 'string') {
            message = detail;
        } else if (Array.isArray(detail)) {
            message = detail
                .map((error) => error.msg ?? 'Invalid input')
                .join(', ');
        }

        throw new ApiError(message, response.status, detail);
    }

    return data;
}