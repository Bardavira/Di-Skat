import { post } from './api.js';

const form      = document.getElementById('register-form');
const emailEl   = document.getElementById('email');
const passEl    = document.getElementById('password');
const confirmEl = document.getElementById('confirm');
const errorEl   = document.getElementById('register-error');

function showError(msg) {
    errorEl.textContent = msg;
    errorEl.style.display = 'block';
}

function clearError() {
    errorEl.textContent = '';
    errorEl.style.display = 'none';
}

form.addEventListener('submit', async (e) => {
    e.preventDefault();
    clearError();

    const email    = emailEl.value.trim();
    const password = passEl.value;
    const confirm  = confirmEl.value;

    if (password !== confirm) {
        showError('Passwords do not match.');
        return;
    }
    if (password.length < 6) {
        showError('Password must be at least 6 characters.');
        return;
    }

    try {
        const data = await post('/auth/register', { email, password });
        sessionStorage.setItem('thisSkatToken', data.access_token);
        sessionStorage.setItem('thisSkatUser',  data.user.email);
        window.location.href = 'import.html';
    } catch (err) {
        const msg = err.message || '';
        if (msg.includes('409') || msg.toLowerCase().includes('already registered')) {
            showError('An account with this email already exists. Try signing in.');
        } else if (msg.includes('422')) {
            showError('Please check your email and password format.');
        } else {
            showError(msg || 'Registration failed. Please try again.');
        }
    }
});
