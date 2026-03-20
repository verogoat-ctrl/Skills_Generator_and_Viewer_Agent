from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from skill_generator.schema import BuildingBlockResult

_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Skills Intelligence Matrix and Progressions</title>
<style>
:root {
  --bg: #f5f6f8;
  --surface: #ffffff;
  --border: #e0e3e8;
  --text: #1a1d23;
  --text-sec: #5a6070;
  --text-dim: #8b90a0;
  --accent: #2563eb;
  --accent-light: #eff4ff;
  --accent-hover: #1d4ed8;
  --green: #059669; --green-bg: #ecfdf5; --green-border: #a7f3d0;
  --red: #dc2626;  --red-bg: #fef2f2;  --red-border: #fecaca;
  --purple: #7c3aed; --purple-bg: #f5f3ff; --purple-border: #ddd6fe;
  --teal: #0891b2; --teal-bg: #ecfeff; --teal-border: #a5f3fc;
  --radius: 12px;
  --shadow: 0 1px 3px rgba(0,0,0,.05);
  --shadow-md: 0 4px 12px rgba(0,0,0,.07);
  --shadow-lg: 0 8px 24px rgba(0,0,0,.10);
  --level-1: #dbeafe; --level-2: #d1fae5; --level-3: #fef3c7;
  --level-4: #fce7f3; --level-5: #ede9fe;
  --level-1-dark: #2563eb; --level-2-dark: #059669; --level-3-dark: #d97706;
  --level-4-dark: #db2777; --level-5-dark: #7c3aed;
}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0;}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Roboto,sans-serif;
  background:var(--bg);color:var(--text);line-height:1.55;font-size:15px;
  min-height:100vh;}

/* ---- layout shell ---- */
.shell{max-width:1100px;margin:0 auto;padding:32px 24px 80px;}

/* ---- breadcrumb ---- */
.breadcrumb{display:flex;align-items:center;gap:6px;font-size:13px;color:var(--text-dim);
  margin-bottom:24px;flex-wrap:wrap;}
.breadcrumb a{color:var(--accent);text-decoration:none;cursor:pointer;}
.breadcrumb a:hover{text-decoration:underline;}
.breadcrumb .sep{color:var(--border);}

/* ---- landing ---- */
.landing-title{text-align:center;font-size:28px;font-weight:800;letter-spacing:-.03em;
  margin-bottom:6px;}
.landing-sub{text-align:center;font-size:15px;color:var(--text-sec);margin-bottom:40px;
  max-width:560px;margin-left:auto;margin-right:auto;}
.comp-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px;}
.comp-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);
  padding:28px;cursor:pointer;transition:all .15s;box-shadow:var(--shadow);}
.comp-card:hover{box-shadow:var(--shadow-lg);transform:translateY(-2px);}
.comp-card h2{font-size:18px;font-weight:700;margin-bottom:4px;}
.comp-card .count{font-size:13px;color:var(--text-dim);margin-bottom:14px;}
.comp-card .sub-list{display:flex;flex-wrap:wrap;gap:6px;}
.comp-card .sub-pill{font-size:11.5px;padding:4px 10px;border-radius:20px;
  background:var(--accent-light);color:var(--accent);cursor:pointer;
  border:1px solid transparent;transition:all .12s;}
.comp-card .sub-pill:hover{border-color:var(--accent);background:var(--surface);}

/* ---- competency page ---- */
.comp-title{font-size:24px;font-weight:800;letter-spacing:-.02em;margin-bottom:20px;}
.comp-tabs{display:flex;gap:6px;margin-bottom:24px;flex-wrap:wrap;}
.comp-tab{padding:8px 20px;font-size:13px;font-weight:600;border:2px solid var(--border);
  border-radius:10px;cursor:pointer;background:var(--surface);color:var(--text-sec);
  transition:all .12s;}
