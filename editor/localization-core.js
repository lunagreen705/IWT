/* Separate, offline translator handoff. Never edit author source or route state. */
(function(root,factory){const api=typeof module==='object'&&module.exports?factory(require('./core.js'),require('./story-core.js')):factory(root.IWTEditor,root.IWTStory);if(typeof module==='object'&&module.exports)module.exports=api;else root.IWTLocalization=api;})(typeof globalThis!=='undefined'?globalThis:this,function(C,L){
 'use strict';
 const KIND='iwt-localization',SCHEMA=1,LANG=/^[a-z]{2,3}(?:-[A-Za-z0-9]{2,8}){0,3}$/;
 const clone=x=>JSON.parse(JSON.stringify(x));
 function checkLanguage(value){if(typeof value!=='string'||!LANG.test(value))throw Error('語系格式無效（例如 ja-JP、en-US、zh-Hant）');return value;}
 function checkSource(p){const v=L.validate(p);if(v.errors.length)throw Error(v.errors.join('\n'));if(p.localization)throw Error('請使用未翻譯的作者原稿，不要由其他譯本產生譯文表。');}
 function entries(p){
  checkSource(p);
  const rows=[],add=(key,kind,context,source)=>rows.push({key,kind,context,source,translation:''});
  const script=L.script(p);
  add('title','title','作品草稿名稱',script.title);
  for(const [id,name] of Object.entries(C.CAST))add('cast:'+id,'cast',id,name);
  for(const s of script.scenes){
   add('scene:'+s.id,'scene',s.id,s.title);
   const adapter=L.interaction(p,s.id);if(adapter){add('interaction_title:'+s.id,'interaction_title',s.id+' / '+adapter.kind,adapter.title);if(adapter.prompt)add('interaction_prompt:'+s.id,'interaction_prompt',s.id+' / '+adapter.kind,adapter.prompt);for(const e of adapter.evidence||[]){add('evidence_title:'+s.id+':'+e.asset,'evidence_title',s.id+' / '+e.asset,e.title);if(e.note)add('evidence_note:'+s.id+':'+e.asset,'evidence_note',s.id+' / '+e.asset,e.note);}}
   s.lines.forEach((l,i)=>add('line:'+s.id+':'+i,'line',s.id+' / '+(i+1)+' / '+l.speaker,l.text));
   s.choices.forEach((c,i)=>{
    const context=s.id+' / 選項 '+(i+1)+' → '+c.target;
    add('choice:'+s.id+':'+i,'choice',context,c.text);
    for(const t of L.choiceRule(p,s.id,i)?.tones||[])add('tone:'+s.id+':'+i+':'+t.actor,'tone',context+' / '+t.actor,t.text);
   });
  }
  return rows;
 }
 function create(p,targetLanguage='ja-JP',sourceLanguage='zh-Hant'){
  checkLanguage(targetLanguage);checkLanguage(sourceLanguage);if(targetLanguage.toLowerCase()===sourceLanguage.toLowerCase())throw Error('目標語系不可與來源相同');
  return {kind:KIND,schema:SCHEMA,sourceLanguage,targetLanguage,entries:entries(p)};
 }
 function parse(text){const t=JSON.parse(text);if(!t||t.kind!==KIND||t.schema!==SCHEMA||!Array.isArray(t.entries)||t.entries.length>100000)throw Error('翻譯表格式無效');checkLanguage(t.sourceLanguage);checkLanguage(t.targetLanguage);if(t.targetLanguage.toLowerCase()===t.sourceLanguage.toLowerCase())throw Error('來源與目標語系相同');return t;}
 function validate(p,table){
  const expected=entries(p),errors=[],missing=[],seen=new Set(),mapped=new Map(expected.map(r=>[r.key,r]));
  try{parse(JSON.stringify(table));}catch(e){return {errors:[e.message],missing,total:expected.length,translated:0};}
  for(const r of table.entries){
   if(!r||typeof r.key!=='string'||seen.has(r.key)){errors.push('缺少或重複翻譯鍵');continue;}seen.add(r.key);
   const original=mapped.get(r.key);
   if(!original){errors.push(r.key+'｜已移除或未知的來源');continue;}
   if(r.source!==original.source||r.kind!==original.kind||r.context!==original.context){errors.push(r.key+'｜原文或上下文已變動，必須重新翻譯核對');continue;}
   if(typeof r.translation!=='string'||r.translation.length>30000||(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/.test(r.translation))||(r.kind!=='line'&&/[\r\n\t]/.test(r.translation))){errors.push(r.key+'｜譯文格式無效');continue;}
   if(!r.translation.trim())missing.push(r.key);
  }
  for(const r of expected)if(!seen.has(r.key))errors.push(r.key+'｜新原文未包含在翻譯表');
  return {errors,missing,total:expected.length,translated:expected.length-missing.length};
 }
 function apply(p,table,{allowFallback=false}={}){
  const v=validate(p,table);if(v.errors.length)throw Error(v.errors.join('\n'));if(v.missing.length&&!allowFallback)throw Error('仍有 '+v.missing.length+' 條未翻譯；需明確允許保留原文。');
  const copy=clone(p),script=L.script(copy),rows=new Map(table.entries.map(r=>[r.key,r]));const value=k=>{const r=rows.get(k);return r.translation.trim()?r.translation:r.source;};
  script.title=value('title');
  // Localized cast is display-only. IDs, trace keys and routing are never changed.
  copy.localization={sourceLanguage:table.sourceLanguage,targetLanguage:table.targetLanguage,missing:v.missing.length,castNames:Object.fromEntries(Object.keys(C.CAST).map(id=>[id,value('cast:'+id)]))};
  for(const s of script.scenes){
   s.title=value('scene:'+s.id);
   const adapter=L.interaction(copy,s.id);if(adapter){adapter.title=value('interaction_title:'+s.id);if(adapter.prompt)adapter.prompt=value('interaction_prompt:'+s.id);for(const e of adapter.evidence||[]){e.title=value('evidence_title:'+s.id+':'+e.asset);if(e.note)e.note=value('evidence_note:'+s.id+':'+e.asset);}}
   s.lines.forEach((l,i)=>l.text=value('line:'+s.id+':'+i));
   s.choices.forEach((c,i)=>{c.text=value('choice:'+s.id+':'+i);for(const t of L.choiceRule(copy,s.id,i)?.tones||[])t.text=value('tone:'+s.id+':'+i+':'+t.actor);});
  }
  for(const cue of copy.direction.cues)cue.anchor=L.lineAnchor(copy,cue.scene,cue.line);
  for(const rule of copy.lineRules)rule.anchor=L.lineAnchor(copy,rule.scene,rule.index);
  for(const rule of copy.continuityRules||[])if(['before','after'].includes(rule.phase))rule.anchor=L.lineAnchor(copy,rule.scene,rule.index);
  for(const rule of copy.choiceRules)rule.anchor=L.choiceAnchor(copy,rule.scene,rule.index);
  for(const r of copy.interactions||[])for(const e of r.entries)e.anchor=L.choiceAnchor(copy,r.scene,e.index);
  for(const r of copy.cueRules||[])r.anchor=L.cueAnchor(copy,r.cue);
  const checked=L.validate(copy);if(checked.errors.length)throw Error(checked.errors.join('\n'));
  return copy;
 }
 return {KIND,SCHEMA,create,parse,validate,apply};
});
