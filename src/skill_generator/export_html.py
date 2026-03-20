from __future__ import annotations

import json
from pathlib import Path

from skill_generator.schema import BuildingBlockResult

_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dreyfus Skill Matrix</title>
<style>
  :root {
    --bg: #f7f8fa;
    --surface: #ffffff;
    --border: #e2e5ea;
    --text: #1a1d23;
    --text-secondary: #5a6070;
    --accent: #2563eb;
    --accent-light: #eff4ff;
    --accent-hover: #1d4ed8;
    --marker: #059669;
    --marker-bg: #ecfdf5;
    --failure: #dc2626;
    --failure-bg: #fef2f2;
    --diagnostic: #7c3aed;
    --diagnostic-bg: #f5f3ff;
    --coaching: #0891b2;
    --coaching-bg: #ecfeff;
    --sidebar-w: 320px;
    --radius: 10px;
    --shadow: 0 1px 3px rgba(0,0,0,.06), 0 1px 2px rgba(0,0,0,.04);
    --shadow-lg: 0 4px 12px rgba(0,0,0,.08);
  }
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, sans-serif;
    background: var(--bg); color: var(--text);
    display: flex; height: 100vh; overflow: hidden;
    font-size: 14.5px; line-height: 1.55;
  }

  /* ---- sidebar ---- */
  .sidebar {
    width: var(--sidebar-w); min-width: var(--sidebar-w);
    background: var(--surface); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; overflow: hidden;
  }
  .sidebar-header {
    padding: 24px 20px 16px; border-bottom: 1px solid var(--border);
  }
  .sidebar-header h1 {
    font-size: 17px; font-weight: 700; letter-spacing: -.02em;
  }
  .sidebar-header p { font-size: 12.5px; color: var(--text-secondary); margin-top: 4px; }
  .sidebar-search {
    padding: 12px 16px;
  }
  .sidebar-search input {
    width: 100%; padding: 8px 12px; border: 1px solid var(--border);
    border-radius: 8px; font-size: 13px; outline: none; transition: border .15s;
  }
  .sidebar-search input:focus { border-color: var(--accent); }
  .sidebar-list {
    flex: 1; overflow-y: auto; padding: 4px 0 20px;
  }
  .comp-group { margin-top: 4px; }
  .comp-label {
    display: flex; align-items: center; gap: 6px;
    padding: 10px 20px; font-size: 11.5px; font-weight: 700;
    text-transform: uppercase; letter-spacing: .06em;
    color: var(--text-secondary); cursor: pointer; user-select: none;
  }
  .comp-label .arrow { transition: transform .2s; font-size: 10px; }
  .comp-label.collapsed .arrow { transform: rotate(-90deg); }
  .comp-items { overflow: hidden; }
  .comp-items.hidden { display: none; }
  .bb-item {
    display: flex; align-items: baseline; gap: 8px;
    padding: 8px 20px 8px 28px; cursor: pointer;
    border-left: 3px solid transparent; transition: all .12s;
  }
  .bb-item:hover { background: var(--bg); }
  .bb-item.active {
    background: var(--accent-light); border-left-color: var(--accent);
    font-weight: 600;
  }
  .bb-id { font-size: 12px; color: var(--text-secondary); min-width: 30px; }
  .bb-name { font-size: 13.5px; }

  /* ---- main ---- */
  .main {
    flex: 1; overflow-y: auto; padding: 32px 40px 60px;
  }
  .block-header { margin-bottom: 28px; }
  .block-title { font-size: 26px; font-weight: 700; letter-spacing: -.03em; }
  .block-meta {
    display: flex; flex-wrap: wrap; gap: 8px 20px;
    margin-top: 10px; font-size: 13px; color: var(--text-secondary);
  }
  .block-meta span { display: flex; align-items: center; gap: 5px; }
  .block-meta .label { font-weight: 600; color: var(--text); }
  .block-desc {
    margin-top: 14px; font-size: 14.5px; line-height: 1.65;
    color: var(--text-secondary); max-width: 740px;
    white-space: pre-line;
  }

  /* ---- tabs ---- */
  .level-tabs {
    display: flex; gap: 4px; border-bottom: 2px solid var(--border);
    margin-bottom: 24px; position: sticky; top: 0;
    background: var(--bg); z-index: 10; padding-top: 2px;
  }
  .level-tab {
    padding: 10px 18px; font-size: 13.5px; font-weight: 600;
    cursor: pointer; border-bottom: 2.5px solid transparent;
    color: var(--text-secondary); transition: all .15s;
    margin-bottom: -2px; border-radius: 6px 6px 0 0;
    white-space: nowrap;
  }
  .level-tab:hover { color: var(--text); background: var(--surface); }
  .level-tab.active {
    color: var(--accent); border-bottom-color: var(--accent);
    background: var(--surface);
  }

  /* ---- cards ---- */
  .stage-content { display: none; }
  .stage-content.active { display: block; }
  .cards {
    display: grid; grid-template-columns: 1fr 1fr; gap: 16px;
    max-width: 960px;
  }
  .card {
    background: var(--surface); border-radius: var(--radius);
    border: 1px solid var(--border); padding: 20px;
    box-shadow: var(--shadow); transition: box-shadow .15s;
  }
  .card:hover { box-shadow: var(--shadow-lg); }
  .card-title {
    font-size: 12px; font-weight: 700; text-transform: uppercase;
    letter-spacing: .05em; margin-bottom: 12px;
    display: flex; align-items: center; gap: 7px;
  }
  .card-title .dot {
    width: 8px; height: 8px; border-radius: 50%;
  }
  .card.markers .dot { background: var(--marker); }
  .card.markers .card-title { color: var(--marker); }
  .card.markers { border-top: 3px solid var(--marker); background: var(--marker-bg); }

  .card.failures .dot { background: var(--failure); }
  .card.failures .card-title { color: var(--failure); }
  .card.failures { border-top: 3px solid var(--failure); background: var(--failure-bg); }

  .card.diagnostic .dot { background: var(--diagnostic); }
  .card.diagnostic .card-title { color: var(--diagnostic); }
  .card.diagnostic { border-top: 3px solid var(--diagnostic); background: var(--diagnostic-bg); }

  .card.coaching .dot { background: var(--coaching); }
  .card.coaching .card-title { color: var(--coaching); }
  .card.coaching { border-top: 3px solid var(--coaching); background: var(--coaching-bg); }

  .card ul { list-style: none; }
  .card li {
    padding: 6px 0; font-size: 13.5px; line-height: 1.55;
    border-bottom: 1px solid rgba(0,0,0,.04);
  }
  .card li:last-child { border-bottom: none; }
  .card li::before {
    content: ''; display: inline-block;
    width: 5px; height: 5px; border-radius: 50%;
    margin-right: 10px; vertical-align: middle;
    opacity: .5;
  }
  .card.markers li::before { background: var(--marker); }
  .card.failures li::before { background: var(--failure); }
  .card.diagnostic li::before { background: var(--diagnostic); }
  .card.coaching li::before { background: var(--coaching); }

  /* ---- placeholder ---- */
  .placeholder {
    display: flex; align-items: center; justify-content: center;
    height: 100%; color: var(--text-secondary); font-size: 15px;
  }

  /* ---- responsive ---- */
  @media (max-width: 1100px) {
    .cards { grid-template-columns: 1fr; }
  }
  @media (max-width: 800px) {
    .sidebar { width: 100%; min-width: 0; position: fixed; z-index: 100;
      height: 100vh; transform: translateX(-100%); transition: transform .2s; }
    .sidebar.open { transform: translateX(0); }
    .main { padding: 20px; }
    .menu-toggle { display: block !important; }
  }
  .menu-toggle {
    display: none; position: fixed; top: 12px; left: 12px; z-index: 200;
    background: var(--accent); color: #fff; border: none; border-radius: 8px;
    width: 38px; height: 38px; font-size: 20px; cursor: pointer;
  }
