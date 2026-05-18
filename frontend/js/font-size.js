const STORAGE_KEY = 'thisSkatFontSize';
const SIZES = ['small', 'medium', 'large'];

export function getCurrentFontSize() {
    return localStorage.getItem(STORAGE_KEY) || 'small';
}

export function applyFontSize(size) {
    document.documentElement.setAttribute('data-font-size', size);
    const btn = document.getElementById('font-size-toggle');
    if (btn) {
        const px = size === 'large' ? 18 : size === 'medium' ? 16 : 14;
        btn.style.fontSize = px + 'px';
        btn.setAttribute('aria-label', `Adjust text size, current: ${size}`);
    }
}

export function cycleFontSize() {
    const next = SIZES[(SIZES.indexOf(getCurrentFontSize()) + 1) % SIZES.length];
    localStorage.setItem(STORAGE_KEY, next);
    applyFontSize(next);
}

// Self-init: apply stored size and wire the toggle button
applyFontSize(getCurrentFontSize());
document.getElementById('font-size-toggle')?.addEventListener('click', cycleFontSize);
