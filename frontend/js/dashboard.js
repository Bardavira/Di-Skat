import { get } from './api.js';
import { requireAuth } from './auth.js';
import { COLORS } from './theme.js';

requireAuth();

document.getElementById('nav-email').textContent = sessionStorage.getItem('thisSkatUser') ?? '';
document.getElementById('sign-out').addEventListener('click', e => {
  e.preventDefault();
  sessionStorage.removeItem('thisSkatToken');
  sessionStorage.removeItem('thisSkatUser');
  window.location.href = 'index.html';
});

const TYPE_LABELS = { c: 'Clubs', s: 'Spades', h: 'Hearts', d: 'Diamonds', g: 'Grand', n: 'Null' };
const plotConfig = { responsive: true, displayModeBar: false };
const plotLayout = title => ({
  title: { text: title, font: { family: 'Inter', size: 13, color: COLORS.primary } },
  margin: { t: 36, b: 40, l: 50, r: 16 },
  paper_bgcolor: 'transparent',
  plot_bgcolor: 'transparent',
  font: { family: 'Inter', color: COLORS.primary },
});

let activeFilter = 'all';

async function loadDashboard(filter) {
  const data = await get(`/analytics/dashboard?filter=${filter}`);

  document.getElementById('stat-total').textContent = data.total_games;
  document.getElementById('stat-winrate').textContent =
    data.total_games ? `${(data.overall_win_rate * 100).toFixed(1)}%` : '—';
  document.getElementById('stat-points').textContent =
    data.avg_points > 0 ? data.avg_points.toFixed(1) : '—';

  const empty = data.total_games === 0;
  document.getElementById('empty-state').classList.toggle('d-none', !empty);
  document.getElementById('charts-area').style.visibility = empty ? 'hidden' : 'visible';
  if (empty) return;

  const trend = data.win_rate_trend;
  Plotly.react('chart-trend', [{
    x: trend.map(p => p.date),
    y: trend.map(p => p.win_rate),
    type: 'scatter',
    mode: 'lines+markers',
    line: { color: COLORS.success, width: 2 },
    marker: { color: COLORS.success, size: 5 },
    hovertemplate: '%{x}: %{y:.1%}<extra></extra>',
  }], {
    ...plotLayout('Win Rate Over Time'),
    yaxis: { tickformat: '.0%', range: [0, 1] },
  }, plotConfig);

  const bySuit = data.win_rate_by_trump;
  const suitKeys = Object.keys(bySuit);
  Plotly.react('chart-suit', [{
    x: suitKeys.map(k => TYPE_LABELS[k] ?? k),
    y: suitKeys.map(k => bySuit[k]),
    type: 'bar',
    marker: { color: COLORS.success },
    hovertemplate: '%{x}: %{y:.1%}<extra></extra>',
  }], {
    ...plotLayout('Win Rate by Trump'),
    yaxis: { tickformat: '.0%', range: [0, 1] },
  }, plotConfig);

  const blunders = data.blunder_counts;
  const bKeys = Object.keys(blunders);
  Plotly.react('chart-blunders', [{
    y: bKeys.map(k => k.replace(/_/g, ' ')),
    x: bKeys.map(k => blunders[k]),
    type: 'bar',
    orientation: 'h',
    marker: { color: COLORS.alert },
    hovertemplate: '%{y}: %{x}<extra></extra>',
  }], {
    ...plotLayout('Blunder Counts'),
    xaxis: { dtick: 1 },
  }, plotConfig);
}

function showError(msg) {
  document.getElementById('error-msg').textContent = msg;
  document.getElementById('error-state').classList.remove('d-none');
}

document.getElementById('filter-bar').addEventListener('click', e => {
  const btn = e.target.closest('.filter-btn');
  if (!btn) return;
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  activeFilter = btn.dataset.filter;
  document.getElementById('error-state').classList.add('d-none');
  loadDashboard(activeFilter).catch(err => showError(err.message));
});

loadDashboard(activeFilter).catch(err => showError(err.message));
