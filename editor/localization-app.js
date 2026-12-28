(function(){
'use strict';
const T=IWTLocalization,L=IWTStory,$=id=>document.getElementById(id);
let source=null,table=null,page=0,dirty=false;const PAGE=50;
const status=text=>{$('status').textContent=text;};
const safeReplace=()=>!dirty||confirm('尚有未匯出的譯文，確定替換目前翻譯表？');
const download=(name,data)=>{const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)+'\n'],{type:'application/json;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),500);};
function current(){return table&&source?T.validate(source,table):null;}
function controls(){
 const v=current();$('create').disabled=!source;$('table-open').disabled=!source;$('save-table').disabled=!table;$('export').disabled=!v||!!v.errors.length||!!v.missing.length&&!$('fallback').checked;
 $('count').textContent=v?(v.errors.length?'來源不相符：'+v.errors.length+' 項':v.translated+' / '+v.total+' 已翻譯'):'尚未建立翻譯表';
 if(v?.errors.length)status(v.errors.join('\n'));
}
function render(){
 controls();const rows=$('rows');rows.replaceChildren();
 const query=$('query').value.trim().toLocaleLowerCase();
 const list=(table?.entries||[]).filter(r=>r&&typeof r.key==='string'&&typeof r.translation==='string'&&(!$('unfinished').checked||!r.translation.trim())&&[r.key,r.context,r.source,r.translation].some(x=>String(x).toLocaleLowerCase().includes(query)));
 const pages=Math.max(1,Math.ceil(list.length/PAGE));page=Math.max(0,Math.min(page,pages-1));$('page').textContent=(table?page+1:0)+' / '+(table?pages:0);$('prev').disabled=page===0;$('next').disabled=page>=pages-1;
 for(const r of list.slice(page*PAGE,(page+1)*PAGE)){
  const tr=document.createElement('tr'),key=document.createElement('td'),orig=document.createElement('td'),target=document.createElement('td'),k=document.createElement('div'),ctx=document.createElement('div'),input=document.createElement('textarea');
  k.className='key';k.textContent=r.key;ctx.textContent=r.context;key.append(k,ctx);orig.textContent=r.source;input.value=r.translation;input.dataset.key=r.key;input.setAttribute('aria-label','譯文 '+r.key);input.addEventListener('input',()=>{r.translation=input.value;dirty=true;controls();});target.append(input);tr.append(key,orig,target);rows.append(tr);
 }
}
async function file(input,callback){const f=input.files[0];input.value='';if(!f)return;try{await callback(await f.text());render();}catch(e){status(e.message);}}
$('source-open').onclick=()=>{if(safeReplace())$('source-file').click();};
$('source-file').onchange=()=>file($('source-file'),raw=>{const proposed=L.parse(raw);T.create(proposed);source=proposed;table=null;dirty=false;page=0;status('已載入作者原稿，請建立或載入翻譯表。');});
$('create').onclick=()=>{if(!safeReplace())return;try{table=T.create(source,$('language').value.trim());dirty=true;page=0;status('已建立獨立翻譯表。');render();}catch(e){status(e.message);}};
$('table-open').onclick=()=>{if(safeReplace())$('table-file').click();};
$('table-file').onchange=()=>file($('table-file'),raw=>{const proposed=T.parse(raw),v=T.validate(source,proposed);if(v.errors.length)throw Error(v.errors.join('\n'));table=proposed;$('language').value=table.targetLanguage;dirty=false;page=0;status('原文與上下文核對通過。');});
$('save-table').onclick=()=>{if(!table)return;download('IWT-'+table.targetLanguage+'-translation.json',table);dirty=false;status('翻譯表已另存。');};
$('export').onclick=()=>{try{const copy=T.apply(source,table,{allowFallback:$('fallback').checked});download('IWT-'+table.targetLanguage+'-story-logic.json',copy);status('已另存譯文排演副本；作者原稿未動。');}catch(e){status(e.message);}};
['query','unfinished'].forEach(id=>$(id).addEventListener('input',()=>{page=0;render();}));$('fallback').onchange=controls;$('prev').onclick=()=>{page--;render();};$('next').onclick=()=>{page++;render();};window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue='';}});render();

 window.IWTWorkspaceBridge?.register({load:data=>{source=L.parse(JSON.stringify(data.source));table=data.table?T.parse(JSON.stringify(data.table)):null;dirty=false;page=0;if(table)$('language').value=table.targetLanguage;render();},get:()=>({table}),saved:()=>{dirty=false;}});
})();

