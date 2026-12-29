(function(){'use strict';
 const W=IWTWorkspace,L=IWTStory,A=IWTAssets,R=IWTRecovery,$=id=>document.getElementById(id);
 const TOOLS={script:['劇本','index.html'],characters:['角色','characters.html'],assets:['素材構圖','assets.html'],timeline:['時間軸','timeline.html'],story:['條件留痕','story.html'],graph:['分支節點','graph.html'],localization:['翻譯校對','localization.html']};
 let w=W.fresh(),catalog=[],tool='',token='',ready=false,dirty=false,pending=null,seq=0,queued=null,changeTimer=0,backupTimer=0,lastSnapshot=null,db=null,writeQueue=Promise.resolve();
 const msg=text=>$('status').textContent=text;
 const recoveryMsg=text=>$('recovery-status').textContent=text;
 const name=()=>w.title;
 function download(filename,data){const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)+'\n'],{type:'application/json;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),500);}
 function update(){
  $('title').value=name();const script=L.script(w.logic);$('summary').textContent=script.scenes.length+' 場｜'+script.scenes.reduce((n,s)=>n+s.lines.length,0)+' 頁｜'+w.profiles.characters.length+' 角色｜'+w.logic.direction.compositions.length+' 構圖｜'+w.translations.length+' 譯表'+(catalog.length?'｜'+catalog.length+' 素材清單':'');
  let v;try{v=W.validate(w,catalog);$('report').textContent=[...v.errors.map(x=>'✗ '+x),...v.warnings.map(x=>'△ '+x)].join('\n')||'✓ 無資料錯誤';$('build').disabled=!!v.logicErrors.length;}catch(e){$('report').textContent=e.message;$('build').disabled=true;}
  $('validation').querySelector('summary').textContent='專案檢查'+(v?'：'+v.errors.length+' 錯誤，'+v.warnings.length+' 提示':'');
  const lang=$('lang'),old=lang.value;lang.replaceChildren(new Option('新語系',''));for(const t of w.translations)lang.add(new Option(t.targetLanguage,t.targetLanguage));if([...lang.options].some(o=>o.value===old))lang.value=old;
  for(const b of $('tabs').children)b.setAttribute('aria-pressed',String(b.dataset.tool===tool));
  $('collect').disabled=!ready||!!pending;
 }
 async function refreshHistory(){if(!db)return;const rows=await R.list(db),sel=$('recovery-list'),old=sel.value;sel.replaceChildren(new Option('選擇復原快照',''));for(const record of rows){const date=new Date(record.time).toLocaleString();sel.add(new Option(date+'｜'+record.title+'｜'+record.reason,record.id));}if(old&&[...sel.options].some(x=>x.value===old))sel.value=old;else if(rows.length)sel.value=String(rows[0].id);$('recover').disabled=!sel.value;}
 function persist(reason='自動復原'){
  clearTimeout(backupTimer);if(!db){recoveryMsg('本機自動儲存不可用；請匯出 JSON 備份。');return Promise.resolve(false);}
  const raw=JSON.stringify(w);
  writeQueue=writeQueue.catch(()=>{}).then(async()=>{try{W.parse(raw);await R.write(db,raw,reason);await refreshHistory();recoveryMsg('已存本機復原快照 '+new Date().toLocaleTimeString()+'；仍建議匯出 JSON。');return true;}catch(err){recoveryMsg('本機復原儲存失敗：'+err.message+'；請匯出 JSON。');return false;}});
  return writeQueue;
 }
 function changed(reason){dirty=true;clearTimeout(backupTimer);backupTimer=setTimeout(()=>persist(reason),400);}
 function send(type,payload){$('frame').contentWindow.postMessage({kind:'iwt-workspace-bridge',token,name:type,payload},'*');}
 function closeTool(){clearTimeout(changeTimer);lastSnapshot=null;tool='';ready=false;pending=null;queued=null;token='';const f=$('frame');f.hidden=true;f.removeAttribute('src');$('active').textContent='選擇工具，編輯後自動帶回。';}
 function loadTool(id){
  closeTool();const bytes=crypto.getRandomValues(new Uint8Array(16));token=Array.from(bytes,x=>x.toString(16).padStart(2,'0')).join('');tool=id;const f=$('frame');f.hidden=false;f.src=TOOLS[id][1]+'?workspace='+token;$('active').textContent='正在開啟：'+TOOLS[id][0];update();
 }
 function collect(mode='auto',after=null){
  if(!tool){after?.();return;}
  if(!ready){if(after)msg('目前工具尚未完成載入，請稍候再試。');return;}
  if(pending){if(mode!=='auto')queued={mode,after};return;}
  pending={request:++seq,mode,after};const current=pending;send('collect',{request:current.request,flush:mode!=='auto'});$('collect').disabled=true;
  setTimeout(()=>{if(pending===current){pending=null;queued=null;msg('工具未回應；目前畫面仍保留，請重試帶回。');update();}},4000);
 }
 function flush(after){collect('flush',after);}
 function openTool(id){if(tool===id)return;flush(()=>loadTool(id));}
 function complete(current,ok){pending=null;$('collect').disabled=!ready;if(ok&&current.after)current.after();if(queued){const q=queued;queued=null;if(ok)collect(q.mode,q.after);}}
 window.addEventListener('message',e=>{
  if(!tool||e.source!==$('frame').contentWindow||(location.protocol!=='file:'&&e.origin!==location.origin))return;
  const d=e.data;if(!d||d.kind!=='iwt-workspace-bridge'||d.token!==token)return;
  try{
   if(d.name==='ready'){const data=tool==='timeline'?{direction:W.snapshot(w,'timeline'),logic:W.snapshot(w,'story')}:W.snapshot(w,tool,$('lang').value);send('load',data);}
   else if(d.name==='loaded'){ready=true;$('active').textContent=TOOLS[tool][0]+'：已載入共同資料，編輯後自動帶回。';update();}
   else if(d.name==='changed'){clearTimeout(changeTimer);changeTimer=setTimeout(()=>collect('auto'),350);}
   else if(d.name==='snapshot'&&pending&&d.request===pending.request){
    const current=pending;
    // An empty localization editor has no draft, and is safe to leave.
    if(tool==='localization'&&!d.payload?.table){if(current.mode==='manual')msg('尚未建立翻譯表。');complete(current,true);return;}
    const raw=JSON.stringify(d.payload);
    if(raw!==lastSnapshot){const next=W.accept(w,tool,d.payload);lastSnapshot=raw;if(JSON.stringify(next)!==JSON.stringify(w)){w=next;changed(TOOLS[tool][0]);update();}}
    send('saved',{revision:d.revision});
    if(current.mode==='manual')msg('已帶回 '+TOOLS[tool][0]+'；可匯出工作區檔。');
    complete(current,true);
   }
   else if(d.name==='navigate'){if(d.tool==='workspace')flush(()=>{closeTool();update();});else if(TOOLS[d.tool])openTool(d.tool);}
   else if(d.name==='error'){if(pending&&d.request===pending.request){const current=pending;msg('工具錯誤：'+d.message+'；目前工作保留。');complete(current,false);}else msg('工具錯誤：'+d.message);}
  }catch(err){const current=pending;msg('未修改工作區：'+err.message+'；請先修正目前工具。');if(current)complete(current,false);}
 });
 function replace(next){closeTool();w=next;dirty=false;update();msg('已載入獨立工作區。');}
 function replaceAfter(next){flush(()=>{if(!dirty){replace(next);return;}if(dirty&&!confirm('目前工作區有未匯出的修改。先保留本機復原快照，再切換？'))return;const previous=JSON.stringify(w);persist('切換前備份').then(ok=>{if(!ok&&dirty){msg('備份未成功，請先匯出 JSON 再切換。');return;}if(JSON.stringify(w)!==previous){msg('切換期間工作區已修改，請重新操作。');return;}replace(next);});});}
 async function read(input,callback){const f=input.files[0];input.value='';if(!f)return;try{if(f.size>20*1024*1024)throw Error('檔案超過 20 MiB');await callback(await f.text());}catch(e){msg(e.message);}}
 for(const [id,[label]] of Object.entries(TOOLS)){const b=document.createElement('button');b.textContent=label;b.dataset.tool=id;b.onclick=()=>openTool(id);$('tabs').append(b);}
 $('collect').onclick=()=>collect('manual');
 $('title').oninput=()=>{w.title=$('title').value;changed('工作區名稱');};
 $('new').onclick=()=>replaceAfter(W.fresh());
 $('load').onclick=()=>$('file').click();$('file').onchange=()=>read($('file'),s=>replaceAfter(W.parse(s)));
 $('load-logic').onclick=()=>$('logic-file').click();$('logic-file').onchange=()=>read($('logic-file'),s=>replaceAfter(W.fresh(L.parse(s))));
 $('opening').onclick=()=>replaceAfter(W.fresh(L.fresh(IWTOpeningReference)));
 $('save').onclick=()=>flush(()=>{download('IWT-workspace.json',w);dirty=false;persist('手動匯出');msg('已匯出目前完整工作區資料。');});
 $('build').onclick=()=>flush(()=>{try{download('IWT-story-logic.json',W.buildable(w,catalog));msg('已匯出獨立可建置副本，正式遊戲未改。');}catch(e){msg(e.message);}});
 $('seed-profiles').onclick=()=>{if(['characters','assets'].includes(tool)){msg('請先切離目前角色或構圖工具，避免覆蓋本機配置。');return;}try{const merged=W.mergeProfiles(w,IWTApprovedProfiles);w=merged.workspace;if(merged.added.length)changed('角色配置');update();msg('加入 '+merged.added.length+' 角色配置；保留 '+merged.skipped.length+' 個既有角色。未核定的差分或頭像不會補造。');}catch(e){msg(e.message);}};
 $('apply-proportions').onclick=()=>{if(tool==='characters'||tool==='assets'){msg('請先切離角色或構圖工具，再套用總監基準。');return;}if(!confirm('只更新已存在六人身高及兩欄頭身原值？原圖、筆記、差分、構圖像素和腳底不改。'))return;const r=W.applyProportions(w,IWTApprovedProfiles);w=r.workspace;if(r.updated.length)changed('總監比例基準');update();msg('身高／頭身已套用 '+r.updated.length+' 角色；其他配置保留。');};
 $('catalog').onclick=()=>$('catalog-file').click();$('catalog-file').onchange=()=>read($('catalog-file'),s=>{catalog=A.parseCatalog(s);update();msg('唯讀素材清單已載入，不會寫回或保存在工作區。');});
 $('attach-layout').onclick=()=>{if(['timeline','story','graph'].includes(tool)){msg('請先切到其他工具，避免開啟的劇情或時間軸覆蓋新的構圖。');return;}flush(()=>{try{w=W.addLayout(w,$('layout-id').value.trim());changed('加入構圖');update();msg('構圖已加入共同時間軸；尚未插入任何正式鏡頭。');}catch(e){msg(e.message);}});};
 $('checkpoint').onclick=()=>flush(()=>persist('作者快照'));
 $('recovery-list').onchange=()=>$('recover').disabled=!$('recovery-list').value;
 $('recover').onclick=async()=>{const id=$('recovery-list').value;if(!db||!id)return;try{const raw=await R.read(db,id);if(!raw)throw Error('復原快照已不存在');const next=W.parse(raw);if(confirm('復原選定快照？目前內容會先保留，原稿與已匯出 JSON 不變。'))replaceAfter(next);}catch(e){msg('復原失敗：'+e.message+'；目前工作區未修改。');}};
 Promise.resolve().then(()=>R.open(window.indexedDB,location.protocol==='file:'?window.localStorage:null,location.protocol==='file:'?location.pathname:null)).then(async x=>{db=x;await refreshHistory();recoveryMsg('本機復原已啟用；最多 '+R.LIMIT+' 份快照可手動復原（容量不足時保留較新的快照）。');if(dirty)persist();}).catch(e=>recoveryMsg('本機復原不可用：'+e.message+'；請匯出 JSON。'));
 // Poll also catches programmatic editor changes that do not emit DOM input.
 setInterval(()=>{if(tool&&ready&&!pending)collect('auto');},1800);
 window.addEventListener('beforeunload',e=>{if(dirty||tool){e.preventDefault();e.returnValue='';}});
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&dirty)persist('背景暫存');});
 update();
})();
