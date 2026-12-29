/* IWT Editor: offline, deterministic, author-owned draft model. */
(function (root, factory) {
  const core = factory();
  if (typeof module === 'object' && module.exports) module.exports = core;
  else root.IWTEditor = core;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  const SCHEMA = 1;
  const CAST = Object.freeze({narrator:'旁白', nora:'埃斯特', vera:'維拉', mila:'米拉', laurent:'洛朗', gideon:'基甸', aurelia:'奧蕾莉亞'});
  const idPattern = /^[a-z][a-z0-9_]{0,39}$/;
  const pagePattern=/^p_[0-9a-f]{32}$/,scenePattern=/^s_[0-9a-f]{32}$/;
  function assignPageIds(p){const used=new Set(p.scenes.flatMap(s=>[s.sceneKey,...s.lines.map(l=>l.pageId)].filter(Boolean)));
   function fresh(prefix){let id;do{const data=new Uint8Array(16);if(globalThis.crypto?.getRandomValues)globalThis.crypto.getRandomValues(data);else if(typeof require==='function')data.set(require('node:crypto').randomBytes(16));else throw Error('瀏覽器不支援穩定識別碼生成');id=prefix+[...data].map(x=>x.toString(16).padStart(2,'0')).join('');}while(used.has(id));used.add(id);return id;}
   for(const s of p.scenes){if(!s.sceneKey)s.sceneKey=fresh('s_');for(const l of s.lines)if(!l.pageId)l.pageId=fresh('p_');}p.stablePages=true;return p;}
  function pageIdErrors(p){const errors=[],ids=new Set();if(p.stablePages!==undefined&&p.stablePages!==true)errors.push('穩定頁面模式無效');for(const s of p.scenes||[]){if(!s)continue;if((p.stablePages||s.sceneKey!==undefined)&&(typeof s.sceneKey!=='string'||!scenePattern.test(s.sceneKey)||ids.has(s.sceneKey)))errors.push('缺少、無效或重複場次穩定 ID：'+(s.id||''));if(s.sceneKey)ids.add(s.sceneKey);for(const l of Array.isArray(s.lines)?s.lines:[]){if(!l)continue;if((p.stablePages||l.pageId!==undefined)&&(typeof l.pageId!=='string'||!pagePattern.test(l.pageId)||ids.has(l.pageId)))errors.push('缺少、無效或重複頁面 ID：'+(s.id||''));if(l.pageId)ids.add(l.pageId);}}return errors;}
  const has = (v, k) => Object.prototype.hasOwnProperty.call(v, k);
  const str = v => typeof v === 'string';
  const fresh = () => ({schema:SCHEMA, title:'未命名草稿', entry:'start', scenes:[{id:'start', title:'開場草稿', lines:[{speaker:'narrator',text:''}], choices:[], next:''}]});
  function validate(p) {
    const errors = [];
    const err = msg => errors.push(msg);
    if (!p || typeof p !== 'object' || p.schema !== SCHEMA || !str(p.title) || !Array.isArray(p.scenes) || !str(p.entry)) return {errors:['不支援的草稿格式'], warnings:[]};
    errors.push(...pageIdErrors(p));
    const ids = new Set();
    for (const [i,s] of p.scenes.entries()) {
      if (!s || !str(s.id) || !idPattern.test(s.id) || !str(s.title) || !Array.isArray(s.lines) || !Array.isArray(s.choices) || !str(s.next)) {err(`第 ${i+1} 場格式錯誤`); continue;}
      if (ids.has(s.id)) err(`重複場次 ID：${s.id}`);
      ids.add(s.id);
      for (const [j,l] of s.lines.entries()) {
        if (!l || !str(l.speaker) || !has(CAST,l.speaker) || !str(l.text) || !l.text.trim() || /[\u0000-\u0008\u000B\u000C\u000E-\u001F]/.test(l.text)) err(`${s.id} 第 ${j+1} 句：角色或文字無效`);
      }
      if (!s.lines.length) err(`${s.id} 沒有台詞`);
      if (s.choices.length && s.next) err(`${s.id} 已有選項，不可同時設定下一場`);
      for (const [j,c] of s.choices.entries()) if (!c || !str(c.text) || !c.text.trim() || !str(c.target) || /[\u0000-\u001F]/.test(c.text)) err(`${s.id} 第 ${j+1} 個選項無效`);
    }
    if (!ids.has(p.entry)) err('入口場次不存在');
    if (errors.length) return {errors,warnings:[]};
    const edges = new Map();
    for (const s of p.scenes) {
      const next = s.choices.length ? s.choices.map(c=>c.target) : s.next ? [s.next] : [];
      for (const target of next) if (!ids.has(target)) err(`${s.id} 跳往不存在的場次：${target || '（空白）'}`);
      edges.set(s.id,next);
    }
    if (errors.length) return {errors,warnings:[]};
    const visited = new Set(), stack = [p.entry];
    while (stack.length) {const id = stack.pop(); if (visited.has(id)) continue; visited.add(id); stack.push(...edges.get(id));}
    const warnings = [...ids].filter(id=>!visited.has(id)).map(id=>`從入口無法抵達：${id}`);
    // Reverse reachability distinguishes intentionally looping scenes from dead-end cycles.
    const exitReach = new Set([...edges].filter(([,to])=>!to.length).map(([id])=>id));
    let changed=true;
    while (changed) {changed=false; for (const [id,to] of edges) if (!exitReach.has(id)&&to.some(x=>exitReach.has(x))) {exitReach.add(id);changed=true;}}
    for(const id of visited) if(!exitReach.has(id)) warnings.push(`無法走到收尾（可能為循環）：${id}`);
    return {errors,warnings};
  }
  const quote = text => '"'+text.replace(/\\/g,'\\\\').replace(/"/g,'\\"').replace(/\r\n|\r|\n/g,'\\n').replace(/\t/g,' ').replace(/\[/g,'[[').replace(/\{/g,'{{')+'"';
  function compile(p) {
    const result=validate(p);
    if(result.errors.length) throw Error(result.errors.join('\n'));
    const out=['# IWT Editor 0.1 generated DRAFT. Review before adding to game/.', '# Call iwt_editor_entry from an author-approved scene. Never replaces start.', ''];
    for(const [id,name] of Object.entries(CAST)) if(id!=='narrator') out.push(`define iwt_ed_${id} = Character(${quote(name)})`);
    out.push('', 'label iwt_editor_entry:', `    jump iwt_ed_scene_${p.entry}`, '');
    for(const scene of p.scenes) {
      out.push(`label iwt_ed_scene_${scene.id}:`);
      for(const line of scene.lines) out.push(`    ${line.speaker==='narrator'?'':`iwt_ed_${line.speaker} `}${quote(line.text)}`);
      if(scene.choices.length) {out.push('    menu:');for(const choice of scene.choices) out.push(`        ${quote(choice.text)}:`,`            jump iwt_ed_scene_${choice.target}`);}
      else out.push(scene.next?`    jump iwt_ed_scene_${scene.next}`:'    return');
      out.push('');
    }
    return out.join('\n');
  }
  function parse(text) {
    const p=JSON.parse(text);
    if(!p || p.schema!==SCHEMA || !str(p.title) || !str(p.entry) || !Array.isArray(p.scenes) || !p.scenes.length || p.scenes.length>1000) throw Error('草稿格式不支援');
    const ids=new Set();
    for(const s of p.scenes) {
      if(!s || !str(s.id) || !idPattern.test(s.id) || ids.has(s.id) || !str(s.title) || !str(s.next) || !Array.isArray(s.lines) || !Array.isArray(s.choices)) throw Error('場次格式不支援');
      ids.add(s.id);
      for(const l of s.lines) if(!l || !str(l.speaker) || !has(CAST,l.speaker) || !str(l.text)) throw Error('台詞格式不支援');
      for(const c of s.choices) if(!c || !str(c.text) || !str(c.target)) throw Error('選項格式不支援');
    }
    const pageErrors=pageIdErrors(p);if(pageErrors.length)throw Error(pageErrors.join('\n'));return p;
  }
  return {SCHEMA,CAST,fresh,validate,compile,parse,assignPageIds};
});
