import { post } from './api.js';

document.addEventListener('DOMContentLoaded', () => {
  if (sessionStorage.getItem('thisSkatToken')) {
    window.location.href = 'dashboard.html';
    return;
  }

  const form    = document.getElementById('login-form');
  const errorEl = document.getElementById('error');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    errorEl.style.display = 'none';

    const email    = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;

    try {
      const resp = await post('/auth/login', { email, password });
      sessionStorage.setItem('thisSkatToken', resp.access_token);
      sessionStorage.setItem('thisSkatUser',  resp.user.email);
      window.location.href = 'import.html';
    } catch (err) {
      errorEl.textContent   = err.message;
      errorEl.style.display = 'block';
    }
  });
});

export function logout() {
  sessionStorage.removeItem('thisSkatToken');
  sessionStorage.removeItem('thisSkatUser');
  window.location.href = 'index.html';
}

export function requireAuth() {
  if (!sessionStorage.getItem('thisSkatToken')) {
    window.location.href = 'index.html';
  }
}
