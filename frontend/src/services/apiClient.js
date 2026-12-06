import axios from 'axios';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

function getCookie(name) {
  const prefix = `${name}=`;
  const parts = document.cookie ? document.cookie.split('; ') : [];
  for (const part of parts) {
    if (part.startsWith(prefix)) {
      return decodeURIComponent(part.slice(prefix.length));
    }
  }
  return null;
}

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use(
  (config) => {
    const method = (config.method || 'get').toLowerCase();
    if (['post', 'put', 'patch', 'delete'].includes(method)) {
      const csrfToken =
        getCookie('skillswap_csrf') ||
        (typeof sessionStorage !== 'undefined' ? sessionStorage.getItem('skillswap_csrf_token') : null);
      if (csrfToken) {
        config.headers['X-CSRF-Token'] = csrfToken;
      }
    }
    return config;
  },
  (error) => Promise.reject(error)
);

apiClient.interceptors.response.use(
  (response) => {
    const csrfHeader = response.headers?.['x-csrf-token'];
    if (csrfHeader && typeof sessionStorage !== 'undefined') {
      sessionStorage.setItem('skillswap_csrf_token', csrfHeader);
    }
    if (response.config?.url?.includes('/auth/logout') && typeof sessionStorage !== 'undefined') {
      sessionStorage.removeItem('skillswap_csrf_token');
    }
    return response;
  },
  (error) => {
    const apiError = error.response?.data?.error;
    const detailMessage = Array.isArray(apiError?.details) && apiError.details.length > 0
      ? apiError.details[0]?.msg
      : null;

    const normalizedError = new Error(
      detailMessage || apiError?.message || error.message || 'An unexpected network error occurred.'
    );
    normalizedError.code = apiError?.code || 'NETWORK_ERROR';
    normalizedError.status = error.response?.status || 0;
    normalizedError.details = apiError?.details || null;
    return Promise.reject(normalizedError);
  }
);

export default apiClient;
