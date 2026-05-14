import { post } from './api.js';
import { requireAuth } from './auth.js';

requireAuth();

const navEmail         = document.getElementById('nav-email');
const signOut          = document.getElementById('sign-out');
const dropZone         = document.getElementById('drop-zone');
const fileInput        = document.getElementById('file');
const previewContainer = document.getElementById('preview-container');
const previewBody      = document.getElementById('preview-body');
const submitBtn        = document.getElementById('submit-btn');
const statusArea       = document.getElementById('status-area');

navEmail.textContent = sessionStorage.getItem('thisSkatUser') ?? '';

signOut.addEventListener('click', e => {
  e.preventDefault();
  sessionStorage.removeItem('thisSkatToken');
  sessionStorage.removeItem('thisSkatUser');
  window.location.href = 'index.html';
});

let pendingGames = [];

function renderPreview(games) {
  previewBody.innerHTML = '';
  games.forEach(g => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${g.game_id}</td>
      <td>${g.players?.[g.declarer] ?? g.declarer}</td>
      <td>${(g.game?.type ?? '?').toUpperCase()}</td>
      <td>${g.result?.won ? 'Yes' : 'No'}</td>
    `;
    previewBody.appendChild(tr);
  });
  previewContainer.classList.remove('d-none');
  submitBtn.disabled = games.length === 0;
}

function parseFiles(files) {
  const readers = Array.from(files).map(file =>
    new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = e => {
        try {
          const data = JSON.parse(e.target.result);
          resolve(Array.isArray(data) ? data : [data]);
        } catch {
          reject(new Error(`${file.name}: invalid JSON`));
        }
      };
      reader.onerror = () => reject(new Error(`${file.name}: read error`));
      reader.readAsText(file);
    })
  );

  Promise.allSettled(readers).then(results => {
    const games = [];
    const errs  = [];
    results.forEach(r => {
      if (r.status === 'fulfilled') games.push(...r.value);
      else errs.push(r.reason.message);
    });
    pendingGames = games;
    renderPreview(games);
    statusArea.innerHTML = errs.map(e => `<p class="status-error">${e}</p>`).join('');
  });
}

fileInput.addEventListener('change', () => parseFiles(fileInput.files));

dropZone.addEventListener('click',     () => fileInput.click());
dropZone.addEventListener('dragover',  e => { e.preventDefault(); dropZone.classList.add('drag-over'); });
dropZone.addEventListener('dragleave', ()  => dropZone.classList.remove('drag-over'));
dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('drag-over');
  parseFiles(e.dataTransfer.files);
});

document.getElementById('browse-btn').addEventListener('click', () => fileInput.click());

submitBtn.addEventListener('click', async () => {
  submitBtn.disabled = true;
  statusArea.innerHTML = '';
  try {
    const resp   = await post('/games', pendingGames);
    const loaded = resp.loaded.length;
    const errors = resp.errors;
    let html = `<p class="status-success">Loaded ${loaded} game${loaded !== 1 ? 's' : ''}.</p>`;
    if (errors.length) {
      html += errors.map(e => `<p class="status-error">Game ${e.index}: ${e.message}</p>`).join('');
    }
    statusArea.innerHTML = html;
    if (loaded > 0) {
      setTimeout(() => { window.location.href = 'dashboard.html'; }, 1500);
    } else {
      submitBtn.disabled = false;
    }
  } catch (err) {
    statusArea.innerHTML = `<p class="status-error">${err.message}</p>`;
    submitBtn.disabled = false;
  }
});
