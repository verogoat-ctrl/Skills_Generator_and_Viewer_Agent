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
  --mds-sans: "McKinsey Sans","Helvetica Neue",Calibri,Corbel,Helvetica,Roboto,Droid,sans-serif;
  --mds-bower: "Bower",Georgia,"Times New Roman",serif;
  --bg: #f2f2f2;
  --surface: #ffffff;
  --border: #e6e6e6;
  --border-strong: #cccccc;
  --text: #333333;
  --text-heading: #000000;
  --text-sec: #757575;
  --text-dim: #b3b3b3;
  --accent: #2251ff;
  --accent-light: #e5f0ff;
  --accent-hover: #1c44dc;
  --accent-active: #1537ba;
  --deep-blue: #051c2c;
  --green: #117e1a; --green-bg: #e6fee8;
  --red: #cd3030;  --red-bg: #feebeb;
  --purple: #9c217d; --purple-bg: #fccffc;
  --teal: #0679c3; --teal-bg: #ccf2ff;
  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --radius-pill: 1200px;
  --shadow: 0px 2px 4px -1px rgba(5,28,44,.2),0px 0px 1px 0px rgba(5,28,44,.2);
  --shadow-hover: 0px 4px 8px -1px rgba(5,28,44,.2),0px 0px 1px 0px rgba(5,28,44,.15);
  --shadow-lg: 0px 16px 32px -1px rgba(5,28,44,.2),0px 0px 1px 0px rgba(5,28,44,.15);
  --level-1: #e5f0ff; --level-2: #e6fee8; --level-3: #ffeecc;
  --level-4: #fccffc; --level-5: #bcd1e6;
  --level-1-dark: #2251ff; --level-2-dark: #117e1a; --level-3-dark: #d88f00;
  --level-4-dark: #9c217d; --level-5-dark: #1b456e;
}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0;}
body{font-family:var(--mds-sans);
  background:var(--bg);color:var(--text);line-height:1.5;font-size:1rem;
  min-height:100vh;font-weight:400;}

/* ---- layout shell ---- */
.shell{max-width:1100px;margin:0 auto;padding:2rem 1.5rem 5rem;}

/* ---- breadcrumb ---- */
.breadcrumb{display:flex;align-items:center;gap:0.75rem;font-size:0.875rem;color:var(--text-sec);
  margin-bottom:1.5rem;flex-wrap:wrap;line-height:1.429;}
.breadcrumb a{color:var(--text-sec);text-decoration:none;cursor:pointer;transition:color .12s;}
.breadcrumb a:hover{color:var(--accent);}
.breadcrumb .sep{color:var(--text-dim);}

/* ---- landing ---- */
.landing-title{text-align:center;font-size:2rem;font-weight:700;letter-spacing:-.02em;
  margin-bottom:0.25rem;color:var(--text-heading);}
.landing-sub{text-align:center;font-size:0.875rem;color:var(--text-sec);margin-bottom:2.5rem;
  max-width:560px;margin-left:auto;margin-right:auto;line-height:1.429;}
.comp-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:1.5rem;}
.comp-card{background:var(--surface);border:none;border-radius:var(--radius-md);
  padding:1.5rem;cursor:pointer;transition:all .15s;box-shadow:var(--shadow);}
.comp-card:hover{box-shadow:var(--shadow-hover);transform:translateY(-2px);}
.comp-card h2{font-size:1.25rem;font-weight:700;margin-bottom:0.25rem;color:var(--text-heading);}
.comp-card .count{font-size:0.875rem;color:var(--text-sec);margin-bottom:1rem;}
.comp-card .sub-list{display:flex;flex-wrap:wrap;gap:0.5rem;}
.comp-card .sub-pill{font-size:0.75rem;padding:0.25rem 0.5rem;border-radius:var(--radius-sm);
  background:var(--accent-light);color:var(--accent);cursor:pointer;font-weight:500;
  border:1px solid transparent;transition:all .12s;}