.comp-tab:hover{border-color:var(--accent);color:var(--accent);}
.comp-tab.active{background:var(--accent);color:#fff;border-color:var(--accent);}
.filter-bar{margin-bottom:24px;display:flex;flex-direction:column;gap:10px;}
.filter-row{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;}
.filter-label{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;
  color:var(--text-dim);white-space:nowrap;min-width:70px;}
.filter-pill{font-size:12px;padding:5px 14px;border-radius:20px;border:1px solid var(--border);
  background:var(--surface);color:var(--text-sec);cursor:pointer;transition:all .12s;
  user-select:none;}
.filter-pill:hover{border-color:var(--accent);}
.filter-pill.active{background:var(--accent);color:#fff;border-color:var(--accent);}
.bb-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px;}
.bb-card{background:var(--surface);border:1px solid var(--border);border-radius:10px;
  padding:18px 20px;cursor:pointer;transition:all .12s;box-shadow:var(--shadow);}
.bb-card:hover{box-shadow:var(--shadow-md);border-color:var(--accent);}
.bb-card .bb-name{font-size:15px;font-weight:600;margin:4px 0 6px;}
.bb-card .bb-desc{font-size:13px;color:var(--text-sec);line-height:1.45;white-space:pre-line;}
.bb-card .pills{display:flex;flex-direction:column;gap:6px;margin-top:10px;}
.pill-row{display:flex;flex-direction:column;gap:4px;}
.pill-row-items{display:flex;align-items:center;gap:5px;flex-wrap:wrap;}
.pill-label{font-size:10px;font-weight:700;color:var(--text-dim);text-transform:uppercase;
  letter-spacing:.03em;}
.pill{font-size:11px;padding:3px 9px;border-radius:16px;background:#e0f2fe;
  color:#0369a1;border:1px solid #7dd3fc;cursor:pointer;transition:all .12s;}
.pill:hover{border-color:#0284c7;box-shadow:0 0 0 2px #e0f2fe;}
.pill.alt{background:#fef3c7;color:#92400e;border-color:#fde68a;}
.pill.alt:hover{border-color:#d97706;box-shadow:0 0 0 2px #fef3c7;}
.pill.mech{background:#eef2ff;color:#4338ca;border-color:#c7d2fe;}
.pill.mech:hover{border-color:#7c3aed;box-shadow:0 0 0 2px #ede9fe;}

/* ---- mech view ---- */
.mech-header{display:flex;align-items:center;gap:14px;margin-bottom:8px;flex-wrap:wrap;}
.mech-title{font-size:24px;font-weight:800;letter-spacing:-.03em;}
.mech-dismiss{display:inline-flex;align-items:center;gap:6px;padding:6px 14px;
  font-size:13px;font-weight:600;border-radius:20px;border:2px solid var(--border);
  background:var(--surface);color:var(--text-sec);cursor:pointer;transition:all .12s;}
.mech-dismiss:hover{border-color:var(--red);color:var(--red);background:var(--red-bg);}
.mech-dismiss .x{font-size:15px;line-height:1;}
.mech-count{font-size:14px;color:var(--text-sec);margin-bottom:28px;}
.section-label{font-size:18px;font-weight:700;margin-bottom:14px;padding-bottom:8px;
  border-bottom:2px solid var(--border);}

/* ---- block detail ---- */
.block-header{margin-bottom:24px;}
.block-title{font-size:24px;font-weight:800;letter-spacing:-.03em;}
.block-meta{display:flex;flex-direction:column;gap:8px;margin-top:10px;font-size:13px;
  color:var(--text-sec);}
.meta-row{display:flex;align-items:center;gap:6px;flex-wrap:wrap;}
.block-meta .lbl{font-weight:700;color:var(--text);margin-right:2px;}
.block-desc-text{margin-top:10px;font-size:14px;color:var(--text-sec);line-height:1.65;
  white-space:pre-line;max-width:720px;}

/* ---- progression timeline ---- */
.dim-picker{display:flex;gap:6px;margin-bottom:20px;flex-wrap:wrap;}
.dim-btn{padding:9px 18px;font-size:13px;font-weight:600;border:2px solid var(--border);
  border-radius:8px;cursor:pointer;background:var(--surface);color:var(--text-sec);
  transition:all .12s;}
.dim-btn:hover{border-color:var(--accent);}
.dim-btn.active.markers-btn{border-color:var(--green);background:var(--green-bg);color:var(--green);}
.dim-btn.active.failures-btn{border-color:var(--red);background:var(--red-bg);color:var(--red);}
.dim-btn.active.diagnostic-btn{border-color:var(--purple);background:var(--purple-bg);color:var(--purple);}
.dim-btn.active.coaching-btn{border-color:var(--teal);background:var(--teal-bg);color:var(--teal);}

.timeline{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;}
.tl-col{background:var(--surface);border:1px solid var(--border);border-radius:10px;
  overflow:hidden;box-shadow:var(--shadow);}
.tl-col-header{padding:12px 14px;font-size:12px;font-weight:700;text-align:center;
  text-transform:uppercase;letter-spacing:.04em;}
.tl-col[data-level="1"] .tl-col-header{background:var(--level-1);color:var(--level-1-dark);}
.tl-col[data-level="2"] .tl-col-header{background:var(--level-2);color:var(--level-2-dark);}
.tl-col[data-level="3"] .tl-col-header{background:var(--level-3);color:var(--level-3-dark);}
.tl-col[data-level="4"] .tl-col-header{background:var(--level-4);color:var(--level-4-dark);}
.tl-col[data-level="5"] .tl-col-header{background:var(--level-5);color:var(--level-5-dark);}
.tl-col-body{padding:14px;}
.tl-col-body ul{list-style:none;}
.tl-col-body li{padding:6px 0;font-size:13px;line-height:1.5;
  border-bottom:1px solid rgba(0,0,0,.04);}
.tl-col-body li:last-child{border-bottom:none;}
.tl-col-body li::before{content:'';display:inline-block;width:4px;height:4px;
  border-radius:50%;background:var(--text-dim);margin-right:8px;vertical-align:middle;
  opacity:.4;}

@media(max-width:800px){
  .timeline{grid-template-columns:1fr;gap:10px;}
  .comp-cards{grid-template-columns:1fr;}
  .bb-grid{grid-template-columns:1fr;}
}
</style>
</head>
<body>
<div class="shell" id="app"></div>
<script>
const DATA = %%DATA%%;
const COMP_MAP = {
  "1": "Problem Solving",
  "2": "Communication",
  "3": "Building Relationships & Counseling Clients"
};
const DIMS = [
  {key:'markers', label:'Markers of Proficiency', cls:'markers', btnCls:'markers-btn'},
  {key:'failure_modes', label:'Common Failure Modes', cls:'failures', btnCls:'failures-btn'},
  {key:'diagnostic_questions', label:'Diagnostic Questions', cls:'diagnostic', btnCls:'diagnostic-btn'},
  {key:'coaching_questions', label:'Coaching Questions', cls:'coaching', btnCls:'coaching-btn'},
];

function esc(s){const d=document.createElement('div');d.textContent=s;return d.innerHTML;}
function splitField(v,sep){return v?v.split(sep).map(s=>s.trim()).filter(Boolean):[];}
function jsQ(s){return s.replace(/\\/g,'\\\\').replace(/'/g,"\\'");}

function groupByComp(){
  const g={};
  DATA.forEach(b=>{const c=b.id.split('.')[0];if(!g[c])g[c]=[];g[c].push(b);});
  return g;
}

function uniqueSubSkills(blocks){
  const s=new Set();
  blocks.forEach(b=>splitField(b.ldm_sub_skill,';').forEach(v=>s.add(v)));
  return [...s].sort();
}
function uniqueMechs(blocks){
  const s=new Set();
  blocks.forEach(b=>splitField(b.main_cognitive_mechanisms,',').forEach(v=>s.add(v)));
  return [...s].sort();
}

const SKILL_TO_COMP=(()=>{
  const m={};DATA.forEach(b=>{if(b.ldm_skill)m[b.ldm_skill]=b.id.split('.')[0];});
  Object.entries(COMP_MAP).forEach(([k,v])=>m[v]=k);return m;
})();
function goToSkillComp(skill){
  const c=SKILL_TO_COMP[skill];if(c)navigate({page:'comp',comp:c});
}

let compFilters={skills:new Set(),subSkills:new Set()};
function clearFilters(){compFilters.skills.clear();compFilters.subSkills.clear();}
function toggleFilter(type,val){
  const s=compFilters[type];if(s.has(val))s.delete(val);else s.add(val);render();
}
function navWithFilter(comp,sub){
  clearFilters();if(sub)compFilters.subSkills.add(sub);
  navigate({page:'comp',comp:comp});
}

let state={page:'landing',comp:null,block:null,dim:'markers'};
let prevState=null;

function navigate(newState){
  if(newState.page&&newState.page!==state.page) prevState={...state};
  if(newState.comp&&newState.comp!==state.comp) clearFilters();
  Object.assign(state,newState);
  render();
  window.scrollTo({top:0,behavior:'smooth'});
}
function goBack(){
  if(prevState){state={...prevState};prevState=null;render();window.scrollTo({top:0,behavior:'smooth'});}
  else navigate({page:'landing'});
}

function render(){
  const app=document.getElementById('app');
  if(state.page==='landing') renderLanding(app);
  else if(state.page==='comp') renderComp(app);
  else if(state.page==='block') renderBlock(app);
  else if(state.page==='mechView') renderMechView(app);
}

function breadcrumb(items){
  return `<nav class="breadcrumb">${items.map((it,i)=>{
    if(i<items.length-1) return `<a onclick="${it.action}">${esc(it.label)}</a><span class="sep">›</span>`;
    return `<span>${esc(it.label)}</span>`;
  }).join('')}</nav>`;
}

function renderLanding(app){
  const groups=groupByComp();
  let html=`
    <div class="landing-title">Skills Intelligence Matrix and Progressions</div>
    <div class="landing-sub" style="font-size:13px;color:var(--text-dim)">Last Updated: %%DATE%%</div>
    <div class="comp-cards">`;
  Object.keys(groups).sort((a,b)=>+a-+b).forEach(c=>{
    const blocks=groups[c];
    const subs=uniqueSubSkills(blocks);
    html+=`<div class="comp-card" onclick="navigate({page:'comp',comp:'${c}'})">
      <h2>${esc(COMP_MAP[c]||'Competency '+c)}</h2>
      <div class="count">${blocks.length} building blocks</div>
      <div class="pill-label" style="margin-bottom:6px">Sub-Skills</div>
      <div class="sub-list">`;
    subs.forEach(name=>{
      html+=`<span class="sub-pill" onclick="event.stopPropagation();navWithFilter('${c}','${jsQ(name)}')">${esc(name)}</span>`;
    });
    html+=`</div></div>`;
  });
  html+=`</div>`;
  app.innerHTML=html;
}

function renderComp(app){
  const groups=groupByComp();
  const blocks=groups[state.comp]||[];
  const compName=COMP_MAP[state.comp]||'Competency '+state.comp;
  const allSkills=[...new Set(blocks.map(b=>b.ldm_skill).filter(Boolean))].sort();
  const allSubs=uniqueSubSkills(blocks);

  let html=breadcrumb([
    {label:'Home',action:"navigate({page:'landing'})"},
    {label:compName},
  ]);

  html+=`<div class="comp-tabs">`;
  Object.keys(COMP_MAP).sort((a,b)=>+a-+b).forEach(c=>{
    html+=`<button class="comp-tab ${c===state.comp?'active':''}"
      onclick="navigate({page:'comp',comp:'${c}'})">${esc(COMP_MAP[c])}</button>`;
  });
  html+=`</div>`;

  html+=`<div class="comp-title">${esc(compName)}</div>`;

  html+=`<div class="filter-bar">`;
  if(allSkills.length>1){
    html+=`<div class="filter-row"><span class="filter-label">LDM Skill</span>`;
    allSkills.forEach(s=>{
      html+=`<span class="filter-pill ${compFilters.skills.has(s)?'active':''}"
        onclick="toggleFilter('skills','${jsQ(s)}')">${esc(s)}</span>`;
    });
    html+=`</div>`;
  }
  if(allSubs.length>1){
    html+=`<div class="filter-row"><span class="filter-label">Sub-Skill</span>`;
    allSubs.forEach(s=>{
      html+=`<span class="filter-pill ${compFilters.subSkills.has(s)?'active':''}"
        onclick="toggleFilter('subSkills','${jsQ(s)}')">${esc(s)}</span>`;
    });
    html+=`</div>`;
  }
  html+=`</div>`;

  const filtered=blocks.filter(b=>{
    if(compFilters.skills.size&&!compFilters.skills.has(b.ldm_skill)) return false;
    if(compFilters.subSkills.size){
      const bs=splitField(b.ldm_sub_skill,';');
      if(!bs.some(s=>compFilters.subSkills.has(s))) return false;
    }
    return true;
  });

  html+=`<div class="bb-grid">`;
  filtered.forEach(b=>{
    const desc=(b.description||'').replace(/\n/g,' ');
    html+=`<div class="bb-card" onclick="navigate({page:'block',comp:'${state.comp}',block:'${b.id}',dim:'markers'})">
      <div class="bb-name">${esc(b.building_block)}</div>
      <div class="bb-desc">${esc(desc)}</div>
      <div class="pills">
        ${splitField(b.ldm_sub_skill,';').length?`<div class="pill-row"><span class="pill-label">Sub-Skill</span><div class="pill-row-items">${splitField(b.ldm_sub_skill,';').map(s=>`<span class="pill" onclick="event.stopPropagation();toggleFilter('subSkills','${jsQ(s)}')">${esc(s)}</span>`).join('')}</div></div>`:''}
        ${splitField(b.alternative_ldm_skill,';').length?`<div class="pill-row"><span class="pill-label">See also</span><div class="pill-row-items">${splitField(b.alternative_ldm_skill,';').map(s=>`<span class="pill alt" onclick="event.stopPropagation();goToSkillComp('${jsQ(s)}')">${esc(s)}</span>`).join('')}</div></div>`:''}
        ${splitField(b.main_cognitive_mechanisms,',').length?`<div class="pill-row"><span class="pill-label">Mechanisms</span><div class="pill-row-items">${splitField(b.main_cognitive_mechanisms,',').map(s=>`<span class="pill mech" onclick="event.stopPropagation();navigate({page:'mechView',mech:'${jsQ(s)}'})">${esc(s)}</span>`).join('')}</div></div>`:''}
      </div>
    </div>`;
  });
  html+=`</div>`;
  app.innerHTML=html;
}

function renderBlock(app){
  const b=DATA.find(x=>x.id===state.block);
  if(!b)return;
  const compName=COMP_MAP[state.comp]||'Competency '+state.comp;

  let html=breadcrumb([
    {label:'Home',action:"navigate({page:'landing'})"},
    {label:compName,action:"navigate({page:'comp',comp:'"+state.comp+"'})"},
    {label:b.id+' '+b.building_block},
  ]);

  html+=`<div class="block-header">
    <div class="block-title">${esc(b.id)} — ${esc(b.building_block)}</div>
    <div class="block-meta">
      <div class="meta-row"><span class="lbl">LDM Skill</span> <span class="pill">${esc(b.ldm_skill)}</span></div>
      ${splitField(b.ldm_sub_skill,';').length?`<div class="meta-row"><span class="lbl">Sub-Skill</span> ${splitField(b.ldm_sub_skill,';').map(s=>'<span class="pill" onclick="navWithFilter(\''+state.comp+'\',\''+jsQ(s)+'\')">'+esc(s)+'</span>').join('')}</div>`:''}
      ${splitField(b.alternative_ldm_skill,';').length?`<div class="meta-row"><span class="lbl">See also</span> ${splitField(b.alternative_ldm_skill,';').map(s=>'<span class="pill alt" onclick="goToSkillComp(\''+jsQ(s)+'\')">'+esc(s)+'</span>').join('')}</div>`:''}
      <div class="meta-row"><span class="lbl">Mechanisms</span> ${splitField(b.main_cognitive_mechanisms,',').map(s=>'<span class="pill mech" onclick="navigate({page:\'mechView\',mech:\''+jsQ(s)+'\'})">'+esc(s)+'</span>').join('')}</div>
    </div>
    <div class="block-desc-text">${esc(b.description)}</div>
  </div>`;

  html+=renderProgressionView(b);
  app.innerHTML=html;
}

function renderMechView(app){
  const mech=state.mech||'';
  const matches=DATA.filter(b=>splitField(b.main_cognitive_mechanisms,',').includes(mech));
  const grouped={};
  matches.forEach(b=>{const c=b.id.split('.')[0];if(!grouped[c])grouped[c]=[];grouped[c].push(b);});

  let html=breadcrumb([
    {label:'Home',action:"navigate({page:'landing'})"},
    {label:'Mechanism: '+mech},
  ]);

  html+=`<div class="mech-header">
    <div class="mech-title">${esc(mech)}</div>
    <span class="mech-dismiss" onclick="goBack()"><span class="x">✕</span> Clear filter</span>
  </div>`;
  html+=`<div class="mech-count">${matches.length} building block${matches.length!==1?'s':''} across ${Object.keys(grouped).length} competenc${Object.keys(grouped).length!==1?'ies':'y'}</div>`;

  Object.keys(grouped).sort((a,b)=>+a-+b).forEach(c=>{
    const cBlocks=grouped[c];
    html+=`<div class="section-label">${esc(COMP_MAP[c]||'Competency '+c)} <span style="font-weight:400;color:var(--text-dim)">(${cBlocks.length})</span></div>`;
    html+=`<div class="bb-grid" style="margin-bottom:32px">`;
    cBlocks.forEach(b=>{
      const desc=(b.description||'').replace(/\n/g,' ');
      html+=`<div class="bb-card" onclick="navigate({page:'block',comp:'${c}',block:'${b.id}',dim:'markers'})">
        <div class="bb-name">${esc(b.building_block)}</div>
        <div class="bb-desc">${esc(desc)}</div>
        <div class="pills">
          ${splitField(b.ldm_sub_skill,';').length?`<div class="pill-row"><span class="pill-label">Sub-Skill</span><div class="pill-row-items">${splitField(b.ldm_sub_skill,';').map(s=>`<span class="pill" onclick="event.stopPropagation();navWithFilter('${c}','${jsQ(s)}')">${esc(s)}</span>`).join('')}</div></div>`:''}
          ${splitField(b.alternative_ldm_skill,';').length?`<div class="pill-row"><span class="pill-label">See also</span><div class="pill-row-items">${splitField(b.alternative_ldm_skill,';').map(s=>`<span class="pill alt" onclick="event.stopPropagation();goToSkillComp('${jsQ(s)}')">${esc(s)}</span>`).join('')}</div></div>`:''}
          ${splitField(b.main_cognitive_mechanisms,',').length?`<div class="pill-row"><span class="pill-label">Mechanisms</span><div class="pill-row-items">${splitField(b.main_cognitive_mechanisms,',').map(s=>`<span class="pill mech" onclick="event.stopPropagation();navigate({page:'mechView',mech:'${jsQ(s)}'})">${esc(s)}</span>`).join('')}</div></div>`:''}
        </div>
      </div>`;
    });
    html+=`</div>`;
  });
  app.innerHTML=html;
}

function renderProgressionView(b){
  const dim=DIMS.find(d=>d.key===state.dim)||DIMS[0];
  let html=`<div class="dim-picker">`;
  DIMS.forEach(d=>{
    html+=`<button class="dim-btn ${d.btnCls} ${d.key===state.dim?'active':''}"
      onclick="navigate({dim:'${d.key}'})">${d.label}</button>`;
  });
  html+=`</div>`;

  html+=`<div class="timeline">`;
  b.stages.forEach(s=>{
    const items=s[dim.key]||[];
    html+=`<div class="tl-col" data-level="${s.level}">
      <div class="tl-col-header">${s.level}. ${esc(s.level_name)}</div>
      <div class="tl-col-body">
        <ul>${items.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>
      </div>
    </div>`;
  });
  html+=`</div>`;
  return html;
}

navigate({page:'landing'});
</script>
</body>
</html>"""


def write_viewer(results: list[BuildingBlockResult], path: Path) -> None:
    data = [r.model_dump() for r in results]
    html = _TEMPLATE.replace("%%DATA%%", json.dumps(data, ensure_ascii=False))
    html = html.replace("%%DATE%%", date.today().strftime("%B %d, %Y"))
    path.write_text(html, encoding="utf-8")
