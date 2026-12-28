(function(){'use strict';
 const W=IWTWorkspace,L=IWTStory,A=IWTAssets,$=id=>document.getElementById(id);
 const TOOLS={script:['劇本','index.html'],characters:['角色','characters.html'],assets:['素材構圖','assets.html'],timeline:['時間軸','timeline.html'],story:['條件留痕','story.html'],graph:['分支節點','graph.html'],localization:['翻譯校對','localization.html']};
 let w=W.fresh(),catalog=[],tool='',token='',ready=false,dirty=false,waiting=false;
 const msg=text=>$('status').textContent=text;
 const name=()=>w.title;
 function download(filename,data){const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)+'\n'],{type:'application/json;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),500);}
 function update(){
  $('title').value=name();const script=L.script(w.logic);$('summary').textContent=script.scenes.length+' 場｜'+script.scenes.reduce((n,s)=>n+s.lines.length,0)+' 頁｜'+w.profiles.characters.length+' 角色｜'+w.logic.direction.compositions.length+' 構圖｜'+w.translations.length+' 譯表'+(catalog.length?'｜'+catalog.length+' 素材清單':'');
  let v;try{v=W.validate(w,catalog);$('report').textContent=[...v.errors.map(x=>'✗ '+x),...v.warnings.map(x=>'△ '+x)].join('\n')||'✓ 無資料錯誤';$('build').disabled=!!v.logicErrors.length;}catch(e){$('report').textContent=e.message;$('build').disabled=true;}
  $('validation').querySelector('summary').textContent='專案檢查'+(v?'：'+v.errors.length+' 錯誤，'+v.warnings.length+' 提示':'');
  const lang=$('lang'),old=lang.value;lang.replaceChildren(new Option('新語系',''));for(const t of w.translations)lang.add(new Option(t.targetLanguage,t.targetLanguage));if([...lang.options].some(o=>o.value===old))lang.value=old;
  for(const b of $('tabs').children)b.setAttribute('aria-pressed',String(b.dataset.tool===tool));
  $('collect').disabled=!ready||waiting;
 }
 function send(type,payload){$('frame').contentWindow.postMessage({kind:'iwt-workspace-bridge',token,name:type,payload},'*');}
 function discardTool(){return !tool||confirm('切換將關閉目前工具。未按「帶回」的變更不會儲存在工作區，確定切換？');}
 function closeTool(){tool='';ready=false;waiting=false;token='';const f=$('frame');f.hidden=true;f.removeAttribute('src');$('active').textContent='選擇工具，變更先帶回才進入共同工作區。';}
 function openTool(id){
  if(!discardTool())return;closeTool();const bytes=crypto.getRandomValues(new Uint8Array(16));token=Array.from(bytes,x=>x.toString(16).padStart(2,'0')).join('');tool=id;const f=$('frame');f.hidden=false;f.src=TOOLS[id][1]+'?workspace='+token;$('active').textContent='正在開啟：'+TOOLS[id][0];update();
 }
 window.addEventListener('message',e=>{
  if(!tool||e.source!==$('frame').contentWindow||(location.protocol!=='file:'&&e.origin!==location.origin))return;
  const d=e.data;if(!d||d.kind!=='iwt-workspace-bridge'||d.token!==token)return;
  try{
   if(d.name==='ready'){const data=tool==='timeline'?{direction:W.snapshot(w,'timeline'),logic:W.snapshot(w,'story')}:W.snapshot(w,tool,$('lang').value);send('load',data);}
   else if(d.name==='loaded'){ready=true;$('active').textContent=TOOLS[tool][0]+'：已載入共同資料，編輯後按「帶回」。';update();}
   else if(d.name==='snapshot'&&waiting){const next=W.accept(w,tool,d.payload);w=next;dirty=true;waiting=false;send('saved');msg('已帶回 '+TOOLS[tool][0]+'；仍需匯出工作區檔。');update();}
   else if(d.name==='navigate'){if(d.tool==='workspace'){if(discardTool()){closeTool();update();}}else if(TOOLS[d.tool])openTool(d.tool);}
   else if(d.name==='error'){waiting=false;msg('工具錯誤：'+d.message);update();}
  }catch(err){waiting=false;msg('未修改工作區：'+err.message);update();}
 });
 function canReplace(){return (!dirty||confirm('工作區尚未匯出，確定替換？'))&&discardTool();}
 function replace(next){closeTool();w=next;dirty=false;update();msg('已載入獨立工作區。');}
 async function read(input,callback){const f=input.files[0];input.value='';if(!f)return;try{if(f.size>20*1024*1024)throw Error('檔案超過 20 MiB');await callback(await f.text());}catch(e){msg(e.message);}}
 for(const [id,[label]] of Object.entries(TOOLS)){const b=document.createElement('button');b.textContent=label;b.dataset.tool=id;b.onclick=()=>openTool(id);$('tabs').append(b);}
 $('collect').onclick=()=>{if(!ready||waiting)return;waiting=true;const activeToken=token;send('collect');update();setTimeout(()=>{if(waiting&&token===activeToken){waiting=false;msg('工具未回應，請留在目前頁面重試。');update();}},4000);};
 $('title').oninput=()=>{w.title=$('title').value;dirty=true;};
 $('new').onclick=()=>{if(canReplace())replace(W.fresh());};
 $('load').onclick=()=>{if(canReplace())$('file').click();};$('file').onchange=()=>read($('file'),s=>replace(W.parse(s)));
 $('load-logic').onclick=()=>{if(canReplace())$('logic-file').click();};$('logic-file').onchange=()=>read($('logic-file'),s=>replace(W.fresh(L.parse(s))));
 $('opening').onclick=()=>{if(canReplace())replace(W.fresh(L.fresh(IWTOpeningReference)));};
 $('save').onclick=()=>{download('IWT-workspace.json',w);dirty=false;msg('已匯出目前帶回的資料。');};
 $('build').onclick=()=>{try{download('IWT-story-logic.json',W.buildable(w,catalog));msg('已匯出獨立可建置副本，正式遊戲未改。');}catch(e){msg(e.message);}};
 $('seed-profiles').onclick=()=>{if(['characters','assets'].includes(tool)){msg('請先帶回並切離目前角色或構圖工具，避免覆蓋本機配置。');return;}try{const merged=W.mergeProfiles(w,IWTApprovedProfiles);w=merged.workspace;dirty||=!!merged.added.length;update();msg('加入 '+merged.added.length+' 角色配置；保留 '+merged.skipped.length+' 個既有角色。未核定的差分或頭像不會補造。');}catch(e){msg(e.message);}};
 $('catalog').onclick=()=>$('catalog-file').click();$('catalog-file').onchange=()=>read($('catalog-file'),s=>{catalog=A.parseCatalog(s);update();msg('唯讀素材清單已載入，不會寫回或保存在工作區。');});
 $('attach-layout').onclick=()=>{if(['timeline','story','graph'].includes(tool)){msg('請先帶回並切到其他工具，避免開啟的劇情或時間軸覆蓋新的構圖。');return;}try{w=W.addLayout(w,$('layout-id').value.trim());dirty=true;update();msg('構圖已加入共同時間軸；尚未插入任何正式鏡頭。');}catch(e){msg(e.message);}};
 window.addEventListener('beforeunload',e=>{if(dirty||tool){e.preventDefault();e.returnValue='';}});update();
})();