.comp-card .sub-pill:hover{border-color:var(--accent);background:var(--surface);}

/* ---- competency page ---- */
.comp-title{font-size:1.5rem;font-weight:700;letter-spacing:-.02em;margin-bottom:1.25rem;
  color:var(--text-heading);}
.comp-tabs{display:flex;gap:0;margin-bottom:1.5rem;border-bottom:1px solid var(--border);
  flex-wrap:wrap;}
.comp-tab{padding:0.75rem 0.75rem;font-size:1rem;font-weight:400;border:none;
  border-bottom:4px solid transparent;cursor:pointer;background:transparent;
  color:var(--text);transition:all .12s;line-height:1.5;}
.comp-tab:first-child{padding-left:0;}
.comp-tab:hover{color:var(--accent);border-bottom-color:var(--accent);}
.comp-tab.active{color:var(--accent);border-bottom-color:var(--accent);font-weight:500;}
.filter-bar{margin-bottom:1.5rem;display:flex;flex-direction:column;gap:0.75rem;}
.filter-row{display:flex;align-items:baseline;gap:0.5rem;flex-wrap:wrap;}
.filter-label{font-size:0.75rem;font-weight:500;text-transform:uppercase;letter-spacing:.04em;
  color:var(--text-sec);white-space:nowrap;min-width:70px;}
.filter-pill{font-size:0.75rem;padding:0.25rem 0.5rem;border-radius:var(--radius-sm);
  border:1px solid var(--border-strong);background:var(--surface);color:var(--text);
  cursor:pointer;transition:all .12s;user-select:none;font-weight:500;}
.filter-pill:hover{border-color:var(--accent);color:var(--accent);}
.filter-pill.active{background:var(--text-heading);color:var(--surface);
  border-color:var(--text-heading);}
.bb-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:0.75rem;}
.bb-card{background:var(--surface);border:1px solid var(--border-strong);border-radius:var(--radius-md);
  padding:1.5rem;cursor:pointer;transition:all .12s;}
.bb-card:hover{box-shadow:var(--shadow-hover);border-color:var(--accent);}
.bb-card .bb-name{font-size:1rem;font-weight:700;margin:0 0 0.5rem;color:var(--text-heading);}
.bb-card .bb-desc{font-size:0.875rem;color:var(--text-sec);line-height:1.429;white-space:pre-line;}
.bb-card .pills{display:flex;flex-direction:column;gap:0.5rem;margin-top:0.75rem;}
.pill-row{display:flex;flex-direction:column;gap:0.25rem;}
.pill-row-items{display:flex;align-items:center;gap:0.25rem;flex-wrap:wrap;}
.pill-label{font-size:0.625rem;font-weight:500;color:var(--text-sec);text-transform:uppercase;
  letter-spacing:.04em;}
.pill{font-size:0.75rem;padding:0.125rem 0.5rem;border-radius:var(--radius-sm);
  background:#ccf2ff;color:#084d91;border:1px solid #6ecbf7;cursor:pointer;
  transition:all .12s;font-weight:500;line-height:1.6;}
