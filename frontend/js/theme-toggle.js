const STORAGE_KEY = 'thisSkatTheme';

export function getCurrentTheme() {
    return localStorage.getItem(STORAGE_KEY) || 'light';
}

export function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    const btn = document.getElementById('theme-toggle');
    if (btn) btn.textContent = theme === 'dark' ? '☀' : '☽';
}

export function toggleTheme() {
    const next = getCurrentTheme() === 'dark' ? 'light' : 'dark';
    localStorage.setItem(STORAGE_KEY, next);
    applyTheme(next);
}

// Self-init: apply stored theme and wire the toggle button
applyTheme(getCurrentTheme());
document.getElementById('theme-toggle')?.addEventListener('click', toggleTheme);
