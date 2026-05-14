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
