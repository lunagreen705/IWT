/* Local, append-only draft history. Never writes to the selected repository. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.IWTRecovery=api;})(typeof globalThis!=='undefined'?globalThis:this,function(){
 'use strict';
 const DB='iwt-studio-recovery-v1',STORE='snapshots',LIMIT=12,MAX=20*1024*1024;
 function open(indexedDB,storage,fileKey){
  // Chromium's opaque file: IndexedDB may disappear on reload. A single
  // atomic localStorage journal keyed by the actual editor URL survives it.
  if(fileKey){try{if(!storage)throw Error('此瀏覽器未提供本機儲存');const key=DB+':'+fileKey;storage.getItem(key);return Promise.resolve({local:true,storage,key});}catch(e){return Promise.reject(e);}}
  return new Promise((resolve,reject)=>{
   if(!indexedDB){reject(Error('此瀏覽器未提供本機復原儲存'));return;}
   const req=indexedDB.open(DB,1);
   req.onupgradeneeded=()=>{if(!req.result.objectStoreNames.contains(STORE))req.result.createObjectStore(STORE,{keyPath:'id',autoIncrement:true});};
   req.onerror=()=>reject(req.error||Error('無法開啟復原儲存'));
   req.onblocked=()=>reject(Error('另一個工作區正在占用復原儲存'));
   req.onsuccess=()=>resolve(req.result);
  });
 }
 function tx(db,mode,run){return new Promise((resolve,reject)=>{
  const t=db.transaction(STORE,mode),s=t.objectStore(STORE);let result;
  t.oncomplete=()=>resolve(result);t.onerror=t.onabort=()=>reject(t.error||Error('本機復原儲存失敗'));
  try{run(s,x=>{result=x;});}catch(e){t.abort();reject(e);}
 });}
 function journal(db){
  const raw=db.storage.getItem(db.key);if(raw===null)return [];
  const rows=JSON.parse(raw);if(!Array.isArray(rows)||rows.some(x=>!Number.isSafeInteger(x.id)||typeof x.raw!=='string'||typeof x.time!=='string'))throw Error('復原歷史資料損壞，保留舊資料；請匯出 JSON');
  return rows;
 }
 function write(db,raw,reason){
  if(typeof raw!=='string'||new TextEncoder().encode(raw).length>MAX)throw Error('工作區超過 20 MiB，請手動匯出備份');
  const parsed=JSON.parse(raw);
  if(db.local){
   const rows=journal(db);if(rows[0]?.raw===raw)return Promise.resolve(rows[0].id);
   const id=(rows[0]?.id||0)+1,next={id,raw,title:parsed.title||'未命名',time:new Date().toISOString(),reason:String(reason||'自動復原')};
   // setItem is atomic; try fewer old snapshots if quota is tight. A
   // rejected write leaves the prior journal byte-for-byte intact.
   let kept=[next,...rows].slice(0,LIMIT),error;
   while(kept.length){try{db.storage.setItem(db.key,JSON.stringify(kept));return Promise.resolve(id);}catch(e){error=e;if(kept.length===1)break;kept.pop();}}
   throw Error('本機容量不足；前次復原快照仍保留，請匯出 JSON（'+error?.name+'）');
  }
  return tx(db,'readwrite',(s,set)=>{
   const q=s.openCursor(null,'prev');
   q.onsuccess=()=>{
    const last=q.result?.value;
    if(last?.raw===raw){set(last.id);return;}
    const a=s.add({raw,title:parsed.title||'未命名',time:new Date().toISOString(),reason:String(reason||'自動復原')});
    a.onsuccess=()=>{set(a.result);let n=0;const prune=s.openCursor(null,'prev');prune.onsuccess=()=>{const c=prune.result;if(!c)return;if(++n>LIMIT)c.delete();c.continue();};};
   };
  });
 }
 function list(db){if(db.local)return Promise.resolve(journal(db).map(({id,title,time,reason})=>({id,title,time,reason})));return tx(db,'readonly',(s,set)=>{const rows=[],q=s.openCursor(null,'prev');q.onsuccess=()=>{const c=q.result;if(!c){set(rows);return;}const {id,title,time,reason}=c.value;rows.push({id,title,time,reason});c.continue();};});}
 function read(db,id){if(db.local)return Promise.resolve(journal(db).find(x=>x.id===Number(id))?.raw??null);return tx(db,'readonly',(s,set)=>{const q=s.get(Number(id));q.onsuccess=()=>set(q.result?.raw??null);});}
 return {open,write,list,read,LIMIT,MAX};
});
