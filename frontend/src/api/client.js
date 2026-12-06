import axios from 'axios';

/*
 *
 * - Axios is a popular library for making HTTP requests (better than native fetch for many use cases).
 * - axios.create() creates an "instance" with default settings (like a base URL), saving us from 
 *   typing '/api' on every single request.
 */
const rawApiUrl = import.meta.env.VITE_API_URL?.replace(/\/+$/, '');
const baseURL = rawApiUrl ? `${rawApiUrl}/api` : '/api';

const client = axios.create({ baseURL });

export function getWebSocketUrl() {
  const explicitWsUrl = import.meta.env.VITE_WS_URL?.replace(/\/+$/, '');
  if (explicitWsUrl) return explicitWsUrl;

  if (rawApiUrl) {
    const wsOrigin = rawApiUrl.replace(/^http/i, 'ws');
    return `${wsOrigin}/ws/live`;
  }

  const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${wsProtocol}//${window.location.host}/ws/live`;
}

export function parseUtcDate(dateStr) {
  if (!dateStr) return null;
  if (typeof dateStr !== 'string') return new Date(dateStr);
  const hasTimezone = /(?:Z|[+-]\d{2}:\d{2})$/i.test(dateStr);
  return new Date(hasTimezone ? dateStr : `${dateStr}Z`);
}

/*Usually used to configure Axios.
 *
 * - Interceptors are like middleware for your HTTP requests.
 * - This request interceptor runs BEFORE every request leaves the browser.
 * - It's the perfect place to automatically attach an Authorization (JWT) token if the user is logged in,
 *   ensuring we never forget to send credentials.
 */
client.interceptors.request.use(config => {
  const token = sessionStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export default client;
