/* Portable semantic progress from author preview. Never loads Ren'Py pickle saves. */
(function(root,factory){const api=typeof module==='object'&&module.exports?factory(require('./story-core.js')):factory(root.IWTStory);if(typeof module==='object'&&module.exports)module.exports=api;else root.IWTCheckpoint=api;})(typeof globalThis!=='undefined'?globalThis:this,function(L){
 'use strict';const KIND='iwt-portable-checkpoint',clone=x=>JSON.parse(JSON.stringify(x));
 const id=x=>typeof x==='string'&&/^[a-z][a-z0-9_]{0,39}$/.test(x),text=x=>typeof x==='string'&&x.length<=30000;
 const sceneKey=x=>x===null||x===undefined||typeof x==='string'&&/^s_[0-9a-f]{32}$/.test(x);
 const sameState=(a,b)=>JSON.stringify(Object.entries(a.flags).sort())===JSON.stringify(Object.entries(b.flags).sort())&&JSON.stringify(a.traces)===JSON.stringify(b.traces);
 function parse(raw){if(typeof raw!=='string'||raw.length>2*1024*1024)throw Error('進度資料過大');const c=JSON.parse(raw);
  if(!c||c.kind!==KIND||c.schema!==1||!id(c.entry)||!id(c.scene)||!sceneKey(c.entryKey)||!sceneKey(c.sceneKey)||!Array.isArray(c.route)||c.route.length>1000||!c.page||!Number.isInteger(c.page.index)||c.page.index<0||!id(c.page.speaker)||!text(c.page.text)||!(c.page.id===null||typeof c.page.id==='string'&&/^p_[0-9a-f]{32}$/.test(c.page.id))||!c.state||!c.state.flags||typeof c.state.flags!=='object'||Array.isArray(c.state.flags)||Object.entries(c.state.flags).length>40||Object.entries(c.state.flags).some(([k,v])=>!id(k)||!(typeof v==='boolean'||Number.isInteger(v)&&Math.abs(v)<=999))||!Array.isArray(c.state.traces)||c.state.traces.length>5||new Set(c.state.traces).size!==c.state.traces.length||c.state.traces.some(x=>!L.ACTORS.includes(x)))throw Error('進度格式不支援');
  for(const r of c.route)if(!r||!id(r.scene)||!id(r.target)||!sceneKey(r.sceneKey)||!sceneKey(r.targetKey)||!['next','choice'].includes(r.kind)||r.kind==='choice'&&!text(r.text))throw Error('進度路線格式無效');
  return c;
 }
 function capture(p,play){const s=L.scene(p,play?.id),line=s?.lines[play?.index];if(!line)throw Error('只可在正文台詞頁保存可攜進度');return parse(JSON.stringify({kind:KIND,schema:1,entry:L.script(p).entry,entryKey:L.scene(p,L.script(p).entry)?.sceneKey||null,scene:s.id,sceneKey:s.sceneKey||null,page:{id:line.pageId||null,index:play.index,speaker:line.speaker,text:line.text},route:(play.route||[]).map(r=>({...r,sceneKey:L.scene(p,r.scene)?.sceneKey||null,targetKey:L.scene(p,r.target)?.sceneKey||null})),state:clone(play.state)}));}
 function replay(p,checkpoint){const c=parse(JSON.stringify(checkpoint)),v=L.validate(p);if(v.errors.length)throw Error('新版本資料尚未通過：'+v.errors.join('；'));
  const warnings=[],replayed=[];let scene=L.script(p).entry,state=L.initial(p);
  function resolve(old,key){if(!key)return old;const matches=L.script(p).scenes.filter(s=>s.sceneKey===key);if(matches.length!==1)throw Error('舊場次穩定 ID 缺失或不唯一：'+old);const current=matches[0].id;if(current!==old&&!warnings.includes('場次 ID 已改名：'+old+' → '+current))warnings.push('場次 ID 已改名：'+old+' → '+current);return current;}
  if(scene!==resolve(c.entry,c.entryKey))throw Error('入口場次已改，勿猜測跨版本路線');
  function advanceAll(s){return L.afterLines(p,s,state);}
  for(const r of c.route){const from=resolve(r.scene,r.sceneKey),target=resolve(r.target,r.targetKey);if(from!==scene)throw Error('路線場次不連續：'+r.scene);const s=L.scene(p,scene);if(!s)throw Error('舊路線場次已不存在：'+scene);state=advanceAll(s.id);
   if(r.kind==='next'){if(s.choices.length||s.next!==target)throw Error('接續場次已變更：'+scene);}
   else{const matches=s.choices.map((x,index)=>({x,index})).filter(({x})=>x.target===target&&x.text===r.text);if(matches.length!==1)throw Error('舊選項缺失或不唯一：'+scene);const chosen=L.available(p,scene,state).find(x=>x.index===matches[0].index);if(!chosen)throw Error('舊選項在新狀態無法使用：'+scene);state=L.apply(p,state,chosen.effects);}
   replayed.push({...r,scene:from,target});scene=target;
  }
  if(scene!==resolve(c.scene,c.sceneKey))throw Error('路線不能抵達舊進度場次');const s=L.scene(p,scene);if(!s)throw Error('進度場次不存在');
  const matches=s.lines.map((l,index)=>({l,index})).filter(({l})=>c.page.id?l.pageId===c.page.id:l.speaker===c.page.speaker&&l.text===c.page.text);
  if(matches.length!==1)throw Error('頁面已移除、識別碼失效或原文字不唯一，需人工核對；不猜測');
  const {l,index}=matches[0];if(l.speaker!==c.page.speaker||l.text!==c.page.text)warnings.push('同一穩定 ID 的正文或發言人已修改，須作者明確核對');
  if(index!==c.page.index)warnings.push('頁面順序已變更：'+(c.page.index+1)+' → '+(index+1));
  for(let i=0;i<=index;i++)state=L.apply(p,state,L.lineRule(p,scene,i)?.effects||[]);
  if(!sameState(c.state,state))throw Error('重放後旗標或留痕與原進度不同，禁止自動遷移；請由作者調整路線／存檔規則');
  return {play:{id:scene,index,state,route:replayed},warnings,compatible:true,nativeSaveCopied:false};
 }
 return {KIND,parse,capture,replay};
});