</style>
</head>
<body>

<button class="menu-toggle" onclick="document.querySelector('.sidebar').classList.toggle('open')">&#9776;</button>

<nav class="sidebar">
  <div class="sidebar-header">
    <h1>Dreyfus Skill Matrix</h1>
    <p>LDM Building Blocks &times; 5 Proficiency Levels</p>
  </div>
  <div class="sidebar-search">
    <input type="text" id="search" placeholder="Search building blocks..." autocomplete="off">
  </div>
  <div class="sidebar-list" id="sidebarList"></div>
</nav>

<main class="main" id="mainContent">
  <div class="placeholder">Select a building block from the sidebar</div>
</main>

<script>
const DATA = %%DATA%%;

const COMP_NAMES = {
  "1": "Problem Solving",
  "2": "Communication",
  "3": "Building Relationships & Counseling Clients",
};

function groupByCompetency(blocks) {
  const groups = {};
  blocks.forEach(b => {
    const comp = b.id.split('.')[0];
    if (!groups[comp]) groups[comp] = [];
    groups[comp].push(b);
  });
  return groups;
}

function buildSidebar() {
  const list = document.getElementById('sidebarList');
  const groups = groupByCompetency(DATA);
  list.innerHTML = '';
  Object.keys(groups).sort((a,b) => +a - +b).forEach(comp => {
    const grp = document.createElement('div');
    grp.className = 'comp-group';
    const label = document.createElement('div');
    label.className = 'comp-label';
    label.innerHTML = `<span class="arrow">&#9660;</span> ${COMP_NAMES[comp] || 'Competency ' + comp}`;
    label.onclick = () => {
      label.classList.toggle('collapsed');
      items.classList.toggle('hidden');
    };
    grp.appendChild(label);
    const items = document.createElement('div');
    items.className = 'comp-items';
    groups[comp].forEach(b => {
      const item = document.createElement('div');
      item.className = 'bb-item';
      item.dataset.id = b.id;
      item.innerHTML = `<span class="bb-id">${b.id}</span><span class="bb-name">${esc(b.building_block)}</span>`;
      item.onclick = () => selectBlock(b.id);
      items.appendChild(item);
    });
    grp.appendChild(items);
    list.appendChild(grp);
  });
}

