import { post } from './api.js';

document.addEventListener('DOMContentLoaded', () => {
  if (sessionStorage.getItem('thisSkatToken')) {
    const infoEl = document.getElementById('info');
    infoEl.textContent = 'Already signed in. Redirecting…';
    infoEl.style.display = 'block';
    setTimeout(() => { window.location.href = 'import.html'; }, 1500);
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
