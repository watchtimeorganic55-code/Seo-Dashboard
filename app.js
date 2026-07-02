const AGENTS = JSON.parse(document.getElementById('agentsData').textContent);
const AGENT_KEYS = Object.keys(AGENTS);

let currentSiteId = null;

const siteGrid = document.getElementById('siteGrid');
const emptyState = document.getElementById('emptyState');

async function loadSites() {
  const res = await fetch('/api/sites');
  const sites = await res.json();
  renderSiteGrid(sites);
}

function renderSiteGrid(sites) {
  if (sites.length === 0) {
    siteGrid.hidden = true;
    emptyState.hidden = false;
    return;
  }
  siteGrid.hidden = false;
  emptyState.hidden = true;

  siteGrid.innerHTML = sites.map(s => `
    <div class="site-card" data-id="${s.id}">
      <div class="site-card-top">
        <div>
          <p class="site-name">${escapeHtml(s.name)}</p>
          <p class="site-url">${escapeHtml(s.url.replace(/^https?:\/\//, ''))}</p>
        </div>
        <div class="site-status-dot"></div>
      </div>
      <p class="site-niche">${escapeHtml(s.niche || 'No niche set')}</p>
      <div class="site-meta">
        <span>${s.run_count} agent runs</span>
        <span>${s.last_run ? timeAgo(s.last_run) : 'Not run yet'}</span>
      </div>
    </div>
  `).join('');

  siteGrid.querySelectorAll('.site-card').forEach(card => {
    card.addEventListener('click', () => openSiteDetail(card.dataset.id));
  });
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str || '';
  return div.innerHTML;
}

function timeAgo(iso) {
  const diff = (Date.now() - new Date(iso).getTime()) / 1000;
  if (diff < 60) return 'just now';
  if (diff < 3600) return Math.floor(diff / 60) + 'm ago';
  if (diff < 86400) return Math.floor(diff / 3600) + 'h ago';
  return Math.floor(diff / 86400) + 'd ago';
}

// ---------- Add Site Modal ----------
const addSiteModal = document.getElementById('addSiteModal');
document.getElementById('openAddSite').onclick = () => addSiteModal.hidden = false;
document.getElementById('emptyAddSite').onclick = () => addSiteModal.hidden = false;
document.getElementById('cancelAddSite').onclick = () => addSiteModal.hidden = true;

document.getElementById('submitAddSite').onclick = async () => {
  const name = document.getElementById('f_name').value.trim();
  const url = document.getElementById('f_url').value.trim();
  const niche = document.getElementById('f_niche').value.trim();
  const keywords = document.getElementById('f_keywords').value.trim();

  if (!name || !url) {
    alert('Name and URL zaroori hain');
    return;
  }

  const res = await fetch('/api/sites', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, url, niche, keywords }),
  });

  if (res.ok) {
    addSiteModal.hidden = true;
    ['f_name', 'f_url', 'f_niche', 'f_keywords'].forEach(id => document.getElementById(id).value = '');
    loadSites();
  } else {
    const err = await res.json();
    alert(err.error || 'Something went wrong');
  }
};

// ---------- Site Detail Modal ----------
const siteDetailModal = document.getElementById('siteDetailModal');
const agentGrid = document.getElementById('agentGrid');
const resultPanel = document.getElementById('resultPanel');

document.getElementById('closeDetail').onclick = () => {
  siteDetailModal.hidden = true;
  resultPanel.hidden = true;
  loadSites();
};
document.getElementById('closeResult').onclick = () => resultPanel.hidden = true;

async function openSiteDetail(siteId) {
  currentSiteId = siteId;
  const res = await fetch(`/api/sites/${siteId}`);
  const site = await res.json();

  document.getElementById('dd_name').textContent = site.name;
  document.getElementById('dd_niche').textContent = site.niche || 'No niche set';
  const link = document.getElementById('dd_url');
  link.textContent = site.url;
  link.href = site.url;

  agentGrid.innerHTML = AGENT_KEYS.map((key, i) => {
    const meta = AGENTS[key];
    const run = site.runs[key];
    const statusText = run
      ? (run.status === 'error' ? 'Failed — retry' : `Last run ${timeAgo(run.created_at)}`)
      : 'Not run yet';
    return `
      <div class="agent-tile ${run && run.status === 'error' ? 'error' : ''}" data-agent="${key}">
        <span class="agent-num">0${i + 1}</span>
        <p class="agent-label">${meta.label}</p>
        <p class="agent-desc">${meta.desc}</p>
        <p class="agent-tile-status">${statusText}</p>
      </div>
    `;
  }).join('');

  agentGrid.querySelectorAll('.agent-tile').forEach(tile => {
    tile.addEventListener('click', () => runAgent(tile.dataset.agent, tile));
  });

  resultPanel.hidden = true;
  siteDetailModal.hidden = false;
}

async function runAgent(agentKey, tileEl) {
  tileEl.classList.add('running');
  tileEl.classList.remove('error');
  const statusEl = tileEl.querySelector('.agent-tile-status');
  const prevText = statusEl.textContent;
  statusEl.textContent = 'Running…';

  try {
    const res = await fetch(`/api/sites/${currentSiteId}/run/${agentKey}`, { method: 'POST' });
    const data = await res.json();

    tileEl.classList.remove('running');
    if (data.status === 'error') {
      tileEl.classList.add('error');
      statusEl.textContent = 'Failed — retry';
    } else {
      statusEl.textContent = 'Just now';
    }

    document.getElementById('resultTitle').textContent = AGENTS[agentKey].label;
    document.getElementById('resultBody').textContent = data.result;
    resultPanel.hidden = false;
  } catch (e) {
    tileEl.classList.remove('running');
    tileEl.classList.add('error');
    statusEl.textContent = 'Failed — retry';
  }
}

loadSites();
