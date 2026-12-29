/* All draft text stays in memory or explicit JSON downloads. No network. */
(() => {
  'use strict';
  const C=window.IWTEditor, $=id=>document.getElementById(id);
  let project=C.fresh(), selected=project.entry, preview=null, dirty=false;
  const el=(tag, text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;};
  const btn=(text,fn)=>{const b=el('button',text);b.type='button';b.addEventListener('click',fn);return b;};
  const current=()=>project.scenes.find(s=>s.id===selected);
  const targets=(node,value,empty)=>{
    node.replaceChildren();
    if(empty!==null) {const o=el('option',empty);o.value='';node.append(o);}
    for(const s of project.scenes){const o=el('option',`${s.title||s.id} (${s.id})`);o.value=s.id;node.append(o);}
    if(value&&!project.scenes.some(s=>s.id===value)){const o=el('option',`缺少：${value}`);o.value=value;node.append(o);}
    node.value=value;
  };
  function updateCheck(){const v=C.validate(project), box=$('validation');box.replaceChildren();
    for(const msg of v.errors){const p=el('p',msg);p.className='error';box.append(p);}
    for(const msg of v.warnings){const p=el('p',msg);p.className='warn';box.append(p);}
    if(!v.errors.length&&!v.warnings.length){const p=el('p','✓ 場次、路徑及台詞檢查通過');p.className='ok';box.append(p);}
    $('export').disabled=!!v.errors.length;
    $('code').textContent=v.errors.length?'修正錯誤後才可生成。':C.compile(project);
    return v;
  }
  function edited(){dirty=true;preview=null;showPreview();updateCheck();}
  function list(){ $('title').value=project.title;targets($('entry'),project.entry,null);$('scenes').replaceChildren();
    for(const s of project.scenes){const b=btn(`${s.title||s.id}  ·  ${s.id}`,()=>{selected=s.id;render();});b.className='scene-button'+(s.id===selected?' active':'');$('scenes').append(b);}
  }
  function reorder(list,i,d){if(i+d<0||i+d>=list.length)return;[list[i],list[i+d]]=[list[i+d],list[i]];edited();render();}
  function render(){list();const s=current();if(!s)return;
    $('id').value=s.id;$('scene-title').value=s.title;$('scene-key').textContent=s.sceneKey||'';$('delete-scene').disabled=project.scenes.length===1;
    $('lines').replaceChildren();
    s.lines.forEach((l,i)=>{const row=el('div');row.className='item';const speaker=el('select');speaker.setAttribute('aria-label',`第 ${i+1} 句角色`);
      for(const [id,name] of Object.entries(C.CAST)){const o=el('option',name);o.value=id;speaker.append(o);}speaker.value=l.speaker;speaker.onchange=()=>{l.speaker=speaker.value;edited();};
      const text=el('textarea');text.setAttribute('aria-label',`第 ${i+1} 句內容`);text.value=l.text;text.oninput=()=>{l.text=text.value;edited();};
      const controls=el('div');controls.className='controls';controls.append(btn('↑',()=>reorder(s.lines,i,-1)),btn('↓',()=>reorder(s.lines,i,1)),btn('移除',()=>{s.lines.splice(i,1);edited();render();}));if(l.pageId)controls.append(el('small',l.pageId));row.append(speaker,text,controls);$('lines').append(row);
    });
    $('choices').replaceChildren();
    s.choices.forEach((c,i)=>{const row=el('div');row.className='item choice';const text=el('input');text.setAttribute('aria-label',`第 ${i+1} 個選項文字`);text.value=c.text;text.oninput=()=>{c.text=text.value;edited();};
      const target=el('select');target.setAttribute('aria-label',`第 ${i+1} 個選項去向`);targets(target,c.target,'選擇去向');target.onchange=()=>{c.target=target.value;edited();};row.append(text,target,btn('移除',()=>{s.choices.splice(i,1);edited();render();}));$('choices').append(row);
    });
    targets($('next'),s.next,'收尾');$('next').disabled=!!s.choices.length;updateCheck();showPreview();
  }
  function showPreview(){const actions=$('preview-actions');actions.replaceChildren();if(!preview){$('speaker').textContent='閱讀預覽';$('text').textContent='按「從入口試讀」檢查劇本順序。';$('preview-position').textContent='預覽不寫正式存檔。';return;}
    const s=project.scenes.find(s=>s.id===preview.scene);if(!s){preview=null;showPreview();return;}
    $('preview-position').textContent=`${s.title||s.id} · ${Math.min(preview.line+1,s.lines.length)}/${s.lines.length}`;
    if(preview.line<s.lines.length){const l=s.lines[preview.line];$('speaker').textContent=C.CAST[l.speaker];$('text').textContent=l.text;actions.append(btn('下一句',()=>{preview.line++;showPreview();}));return;}
    $('speaker').textContent='選擇';$('text').textContent=s.choices.length?'選擇下一步。':s.next?'進入下一場。':'草稿閱讀結束。';
    const jump=id=>{preview={scene:id,line:0};showPreview();};
    if(s.choices.length)for(const c of s.choices)actions.append(btn(c.text,()=>jump(c.target)));
    else if(s.next)actions.append(btn('繼續',()=>jump(s.next)));else actions.append(btn('重新試讀',startPreview));
  }
  function startPreview(){const v=updateCheck();if(v.errors.length){alert('請先修正自動檢查中的錯誤。');return;}preview={scene:project.entry,line:0};showPreview();}
  function download(name,type,text){const url=URL.createObjectURL(new Blob([text],{type}));const a=el('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
  $('title').oninput=()=>{project.title=$('title').value;edited();};$('entry').onchange=()=>{project.entry=$('entry').value;edited();};
  $('scene-title').oninput=()=>{current().title=$('scene-title').value;edited();list();};
  $('id').onchange=()=>{const value=$('id').value;const s=current();if(value===s.id)return;if(!/^[a-z][a-z0-9_]{0,39}$/.test(value)||project.scenes.some(x=>x.id===value)){alert('ID 必須是唯一的小寫英數底線字串，並以字母起頭。');$('id').value=s.id;return;}const old=s.id;s.id=value;selected=value;if(project.entry===old)project.entry=value;for(const x of project.scenes){if(x.next===old)x.next=value;for(const c of x.choices)if(c.target===old)c.target=value;}edited();render();};
  $('next').onchange=()=>{current().next=$('next').value;edited();};
  $('add-scene').onclick=()=>{let i=project.scenes.length+1;while(project.scenes.some(s=>s.id===`scene_${i}`))i++;const id=`scene_${i}`;project.scenes.push({id,title:`場次 ${i}`,lines:[{speaker:'narrator',text:''}],choices:[],next:''});selected=id;if(project.stablePages)C.assignPageIds(project);edited();render();};
  $('delete-scene').onclick=()=>{if(project.scenes.length===1||!confirm('刪除這個草稿場次？指向它的路徑會保留為待修正的錯誤。'))return;project.scenes=project.scenes.filter(s=>s.id!==selected);if(project.entry===selected)project.entry=project.scenes[0].id;selected=project.scenes[0].id;edited();render();};
  $('stable-pages').onclick=()=>{try{C.assignPageIds(project);edited();render();}catch(e){alert(e.message);}};
  $('add-line').onclick=()=>{current().lines.push({speaker:'narrator',text:''});if(project.stablePages)C.assignPageIds(project);edited();render();};
  $('add-choice').onclick=()=>{const s=current();if(s.next&&!confirm('新增選項會清除原本的直接下一場，繼續嗎？'))return;s.next='';s.choices.push({text:'',target:''});edited();render();};
  $('restart').onclick=startPreview;
  $('new').onclick=()=>{if(dirty&&!confirm('目前草稿尚未匯出，確定開新草稿？'))return;project=C.fresh();selected=project.entry;preview=null;dirty=false;render();};
  $('open').onclick=()=>{if(!dirty||confirm('目前草稿尚未匯出，確定載入其他草稿？'))$('file').click();};
  $('file').onchange=async()=>{const file=$('file').files[0];if(!file)return;try{if(file.size>5*1024*1024)throw Error('草稿過大');const loaded=C.parse(await file.text());project=loaded;selected=project.scenes.some(s=>s.id===project.entry)?project.entry:project.scenes[0].id;preview=null;dirty=false;render();}catch(e){alert(`無法載入：${e.message}`);}finally{$('file').value='';}};
  $('save').onclick=()=>{download('IWT-editor-draft.json','application/json',JSON.stringify(project,null,2)+'\n');dirty=false;};
  $('export').onclick=()=>{const v=updateCheck();if(v.errors.length)return;if(v.warnings.length&&!confirm('仍有路徑警告，確認匯出供審核？'))return;download('iwt_editor_draft.rpy','text/plain;charset=utf-8',C.compile(project));};
  // Manuscript is an explicitly adopted draft; no automatic edits to author source.
  const M=window.IWTManuscript;let manuscriptCandidate=null,manuscriptSource='',fileWarnings=[],fileRevision=0;
  function manuscriptChanged(){manuscriptCandidate=null;$('manuscript-adopt').disabled=true;$('manuscript-result').textContent='';}
  $('manuscript-open').onclick=()=>{$('manuscript-dialog').showModal();manuscriptChanged();};
  $('manuscript-cancel').onclick=()=>$('manuscript-dialog').close();
  ['manuscript-mode','manuscript-title','manuscript-text'].forEach(id=>$(id).addEventListener('input',manuscriptChanged));
  $('manuscript-file-btn').onclick=()=>$('manuscript-file').click();
  $('manuscript-text').addEventListener('input',()=>{fileRevision++;});
  $('manuscript-file').onchange=async()=>{const f=$('manuscript-file').files[0];$('manuscript-file').value='';if(!f)return;const revision=++fileRevision;manuscriptChanged();$('manuscript-source').textContent='正在讀取本機手稿…';try{
    const word=/\.docx$/i.test(f.name);if(f.size>(word?20:5)*1024*1024)throw Error('手稿超過容量上限（DOCX 20 MiB，文字 5 MiB）');
    const data=word?await window.IWTDocx.read(await f.arrayBuffer()):{text:await f.text(),warnings:[]};if(revision!==fileRevision)return;
    manuscriptSource=f.name;fileWarnings=data.warnings||[];$('manuscript-text').value=data.text;$('manuscript-title').value=f.name.replace(/\.[^.]+$/,'');
    $('manuscript-mode').value=data.text.replace(/^\uFEFF/,'').startsWith(M.HEADER)?'structured':'plain';manuscriptChanged();
    $('manuscript-source').textContent=word?'Word 正文 '+data.paragraphCount+' 段；原檔未改。'+(fileWarnings.length?' ⚠ '+fileWarnings.join('；'):''):'已讀取本機文字，原檔未改。';
  }catch(e){if(revision!==fileRevision)return;manuscriptSource='';fileWarnings=[];$('manuscript-text').value='';$('manuscript-source').textContent='讀取失敗：'+e.message;manuscriptChanged();}};
  $('manuscript-template').onclick=()=>{fileRevision++;manuscriptSource='';fileWarnings=[];$('manuscript-source').textContent='格式範例（非正篇）';$('manuscript-mode').value='structured';$('manuscript-text').value=M.exportText(M.paragraphs('測試範例第一頁。\n\n測試範例第二頁。','格式範例（非正篇）'));manuscriptChanged();};
  $('manuscript-preview').onclick=()=>{manuscriptChanged();try{
    const raw=$('manuscript-text').value,mode=$('manuscript-mode').value,title=$('manuscript-title').value;
    manuscriptCandidate=mode==='structured'?M.readText(raw):mode==='v6'?M.v6(raw,title,manuscriptSource):M.paragraphs(raw,title);
    if(fileWarnings.length){const info=manuscriptCandidate.manuscriptImport||{schema:1,kind:'word-text-review',sourceName:manuscriptSource,notes:[],warnings:[]};info.warnings=[...fileWarnings,...info.warnings];manuscriptCandidate.manuscriptImport=info;}
    const p=manuscriptCandidate,v=C.validate(p),notes=p.manuscriptImport?.notes||[],warnings=[...v.warnings,...(p.manuscriptImport?.warnings||[])];
    $('manuscript-result').textContent='✓ '+p.scenes.length+' 場／'+p.scenes.reduce((n,s)=>n+s.lines.length,0)+' 頁／'+p.scenes.reduce((n,s)=>n+s.choices.length,0)+' 選項／'+notes.length+' 備忘\n首段：'+p.scenes[0].lines[0].text.slice(0,250)+(warnings.length?'\n⚠ '+warnings.join('\n'):'')+(notes.length?'\n待核對舞台備忘（不自動播放）：\n'+notes.map(n=>n.scene+'／第 '+n.paragraph+' 段：'+n.source).join('\n'):'');$('manuscript-adopt').disabled=false;
  }catch(e){manuscriptCandidate=null;$('manuscript-result').textContent=e.message;}};
  $('manuscript-adopt').onclick=()=>{if(!manuscriptCandidate)return;if(dirty&&!confirm('目前劇本尚未儲存，確定以匯入副本取代這個草稿？'))return;project=manuscriptCandidate;selected=project.entry;preview=null;dirty=true;$('manuscript-dialog').close();render();manuscriptChanged();};
  $('manuscript-export').onclick=()=>{try{if(project.manuscriptImport?.notes?.length&&!confirm('結構文字匯出只含劇本文字與路線；舞台備忘請另存工作區 JSON 或匯出備忘。繼續？'))return;download('IWT-manuscript.txt','text/plain;charset=utf-8',M.exportText(project));}catch(e){alert(e.message);}};
  $('manuscript-notes').onclick=()=>{const info=project.manuscriptImport;if(!info){alert('目前草稿沒有匯入備忘。');return;}download('IWT-manuscript-review.json','application/json',JSON.stringify(info,null,2)+'\n');};
  window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue='';}});render();

 window.IWTWorkspaceBridge?.register({load:data=>{project=C.parse(JSON.stringify(data));selected=project.entry;preview=null;dirty=false;render();},get:()=>project,saved:()=>{dirty=false;}});
})();

