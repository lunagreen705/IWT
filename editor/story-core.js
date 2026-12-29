/* Author-controlled conditional story data. No eval or arbitrary Python expressions. */
(function(root,factory){const api=typeof module==='object'&&module.exports?factory(require('./core.js'),require('./timeline-core.js')):factory(root.IWTEditor,root.IWTTimeline);if(typeof module==='object'&&module.exports)module.exports=api;else root.IWTStory=api;})(typeof globalThis!=='undefined'?globalThis:this,function(S,T){
 'use strict';
 const KIND='iwt-story-logic',SCHEMA=1,ACTORS=['vera','mila','laurent','gideon','aurelia'];const CONTINUITY_KINDS=['knowledge','foreshadowing','flag','ending'];const CONTINUITY_PHASES=['entry','before','after','exit','ending'];const ID=/^[a-z][a-z0-9_]{0,39}$/;const OPS=['eq','ne','lt','lte','gt','gte'];const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);const int=v=>Number.isInteger(v);
 function fresh(direction=T.fresh()){return {kind:KIND,schema:SCHEMA,direction:T.clone(direction),flags:[],lineRules:[],choiceRules:[]};}
 const script=p=>p.direction.script;const scene=(p,id)=>script(p).scenes.find(s=>s.id===id);const lineAnchor=(p,id,index)=>T.anchor(script(p),id,index);const choiceAnchor=(p,id,index)=>{const c=scene(p,id)?.choices[index];return c?{text:c.text,target:c.target}:null;};
 const lineRule=(p,id,index)=>p.lineRules.find(r=>r.scene===id&&r.index===index);const choiceRule=(p,id,index)=>p.choiceRules.find(r=>r.scene===id&&r.index===index);
 const cueRule=(p,id)=>(p.cueRules||[]).find(r=>r.cue===id);
 function stable(v){if(v===null||typeof v!=='object')return JSON.stringify(v);if(Array.isArray(v))return '['+v.map(stable).join(',')+']';return '{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+stable(v[k])).join(',')+'}';}
 function cueAnchor(p,id,direction=p.direction){const c=direction.cues.find(c=>c.id===id);if(!c)return null;const {scene,line,at,type,anchor,data}=c;return JSON.parse(JSON.stringify({scene,line,at,type,anchor,data}));}
 function cueRuleCurrent(p,id,direction=p.direction){const r=cueRule(p,id);if(!r)return true;const a=cueAnchor(p,id,direction);return !!a&&stable(a)===stable(r.anchor);}
 function cuePermitted(p,id,state,direction=p.direction){const r=cueRule(p,id);return !r||cueRuleCurrent(p,id,direction)&&permitted(state,r.when);}

 const same=(a,b,keys)=>!!a&&!!b&&keys.every(k=>a[k]===b[k])&&(!a.pageId||a.pageId===b.pageId);
 const INTERACTION_KINDS=['terminal','investigation','schedule'];
 const interaction=(p,id)=>(p.interactions||[]).find(r=>r.scene===id);
 const commandKey=value=>typeof value==='string'&&/^[A-Za-z0-9._-]{1,32}$/.test(value.trim())?value.trim().toLowerCase():'';
 function newInteraction(p,id,kind='terminal'){const s=scene(p,id);if(!s||!s.choices.length||!INTERACTION_KINDS.includes(kind))throw Error('互動需要既有選項及有效類型');return {scene:id,kind,title:{terminal:'DOS 終端',investigation:'檔案檢索',schedule:'時段與地點'}[kind],prompt:'',entries:s.choices.map((c,index)=>({index,anchor:choiceAnchor(p,id,index),aliases:[]}))};}
 function interactionErrors(p,catalog=[],warnings=[]){
  const errors=[],list=p.interactions;if(list===undefined)return errors;
  if(!Array.isArray(list)||list.length>1000)return ['互動配置格式無效'];
  const used=new Set();for(const r of list){
   if(!r||typeof r.scene!=='string'||used.has(r.scene)||!INTERACTION_KINDS.includes(r.kind)||typeof r.title!=='string'||!r.title.trim()||r.title.length>60||/[\u0000-\u001f]/.test(r.title)||typeof r.prompt!=='string'||r.prompt.length>400||/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/.test(r.prompt)||!Array.isArray(r.entries)){errors.push('互動配置重複或格式錯誤');continue;}
   used.add(r.scene);const s=scene(p,r.scene);if(!s||!s.choices.length||r.entries.length!==s.choices.length){errors.push(r.scene+'｜互動選項數目已更動，需重新核對');continue;}
   const indices=new Set(),aliases=new Set();
   for(const e of r.entries){if(!e||!int(e.index)||e.index<0||indices.has(e.index)||!same(e.anchor,choiceAnchor(p,r.scene,e.index),['text','target'])||!Array.isArray(e.aliases)||e.aliases.length>8){errors.push(r.scene+'｜互動選項錨點已更動或格式無效');continue;}indices.add(e.index);
    for(const a of e.aliases){const k=commandKey(a);if(!k||aliases.has(k)||r.kind!=='terminal')errors.push(r.scene+'｜命令無效或重複：'+a);else aliases.add(k);}
   }
   if(r.kind==='terminal'&&!aliases.size)errors.push(r.scene+'｜DOS 至少需要一個明確命令');
   if(r.evidence!==undefined){
    if(r.kind!=='investigation'||!Array.isArray(r.evidence)||r.evidence.length>2){errors.push(r.scene+'｜只有文件檢索可指定最多兩張證物');continue;}
    const ids=new Set();for(const item of r.evidence){
     if(!item||typeof item.asset!=='string'||!ID.test(item.asset)||ids.has(item.asset)||typeof item.title!=='string'||!item.title.trim()||item.title.length>60||/[\u0000-\u001f]/.test(item.title)||typeof item.note!=='string'||item.note.length>240||/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/.test(item.note)){errors.push(r.scene+'｜證物 ID、標題或備註無效／重複');continue;}ids.add(item.asset);
     if(catalog.length){const a=catalog.find(a=>a.id===item.asset);if(!a||!['道具','事件圖'].includes(a.category)){errors.push(r.scene+'｜未知證物或類別不符：'+item.asset);continue;}if(a.path&&!/\.(png|jpe?g|webp|svg)$/i.test(a.path)){errors.push(r.scene+'｜證物不是圖片：'+item.asset);continue;}if(!a.path||a.review!=='已完成'||a.use!=='引擎')warnings.push(r.scene+'｜'+item.asset+' 尚未核准／交件，正式排演顯示缺件。');}
    }
   }

  }return errors;
 }
 function matchCommand(config,available,query){const key=commandKey(query);if(!key||config?.kind!=='terminal')return null;const row=config.entries.find(e=>e.aliases.some(a=>commandKey(a)===key));return row?available.find(c=>c.index===row.index)||null:null;}

 function validate(p,catalog=[]){const errors=[],warnings=[];if(!p||p.kind!==KIND||p.schema!==SCHEMA||!p.direction||!Array.isArray(p.flags)||!Array.isArray(p.lineRules)||!Array.isArray(p.choiceRules)||p.flags.length>40||p.lineRules.length>10000||p.choiceRules.length>10000)return {errors:['劇情邏輯格式不支援'],warnings:[]};
  try{T.parse(JSON.stringify(p.direction));}catch(e){return {errors:['時間軸格式無效：'+e.message],warnings:[]};}
  if(p.localization!==undefined){const m=p.localization,lang=/^[a-z]{2,3}(?:-[A-Za-z0-9]{2,8}){0,3}$/;if(!m||typeof m.sourceLanguage!=='string'||!lang.test(m.sourceLanguage)||typeof m.targetLanguage!=='string'||!lang.test(m.targetLanguage)||!int(m.missing)||m.missing<0||!m.castNames||Object.keys(m.castNames).length!==Object.keys(S.CAST).length||Object.keys(S.CAST).some(id=>typeof m.castNames[id]!=='string'||!m.castNames[id].trim()||/[\u0000-\u001f]/.test(m.castNames[id])||m.castNames[id].length>30000))errors.push('本地化顯示名稱格式無效');}
  const d=T.validate(p.direction,catalog);errors.push(...d.errors);warnings.push(...d.warnings);
  const definitions=new Map();
  for(const f of p.flags){if(!f||typeof f.id!=='string'||!ID.test(f.id)||definitions.has(f.id)||typeof f.title!=='string'||!['bool','int'].includes(f.type)){errors.push('旗標 ID 重複／格式無效');continue;}definitions.set(f.id,f);
   if(f.type==='bool'&&typeof f.initial!=='boolean')errors.push(`${f.id}｜布林初值無效`);
   if(f.type==='int'&&(!int(f.min)||!int(f.max)||!int(f.initial)||f.min< -999||f.max>999||f.min>f.max||f.initial<f.min||f.initial>f.max))errors.push(`${f.id}｜整數範圍／初值無效`);
  }
  function effects(list,where){if(!Array.isArray(list)||list.length>64){errors.push(`${where}｜效果清單無效`);return;}for(const e of list){if(!e||!['set','add','trace'].includes(e.kind)){errors.push(`${where}｜效果類型無效`);continue;}
   if(e.kind==='trace'){if(!ACTORS.includes(e.actor))errors.push(`${where}｜未知留痕角色`);continue;}
   const f=definitions.get(e.flag);if(!f){errors.push(`${where}｜旗標不存在：${e.flag}`);continue;}
   if(e.kind==='add'&&(f.type!=='int'||!int(e.value)||Math.abs(e.value)>999))errors.push(`${where}｜只能對整數旗標增減`);
   if(e.kind==='set'&&(f.type==='bool'?typeof e.value!=='boolean':!int(e.value)||e.value<f.min||e.value>f.max))errors.push(`${where}｜旗標寫入值超出型別或範圍`);
  }}
  function conditions(list,where){if(!Array.isArray(list)||list.length>64){errors.push(`${where}｜條件清單無效`);return;}for(const e of list){if(!e||!['flag','trace'].includes(e.kind)){errors.push(`${where}｜條件種類無效`);continue;}
   if(e.kind==='trace'){if(!ACTORS.includes(e.actor)||typeof e.has!=='boolean')errors.push(`${where}｜留痕條件無效`);continue;}
   const f=definitions.get(e.flag);if(!f){errors.push(`${where}｜旗標不存在：${e.flag}`);continue;}
   if(!OPS.includes(e.op)||(f.type==='bool'?(!['eq','ne'].includes(e.op)||typeof e.value!=='boolean'):!int(e.value)||e.value<f.min||e.value>f.max))errors.push(`${where}｜比較條件無效`);
  }}
  for(const [type,rules,anchor,keys] of [['台詞',p.lineRules,lineAnchor,['speaker','text']],['選項',p.choiceRules,choiceAnchor,['text','target']]]){
   const seen=new Set();for(const r of rules){if(!r||typeof r.scene!=='string'||!int(r.index)||r.index<0){errors.push(`${type}規則錨點無效`);continue;}const key=`${r.scene}:${r.index}`;if(seen.has(key))errors.push(`${key}｜重複${type}規則`);seen.add(key);const where=`${type} ${key}`;if(!same(r.anchor,anchor(p,r.scene,r.index),keys))errors.push(`${where}｜文本／去向已更動，需重新綁定`);effects(r.effects,where);
   if(type==='選項'){conditions(r.when,where);if(!Array.isArray(r.tones)||r.tones.length>5)errors.push(`${where}｜口氣版本無效`);else{const used=new Set();for(const v of r.tones){if(!v||!ACTORS.includes(v.actor)||used.has(v.actor)||typeof v.text!=='string'||!v.text.trim()||/[\u0000-\u001f]/.test(v.text))errors.push(`${where}｜口氣版本格式錯誤`);else used.add(v.actor);}}}
   }
  }if(p.cueRules!==undefined){
   if(!Array.isArray(p.cueRules)||p.cueRules.length>10000)errors.push('演出條件格式無效');
   else{const ids=new Set();for(const r of p.cueRules){
    if(!r||typeof r.cue!=='string'||ids.has(r.cue)||!r.anchor){errors.push('演出條件 ID 重複或格式錯誤');continue;}ids.add(r.cue);
    const a=cueAnchor(p,r.cue);if(!a||stable(a)!==stable(r.anchor))errors.push(r.cue+'｜演出條件錨點已變動，需重新核對');conditions(r.when,'演出條件 '+r.cue);
   }}
  }
  if(p.fixedEnding!==undefined){const end=typeof p.fixedEnding==='string'?scene(p,p.fixedEnding):null;if(!end||end.next||end.choices.length)errors.push('作者指定固定終點不存在或仍有後續路線');}
  if(p.continuityRules!==undefined){
   if(!Array.isArray(p.continuityRules)||p.continuityRules.length>128)errors.push('敘事檢核格式無效或超過 128 項');
   else {const seen=new Set();for(const r of p.continuityRules){
    if(!r||typeof r.id!=='string'||!ID.test(r.id)||seen.has(r.id)||typeof r.title!=='string'||!r.title.trim()||r.title.length>120||/[\u0000-\u001f]/.test(r.title)||!CONTINUITY_KINDS.includes(r.kind)||!CONTINUITY_PHASES.includes(r.phase)||!['error','warning'].includes(r.severity)){errors.push('敘事檢核 ID、名稱、類型或嚴重度無效');continue;}seen.add(r.id);
    const where='敘事檢核 '+r.id;
    if(!(r.phase==='ending'&&r.scene==='*')&&!scene(p,r.scene))errors.push(where+'｜場次不存在');
    if(['before','after'].includes(r.phase)){if(!int(r.index)||r.index<0||!same(r.anchor,lineAnchor(p,r.scene,r.index),['speaker','text']))errors.push(where+'｜台詞錨點已變動，需重新綁定');}
    else if(r.index!==null||r.anchor!==null)errors.push(where+'｜非台詞階段不得保留台詞錨點');
    conditions(r.when,where+' 適用條件');conditions(r.require,where+' 必須成立');
    if(!Array.isArray(r.require)||!r.require.length)errors.push(where+'｜至少指定一個必須成立的條件');
   }}
  }
  errors.push(...interactionErrors(p,catalog,warnings));return {errors:[...new Set(errors)],warnings:[...new Set(warnings)]};
 }
 function parse(text){const p=JSON.parse(text);if(!p||p.kind!==KIND||p.schema!==SCHEMA||!Array.isArray(p.flags)||!Array.isArray(p.lineRules)||!Array.isArray(p.choiceRules))throw Error('劇情邏輯格式不支援');T.parse(JSON.stringify(p.direction));
  for(const f of p.flags)if(!f||typeof f.id!=='string'||typeof f.title!=='string'||!['bool','int'].includes(f.type))throw Error('旗標格式不支援');
  for(const r of [...p.lineRules,...p.choiceRules])if(!r||typeof r.scene!=='string'||!int(r.index)||!r.anchor||typeof r.anchor.text!=='string'||!Array.isArray(r.effects)||r.effects.some(e=>!e||!['trace','set','add'].includes(e.kind)))throw Error('規則格式不支援');
  if(p.cueRules!==undefined&&(!Array.isArray(p.cueRules)||p.cueRules.some(r=>!r||typeof r.cue!=='string'||!r.anchor||!Array.isArray(r.when)||r.when.some(c=>!c||!['flag','trace'].includes(c.kind)))))throw Error('演出條件格式錯誤');
  if(p.interactions!==undefined&&(!Array.isArray(p.interactions)||p.interactions.some(r=>!r||typeof r.scene!=='string'||!Array.isArray(r.entries)||r.entries.some(e=>!e||!Array.isArray(e.aliases)||!e.anchor)||(r.evidence!==undefined&&(!Array.isArray(r.evidence)||r.evidence.some(e=>!e||typeof e.asset!=='string'))))))throw Error('互動配置格式錯誤');
  if(p.fixedEnding!==undefined&&typeof p.fixedEnding!=='string')throw Error('固定終點格式無效');
  if(p.continuityRules!==undefined&&(!Array.isArray(p.continuityRules)||p.continuityRules.length>128||p.continuityRules.some(r=>!r||typeof r.id!=='string'||!Array.isArray(r.when)||!Array.isArray(r.require)||[...r.when,...r.require].some(c=>!c||!['flag','trace'].includes(c.kind)))))throw Error('敘事檢核格式無效');
  for(const r of p.choiceRules)if(!Array.isArray(r.when)||!Array.isArray(r.tones)||r.when.some(c=>!c||!['flag','trace'].includes(c.kind))||r.tones.some(t=>!t||typeof t.text!=='string'||typeof t.actor!=='string'))throw Error('選項規則格式錯誤');return p;
 }
 function initial(p){return {flags:Object.fromEntries(p.flags.map(f=>[f.id,f.initial])),traces:[]};}
 function apply(p,state,effects=[]){const next={flags:{...state.flags},traces:[...state.traces]};for(const e of effects){if(e.kind==='trace'){next.traces=next.traces.filter(x=>x!==e.actor);next.traces.push(e.actor);}else if(e.kind==='set')next.flags[e.flag]=e.value;else{const f=p.flags.find(x=>x.id===e.flag);next.flags[e.flag]=Math.min(f.max,Math.max(f.min,next.flags[e.flag]+e.value));}}return next;}
 function permitted(state,when=[]){return when.every(c=>{if(c.kind==='trace')return state.traces.includes(c.actor)===c.has;const v=state.flags[c.flag];switch(c.op){case'eq':return v===c.value;case'ne':return v!==c.value;case'lt':return v<c.value;case'lte':return v<=c.value;case'gt':return v>c.value;case'gte':return v>=c.value;default:return false;}});}
 function tone(state,text,tones=[]){for(let i=state.traces.length-1;i>=0;i--){const v=tones.find(t=>t.actor===state.traces[i]);if(v)return v.text;}return text;}
 function available(p,id,state){const s=scene(p,id);return s.choices.map((c,index)=>({c,index,r:choiceRule(p,id,index)})).filter(x=>permitted(state,x.r?.when||[])).map(x=>({index:x.index,target:x.c.target,text:tone(state,x.c.text,x.r?.tones||[]),effects:x.r?.effects||[]}));}
 function afterLines(p,id,state){let next=state;for(let i=0;i<scene(p,id).lines.length;i++)next=apply(p,next,lineRule(p,id,i)?.effects||[]);return next;}
 function scan(p,cap=10000){const v=validate(p);if(v.errors.length)return {errors:v.errors,visited:0,dead:[],unreachable:[],cycles:[],truncated:false};const queue=[{id:script(p).entry,state:initial(p)}],nodes=new Map(),seenScenes=new Set(),dead=[],exits=new Set();const key=({id,state})=>JSON.stringify([id,p.flags.map(f=>state.flags[f.id]),state.traces]);const enqueued=new Set([key(queue[0])]);let cursor=0,truncated=false;
  const rules=p.continuityRules||[],endScenes=new Set(),checks=new Map(rules.map(r=>[r.id,{id:r.id,severity:r.severity,checked:0,failures:0,witness:null}])),parents=new Map([[key(queue[0]),null]]),byLocation=new Map();
  // Index the author-declared events once. Pages with no effects and no
  // continuity assertion cannot change logic state; skip those during a scan.
  const plans=new Map(script(p).scenes.map(s=>[s.id,{s,effects:new Map(),indices:new Set(),choices:new Map()}]));
  for(const r of p.lineRules)if(r.effects.length){const plan=plans.get(r.scene);plan.effects.set(r.index,r.effects);plan.indices.add(r.index);}
  for(const r of p.choiceRules)plans.get(r.scene).choices.set(r.index,r);
  for(const r of rules){const loc=r.scene+':'+r.phase+':'+(r.index??'');if(!byLocation.has(loc))byLocation.set(loc,[]);byLocation.get(loc).push(r);if(r.index!==null)plans.get(r.scene).indices.add(r.index);}
  for(const plan of plans.values())plan.indices=[...plan.indices].sort((a,b)=>a-b);
  function check(id,phase,index,state,k){
   const candidates=[...(byLocation.get(id+':'+phase+':'+(index??''))||[]),...(phase==='ending'?(byLocation.get('*:ending:')||[]):[])];
   for(const r of candidates){if(!permitted(state,r.when))continue;const result=checks.get(r.id);result.checked++;if(permitted(state,r.require))continue;result.failures++;
    if(!result.witness){let at=k;const path=[];while(at!==null&&path.length<80){const parent=parents.get(at);path.push({scene:JSON.parse(at)[0],viaChoice:parent?.choice??null});at=parent?.key??null;}result.witness={scene:id,phase,index,flags:{...state.flags},traces:[...state.traces],path:path.reverse(),pathTruncated:at!==null};}
   }
  }
  while(cursor<queue.length){if(nodes.size>=cap){truncated=true;break;}const item=queue[cursor++],k=key(item),plan=plans.get(item.id),s=plan.s;let state=item.state;seenScenes.add(item.id);let destinations=[];
   if(rules.length)check(item.id,'entry',null,state,k);
   for(const i of plan.indices){if(rules.length)check(item.id,'before',i,state,k);const effects=plan.effects.get(i);if(effects)state=apply(p,state,effects);if(rules.length)check(item.id,'after',i,state,k);}
   if(rules.length)check(item.id,'exit',null,state,k);
   if(s.choices.length){const choices=s.choices.map((c,index)=>({c,index,r:plan.choices.get(index)})).filter(x=>permitted(state,x.r?.when||[])).map(x=>({index:x.index,target:x.c.target,effects:x.r?.effects||[]}));if(!choices.length)dead.push({scene:item.id,flags:state.flags,traces:state.traces});destinations=choices.map(c=>({id:c.target,state:apply(p,state,c.effects),choice:c.index}));}else if(s.next)destinations=[{id:s.next,state}];else{exits.add(k);endScenes.add(item.id);if(rules.length)check(item.id,'ending',null,state,k);}
   const neighbors=destinations.map(key);nodes.set(k,neighbors);for(const dest of destinations){const next=key(dest);if(!enqueued.has(next)){if(enqueued.size>=cap){truncated=true;continue;}enqueued.add(next);if(rules.length)parents.set(next,{key:k,choice:dest.choice??null});queue.push(dest);}}
  }
  const reverse=new Map();for(const [k,edges] of nodes)for(const next of edges){if(!reverse.has(next))reverse.set(next,[]);reverse.get(next).push(k);}const reach=new Set(exits),work=[...exits];for(let i=0;i<work.length;i++)for(const prev of reverse.get(work[i])||[])if(!reach.has(prev)){reach.add(prev);work.push(prev);}
  return {errors:[],visited:nodes.size,dead,unreachable:truncated?[]:script(p).scenes.filter(s=>!seenScenes.has(s.id)).map(s=>s.id),cycles:truncated?[]:[...new Set([...nodes.keys()].filter(k=>!reach.has(k)).map(k=>JSON.parse(k)[0]))],truncated,continuity:[...checks.values()],fixedEnding:p.fixedEnding?{expected:p.fixedEnding,reached:[...endScenes].sort(),unexpected:[...endScenes].filter(id=>id!==p.fixedEnding).sort(),missing:!truncated&&!endScenes.has(p.fixedEnding),unknown:truncated}:null};
 }
 function py(v){if(typeof v==='string')return JSON.stringify(v);if(typeof v==='boolean')return v?'True':'False';if(typeof v==='number')return String(v);if(v===null)return 'None';if(Array.isArray(v))return '['+v.map(py).join(', ')+']';return '{'+Object.entries(v).map(([k,x])=>py(k)+': '+py(x)).join(', ')+'}';}
 const q=text=>'"'+text.replace(/\\/g,'\\\\').replace(/"/g,'\\"').replace(/\r\n|\r|\n/g,'\\n').replace(/\t/g,' ').replace(/\[/g,'[[').replace(/\{/g,'{{')+'"';
 function predicate(when){const ops={eq:'==',ne:'!=',lt:'<',lte:'<=',gt:'>',gte:'>='};return when.length?when.map(c=>c.kind==='trace'?`(${py(c.actor)} in iwt_logic_traces) ${c.has?'== True':'== False'}`:`iwt_logic_flags[${py(c.flag)}] ${ops[c.op]} ${py(c.value)}`).map(x=>`(${x})`).join(' and '):'True';}
 function effectLines(p,effects,pad){const rows=[];for(const e of effects){if(e.kind==='trace')rows.push(`${pad}$ iwt_logic_traces = tuple(x for x in iwt_logic_traces if x != ${py(e.actor)}) + (${py(e.actor)},)`);else{const f=p.flags.find(x=>x.id===e.flag),val=e.kind==='set'?py(e.value):`min(${f.max}, max(${f.min}, iwt_logic_flags[${py(e.flag)}] + (${py(e.value)})))`;rows.push(`${pad}$ iwt_logic_flags = dict(iwt_logic_flags, **{${py(e.flag)}: ${val}})`);}}return rows;}
 function compile(p,options={}){const directed=options.directed===true;const v=validate(p);if(v.errors.length)throw Error(v.errors.join('\n'));const routes=scan(p);if(routes.dead.length)throw Error('存在條件造成的無選項死路，請先修正。');if(directed&&routes.fixedEnding&&(routes.fixedEnding.missing||routes.fixedEnding.unexpected.length))throw Error('作者指定固定終點未通過');if(directed&&routes.continuity.some(r=>r.severity==='error'&&r.failures))throw Error('作者指定的敘事檢核未通過，請查看路線報告。');if(directed&&routes.truncated)throw Error('路線探索達上限，無法完成隔離排演驗證，請先縮小或核對狀態。');const state=initial(p),out=[directed?'# IWT B21 isolated directed rehearsal. Not for the production game/ directory.':'# IWT B21 logic-only DRAFT. No automatic direction cues or asset packaging.', '# This standalone rehearsal does not replace start, main story or existing IWT state.', 'default iwt_logic_flags = '+py(state.flags),'default iwt_logic_traces = ()','', 'init python:', '    def iwt_logic_tone(base, versions, traces):','        for actor in reversed(traces):','            for item in versions:','                if item["actor"] == actor:','                    return item["text"]','        return base',''];
  for(const [id,name] of Object.entries(p.localization?.castNames||S.CAST))if(id!=='narrator'||directed)out.push(`define iwt_logic_${id} = Character(${id==='narrator'?'None':q(name)}${directed?`, screen="iwt_directed_say", show_actor_key=${py(id)}`:''})`);
  out.push('','label iwt_logic_entry:',`    $ iwt_logic_flags = ${py(state.flags)}`,'    $ iwt_logic_traces = ()');if(directed)out.push('    $ iwt_directed_reset()');if(directed&&options.resume){
   const play=options.resume.play,route=play.route;
   for(const step of route){const prior=scene(p,step.scene);for(const [i,l] of prior.lines.entries()){out.push(...effectLines(p,lineRule(p,prior.id,i)?.effects||[],'    '));out.push(`    $ iwt_directed_replay_page(${py(prior.id)}, ${i})`);}
    if(step.kind==='choice'){const index=prior.choices.findIndex(c=>c.text===step.text&&c.target===step.target);out.push(...effectLines(p,choiceRule(p,prior.id,index)?.effects||[],'    '));}
    out.push(`    $ iwt_directed_route_edge(${py(step.scene)}, ${py(step.kind)}, ${py(step.target)}, ${py(step.text||'')})`);
   }
   for(let i=0;i<play.index;i++){out.push(...effectLines(p,lineRule(p,play.id,i)?.effects||[],'    '));out.push(`    $ iwt_directed_replay_page(${py(play.id)}, ${i})`);}
   out.push(`    $ iwt_directed_resume_target = (${py(play.id)}, ${play.index})`,`    jump iwt_logic_page_${play.id}_${play.index}`,'');
  }else out.push(`    jump iwt_logic_scene_${script(p).entry}`,'');
  for(const s of script(p).scenes){out.push(`label iwt_logic_scene_${s.id}:`);if(directed)out.push(`    jump iwt_logic_page_${s.id}_0`);for(const [i,l] of s.lines.entries()){if(directed)out.push(`label iwt_logic_page_${s.id}_${i}:`);out.push(...effectLines(p,lineRule(p,s.id,i)?.effects||[],'    '));if(directed)out.push(`    $ iwt_directed_enter(${py(s.id)}, ${i})`);out.push('    '+(l.speaker==='narrator'&&!directed?'':`iwt_logic_${l.speaker} `)+q(l.text));if(directed)out.push('    $ iwt_directed_leave()');}
   if(s.choices.length){const rules=s.choices.map((c,i)=>choiceRule(p,s.id,i));const cond=rules.map(r=>predicate(r?.when||[]));out.push(`    if not (${cond.map(x=>`(${x})`).join(' or ')}):`,'        "草稿檢查：沒有可用選項。"');if(directed)out.push('        $ iwt_directed_shutdown()');out.push('        return');
    for(const [i,c] of s.choices.entries())out.push(`    $ iwt_logic_choice_${i} = iwt_logic_tone(${py(c.text)}, ${py(rules[i]?.tones||[])}, iwt_logic_traces)`);
    const adapter=directed?interaction(p,s.id):null;out.push(adapter?`    menu (iwt_interaction=${py(adapter)}):`:'    menu:');for(const [i,c] of s.choices.entries()){out.push(`        "[iwt_logic_choice_${i}!q]"${adapter?` (iwt_index=${i})`:''} if ${cond[i]}:`);out.push(...effectLines(p,rules[i]?.effects||[],'            '));if(directed)out.push(`            $ iwt_directed_route_edge(${py(s.id)}, ${py('choice')}, ${py(c.target)}, ${py(c.text)})`);out.push(`            jump iwt_logic_scene_${c.target}`);}}
   else if(s.next){if(directed)out.push(`    $ iwt_directed_route_edge(${py(s.id)}, ${py('next')}, ${py(s.next)}, ${py('')})`);out.push(`    jump iwt_logic_scene_${s.next}`);}else{if(directed)out.push('    $ iwt_directed_shutdown()');out.push('    return');}out.push('');}
  return out.join('\n');
 }
 return {KIND,SCHEMA,ACTORS,OPS,INTERACTION_KINDS,CONTINUITY_KINDS,CONTINUITY_PHASES,interaction,newInteraction,matchCommand,fresh,parse,validate,initial,apply,permitted,tone,available,afterLines,scan,compile,assignPageIds:p=>S.assignPageIds(script(p)),lineAnchor,choiceAnchor,lineRule,choiceRule,cueRule,cueAnchor,cueRuleCurrent,cuePermitted,script,scene};
});