.pill:hover{border-color:#0679c3;box-shadow:0 0 0 2px #ccf2ff;}
.pill.alt{background:#ffeecc;color:#b27600;border-color:#ffcd75;}
.pill.alt:hover{border-color:#d88f00;box-shadow:0 0 0 2px #ffeecc;}
.pill.mech{background:#bcd1e6;color:#082644;border-color:#82a6c9;}
.pill.mech:hover{border-color:#2b5580;box-shadow:0 0 0 2px #bcd1e6;}

/* ---- mech view ---- */
.mech-header{display:flex;align-items:center;gap:1rem;margin-bottom:0.5rem;flex-wrap:wrap;}
.mech-title{font-size:1.5rem;font-weight:700;color:var(--text-heading);}
.mech-dismiss{display:inline-flex;align-items:center;gap:0.375rem;padding:0.375rem 0.75rem;
  font-size:0.875rem;font-weight:500;border-radius:var(--radius-sm);
  border:1px solid var(--border-strong);background:var(--surface);color:var(--text-sec);
  cursor:pointer;transition:all .12s;}
.mech-dismiss:hover{border-color:var(--red);color:var(--red);background:var(--red-bg);}
.mech-dismiss .x{font-size:1rem;line-height:1;}
.mech-count{font-size:0.875rem;color:var(--text-sec);margin-bottom:2rem;}
.section-label{font-size:1.125rem;font-weight:700;margin-bottom:1rem;padding-bottom:0.5rem;
  border-bottom:2px solid var(--border);color:var(--text-heading);}

/* ---- block detail ---- */
.block-header{margin-bottom:1.5rem;}
.block-title{font-size:1.5rem;font-weight:700;color:var(--text-heading);}
.block-meta{display:flex;flex-direction:column;gap:0.5rem;margin-top:0.75rem;font-size:0.875rem;
  color:var(--text-sec);}
.meta-row{display:flex;align-items:center;gap:0.375rem;flex-wrap:wrap;}
.block-meta .lbl{font-weight:500;color:var(--text);margin-right:0.125rem;}
.block-desc-text{margin-top:0.75rem;font-size:1rem;color:var(--text-sec);line-height:1.5;
  white-space:pre-line;max-width:720px;}

/* ---- progression timeline ---- */
.dim-picker{display:flex;gap:0.5rem;margin-bottom:1.25rem;flex-wrap:wrap;}
.dim-btn{padding:0.5rem 1rem;font-size:0.875rem;font-weight:500;border:1px solid var(--border-strong);
  border-radius:var(--radius-sm);cursor:pointer;background:var(--surface);color:var(--text);
  transition:all .12s;}
.dim-btn:hover{border-color:var(--accent);color:var(--accent);}
.dim-btn.active.markers-btn{border-color:var(--green);background:var(--green-bg);color:var(--green);}
.dim-btn.active.failures-btn{border-color:var(--red);background:var(--red-bg);color:var(--red);}
.dim-btn.active.diagnostic-btn{border-color:var(--purple);background:var(--purple-bg);color:var(--purple);}
.dim-btn.active.coaching-btn{border-color:var(--teal);background:var(--teal-bg);color:var(--teal);}

.timeline{display:grid;grid-template-columns:repeat(5,1fr);gap:0.75rem;}
.tl-col{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-md);
  overflow:hidden;box-shadow:var(--shadow);}
.tl-col-header{padding:0.75rem;font-size:0.75rem;font-weight:700;text-align:center;
  text-transform:uppercase;letter-spacing:.04em;}
.tl-col[data-level="1"] .tl-col-header{background:var(--level-1);color:var(--level-1-dark);}
.tl-col[data-level="2"] .tl-col-header{background:var(--level-2);color:var(--level-2-dark);}
.tl-col[data-level="3"] .tl-col-header{background:var(--level-3);color:var(--level-3-dark);}
.tl-col[data-level="4"] .tl-col-header{background:var(--level-4);color:var(--level-4-dark);}
.tl-col[data-level="5"] .tl-col-header{background:var(--level-5);color:var(--level-5-dark);}
.tl-col-body{padding:1rem;}
.tl-col-body ul{list-style:none;}
.tl-col-body li{padding:0.375rem 0;font-size:0.875rem;line-height:1.429;
  border-bottom:1px solid rgba(0,0,0,.04);}
.tl-col-body li:last-child{border-bottom:none;}
.tl-col-body li::before{content:'';display:inline-block;width:4px;height:4px;
  border-radius:50%;background:var(--text-sec);margin-right:0.5rem;vertical-align:middle;
  opacity:.5;}

@media(max-width:800px){
  .timeline{grid-template-columns:1fr;gap:0.75rem;}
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
