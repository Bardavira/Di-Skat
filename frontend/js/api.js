import { CONFIG } from './config.js';
const BASE_URL = CONFIG.API_BASE_URL;

function getToken() {
  return sessionStorage.getItem('thisSkatToken');
}

function buildHeaders(includeContentType = true) {
  const headers = {};
  if (includeContentType) {
    headers['Content-Type'] = 'application/json';
  }
  const token = getToken();
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
}

async function handleResponse(res) {
  if (res.ok) {
    return res.json();
  }
  const err = await res.json().catch(() => ({ detail: res.statusText }));
  throw new Error(err.detail ?? 'Request failed');
}

export async function get(path) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: buildHeaders(false),
  });
  return handleResponse(res);
}

export async function post(path, body) {
  const res = await fetch(`${BASE_URL}${path}`, {
    method: 'POST',
    headers: buildHeaders(true),
    body: JSON.stringify(body),
  });
  return handleResponse(res);
}

export async function postForm(path, formData) {
  const res = await fetch(`${BASE_URL}${path}`, {
    method: 'POST',
    headers: buildHeaders(false),
    body: formData,
  });
  return handleResponse(res);
}