function esc(s) { const d = document.createElement('div'); d.textContent = s; return d.innerHTML; }

function selectBlock(id) {
  document.querySelectorAll('.bb-item').forEach(el => {
    el.classList.toggle('active', el.dataset.id === id);
  });
  const block = DATA.find(b => b.id === id);
  if (!block) return;
  renderBlock(block);
  document.querySelector('.sidebar').classList.remove('open');
}

function renderBlock(b) {
  const main = document.getElementById('mainContent');
  main.innerHTML = '';

  const header = document.createElement('div');
  header.className = 'block-header';
  header.innerHTML = `
    <div class="block-title">${esc(b.id)} &mdash; ${esc(b.building_block)}</div>
    <div class="block-meta">
      <span><span class="label">LDM Skill</span> ${esc(b.ldm_skill)}</span>
      ${b.ldm_sub_skill ? `<span><span class="label">LDM Sub-Skill</span> ${esc(b.ldm_sub_skill)}</span>` : ''}
      ${b.alternative_ldm_skill ? `<span><span class="label">Alt. LDM Skill</span> ${esc(b.alternative_ldm_skill)}</span>` : ''}
      <span><span class="label">Cognitive Mechanisms</span> ${esc(b.main_cognitive_mechanisms)}</span>
    </div>
    <div class="block-desc">${esc(b.description)}</div>
  `;
  main.appendChild(header);

  const tabs = document.createElement('div');
  tabs.className = 'level-tabs';
  b.stages.forEach((s, i) => {
    const tab = document.createElement('div');
    tab.className = 'level-tab' + (i === 0 ? ' active' : '');
    tab.textContent = `${s.level}. ${s.level_name}`;
    tab.onclick = () => activateTab(i);
    tabs.appendChild(tab);
  });
  main.appendChild(tabs);

  b.stages.forEach((s, i) => {
    const content = document.createElement('div');
    content.className = 'stage-content' + (i === 0 ? ' active' : '');
    content.dataset.idx = i;
    content.innerHTML = `<div class="cards">
      ${card('markers', 'Markers of Proficiency', s.markers)}
      ${card('failures', 'Common Failure Modes', s.failure_modes)}
      ${card('diagnostic', 'Diagnostic Questions', s.diagnostic_questions)}
      ${card('coaching', 'Coaching Questions', s.coaching_questions)}
    </div>`;
    main.appendChild(content);
  });
}

function card(cls, title, items) {
  return `<div class="card ${cls}">
    <div class="card-title"><span class="dot"></span>${title}</div>
    <ul>${items.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
  </div>`;
}

function activateTab(idx) {
  document.querySelectorAll('.level-tab').forEach((t, i) => t.classList.toggle('active', i === idx));
  document.querySelectorAll('.stage-content').forEach(c => c.classList.toggle('active', +c.dataset.idx === idx));
}

document.getElementById('search').addEventListener('input', function() {
  const q = this.value.toLowerCase();
  document.querySelectorAll('.bb-item').forEach(el => {
    const txt = el.textContent.toLowerCase();
    el.style.display = (!q || txt.includes(q)) ? '' : 'none';
  });
  document.querySelectorAll('.comp-group').forEach(grp => {
    const visible = grp.querySelectorAll('.bb-item:not([style*="display: none"])').length;
    grp.style.display = visible ? '' : 'none';
  });
});

buildSidebar();
</script>
</body>
</html>"""


def write_html(results: list[BuildingBlockResult], path: Path) -> None:
    data = [r.model_dump() for r in results]
    html = _TEMPLATE.replace("%%DATA%%", json.dumps(data, ensure_ascii=False))
    path.write_text(html, encoding="utf-8")
