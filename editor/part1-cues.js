(function(root){
"use strict";
const FORMAT="iwt-part1-cue-bindings",VERSION=1,WITNESS_VERSION=2;
const plain=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
const own=(x,k)=>Object.hasOwn(x,k);
function empty(ref){
 return {format:FORMAT,version:VERSION,sourceRevision:ref.sourceRevision,catalogRevision:ref.catalogRevision,bindings:{}};
}
function envelope(m){
 const keys=["format","version","sourceRevision","catalogRevision","bindings"];
 if(!plain(m)||m.format!==FORMAT||![VERSION,WITNESS_VERSION].includes(m.version)||!plain(m.bindings))throw Error("綁定格式或版本無效");
 if(m.version===WITNESS_VERSION)keys.push("assetWitnesses");
 if(Object.keys(m).length!==keys.length||!keys.every(k=>own(m,k)))throw Error("綁定欄位無效");
 if(m.version===WITNESS_VERSION){
  const w=m.assetWitnesses,ids=[...new Set(Object.values(m.bindings))];
  if(!plain(w)||Object.keys(w).length!==ids.length||!ids.every(id=>typeof id==="string"&&own(w,id)))throw Error("見證未覆蓋所有素材");
  for(const [id,a] of Object.entries(w))if(!plain(a)||Object.keys(a).length!==3||!["kind","path","sha256"].every(k=>own(a,k))||typeof a.kind!=="string"||typeof a.path!=="string"||typeof a.sha256!=="string"||!/^[0-9a-f]{64}$/.test(a.sha256))throw Error("素材見證格式無效："+id);
 }
 return m;
}
function validate(m,ref){
 envelope(m);
 if(m.sourceRevision!==ref.sourceRevision||m.catalogRevision!==ref.catalogRevision)throw Error("原稿 cue／核准白名單版本不符，請重新核對");
 const rows=new Map(ref.rows.map(x=>[x.id,x])),assets=new Map(ref.assets.map(x=>[x.id,x]));
 const out=empty(ref);
 for(const [id,a] of Object.entries(m.bindings)){
  if(!rows.has(id)||!assets.has(a)||rows.get(id).kind!==assets.get(a).kind)throw Error("未知／未核准／類型不合的 cue 或素材："+id);
  out.bindings[id]=a;
  if(m.version===WITNESS_VERSION){
   const w=m.assetWitnesses[a],asset=assets.get(a);
   if(w.kind!==asset.kind||w.path!==asset.path)throw Error("已選素材路徑／類型改變："+a);
  }
 }
 if(m.version===WITNESS_VERSION){out.version=WITNESS_VERSION;out.assetWitnesses=JSON.parse(JSON.stringify(m.assetWitnesses));}
 return out;
}
async function hashFile(file){
 if(!root.crypto?.subtle)throw Error("此瀏覽器無法計算 SHA256；請使用本機 Python --witness / --migrate");
 if(file.size>64*1024*1024)throw Error("單檔超過瀏覽器見證上限 64 MiB；請使用本機 Python --witness / --migrate");
 const bytes=new Uint8Array(await root.crypto.subtle.digest("SHA-256",await file.arrayBuffer()));
 return Array.from(bytes,b=>b.toString(16).padStart(2,"0")).join("");
}
async function witness(m,ref,files,protectedWitnesses={}){
 const out=validate(m,ref),assets=new Map(ref.assets.map(a=>[a.id,a]));
 if(!files)throw Error("請先選擇完整倉庫資料夾以核對素材實檔。");
 const existing={...protectedWitnesses,...(out.assetWitnesses||{})};
 out.version=WITNESS_VERSION;out.assetWitnesses={};
 for(const id of [...new Set(Object.values(out.bindings))].sort()){
  const a=assets.get(id),f=files.get("game/"+a.path);
  if(!f)throw Error("所選資料夾缺檔："+id);
  const w={kind:a.kind,path:a.path,sha256:await hashFile(f)};
  const old=existing[id];
  if(old&&(old.kind!==w.kind||old.path!==w.path||old.sha256!==w.sha256))throw Error("既有素材路徑／類型／SHA256 改變："+id);
  out.assetWitnesses[id]=w;
 }
 return validate(out,ref);
}
async function migrate(m,ref,files){
 envelope(m);
 if(m.version!==WITNESS_VERSION)throw Error("舊 v1 映射無原始 SHA256 見證，不能安全跨白名單版本遷移");
 if(m.sourceRevision!==ref.sourceRevision)throw Error("原稿 cue 修訂已變更，不可僅遷移白名單");
 if(m.catalogRevision===ref.catalogRevision)throw Error("白名單未變更，無需遷移");
 return witness({...m,catalogRevision:ref.catalogRevision},ref,files);
}
function mount(doc,ref){
 const $=id=>doc.getElementById(id);
 const el=(tag,text,cls)=>{const e=doc.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
 const names={background:"背景",cg:"事件CG",prop:"道具",ambient:"循環環境",sound:"單次音效"};
 const assets=new Map(ref.assets.map(a=>[a.id,a]));
 let state=empty(ref),files=null,previewURL=null,pending=null,protectedWitnesses={};
 const message=(s,bad=false)=>{$("message").textContent=s;$("message").className=bad?"bad":"ok";};
 for(const chapter of [...new Set(ref.rows.map(r=>r.chapter))]){let o=el("option",chapter);o.value=chapter;$("chapter").append(o);}
 $("revision").textContent="原稿 cue 修訂 "+ref.sourceRevision.slice(0,16)+" · 核准素材修訂 "+ref.catalogRevision.slice(0,16);
 function render(){
  const bound=Object.keys(state.bindings).length,bindable=ref.rows.filter(r=>r.kind).length;
  $("summary").textContent=ref.rows.length+" 條原稿 cue · "+bindable+" 條可綁定類型 · "+bound+" 已綁定 · "+ref.assets.length+" 個目前核准素材";
  const filter=$("filter").value,query=$("search").value.toLowerCase(),chapter=$("chapter").value;
  const rows=$("rows");rows.replaceChildren();
  for(const r of ref.rows){
   const a=state.bindings[r.id],found=assets.get(a);
   if(chapter&&r.chapter!==chapter||filter==="bindable"&&!r.kind||filter==="unbound"&&(!r.kind||a)||filter==="bound"&&!a||filter==="notes"&&r.kind)continue;
   if(query&&![r.chapter,r.branch,r.text,a||""].some(v=>v.toLowerCase().includes(query)))continue;
   const row=el("article",undefined,"row");row.dataset.cue=r.id;
   const info=el("div"),right=el("div");info.append(el("div",r.chapter+" · 區塊 "+r.block+(r.branch?" · "+r.branch:""),"small"),el("code",r.text),el("span",r.kind?names[r.kind]:"原演出備忘","badge"));
   if(!r.kind){right.append(el("p","無需／目前不提供素材綁定，原演出保留。"));row.append(info,right);rows.append(row);continue;}
   const compatible=ref.assets.filter(a=>a.kind===r.kind),select=el("select");select.setAttribute("aria-label",r.id+" 素材");
   let opt=el("option","未綁定（安全回退）");opt.value="";select.append(opt);
   for(const item of compatible){let o=el("option",item.id+" · "+item.context);o.value=item.id;select.append(o);}
   select.value=a||"";select.disabled=!compatible.length;
   select.addEventListener("change",()=>{if(state.version===WITNESS_VERSION){protectedWitnesses={...protectedWitnesses,...state.assetWitnesses};state={...empty(ref),bindings:{...state.bindings}};}if(select.value)state.bindings[r.id]=select.value;else delete state.bindings[r.id];render();});
   const preview=el("button","預覽");preview.type="button";preview.disabled=!found;preview.addEventListener("click",()=>showPreview(found));
   right.append(select,el("p",compatible.length?(found?found.path:"尚未指定，請逐項核對原稿"):"無同類核准素材，維持暗底／靜音","small"),preview);
   if(found)right.append(el("span"," 已綁定","badge bound"));
   row.append(info,right);rows.append(row);
  }
 }
 function clearPreview(){if(previewURL){URL.revokeObjectURL(previewURL);previewURL=null;}$("preview").replaceChildren();}
 function showPreview(asset){
  clearPreview();const host=$("preview");host.append(el("h3",asset.id),el("p",asset.path+" · "+asset.spec));
  let url="../game/"+asset.path;
  if(files){
   const f=files.get("game/"+asset.path);if(!f){host.append(el("p","所選資料夾缺少此素材。","bad"));return;}
   previewURL=URL.createObjectURL(f);url=previewURL;
  }
  const media=el(["ambient","sound"].includes(asset.kind)?"audio":"img");if(media.tagName==="AUDIO"){media.controls=true;media.preload="metadata";}else media.alt=asset.id;
  media.addEventListener("error",()=>host.append(el("p","無法載入預覽，請確認完整倉庫及素材實檔。","bad")),{once:true});
  media.src=url;host.append(media);host.scrollIntoView({block:"nearest"});
 }
 for(const id of ["filter","chapter","search"])$(id).addEventListener(id==="search"?"input":"change",render);
 $("folder").addEventListener("change",()=>{
  files=new Map([...$("folder").files].map(f=>[f.webkitRelativePath.split("/").slice(1).join("/"),f]));
  const count=ref.assets.filter(a=>files.has("game/"+a.path)).length;$("folder-status").textContent="選定資料夾內 "+count+" / "+ref.assets.length+" 核准素材實檔存在（不讀取其他檔案內容）";
 });
 $("import").addEventListener("change",async()=>{
  const f=$("import").files[0];if(!f)return;
  try{
   if(f.size>262144)throw Error("檔案超過 256 KiB");
   const input=envelope(JSON.parse(await f.text()));
   pending=null;$("migrate").disabled=true;$("migration-review").textContent="";
   if(input.sourceRevision===ref.sourceRevision&&input.catalogRevision!==ref.catalogRevision&&input.version===WITNESS_VERSION){
    pending=input;$("migrate").disabled=false;
    $("migration-review").textContent=Object.entries(input.assetWitnesses).map(([id,w])=>id+" | "+w.kind+" | "+w.path+" | "+w.sha256).join("\n");
    message("舊白名單映射：請展開見證清單、選完整資料夾，再按核對並遷移。尚未取代本畫面草稿。",true);
   }else{
    const next=validate(input,ref);
    if(next.version===WITNESS_VERSION&&files)await witness(next,ref,files);
    state=next;protectedWitnesses=next.assetWitnesses||{};clearPreview();
    message("已載入綁定；"+(next.version===WITNESS_VERSION&&!files?"尚未核對實檔，匯出前需選資料夾。":"原畫面草稿已由本檔取代。"));render();
   }
  }catch(e){message(e.message,true);}finally{$("import").value="";}
 });
 $("migrate").addEventListener("click",async()=>{
  try{
   if(!pending)throw Error("沒有待遷移的映射");
   const next=await migrate(pending,ref,files);
   const count=Object.keys(next.bindings).length;
   if(!root.confirm("全部 "+count+" 條已選 cue 的素材 ID、種類、路徑、SHA256 均核對一致。接受新白名單修訂並保留所有映射？"))return;
   state=next;protectedWitnesses=next.assetWitnesses;pending=null;$("migrate").disabled=true;clearPreview();render();
   $("migration-review").textContent="核對成功：原選擇完整保留，未替換或刪除。";
   message("遷移已於草稿核對，請另行匯出 JSON 並明確套用；尚未改遊戲。");
  }catch(e){message(e.message,true);}
 });
 $("export").addEventListener("click",async()=>{
  try{
   let out=validate(state,ref);
   if(files)out=await witness(out,ref,files,protectedWitnesses);
   else if(out.version===WITNESS_VERSION||Object.keys(protectedWitnesses).length)throw Error("已有素材見證；請選完整資料夾重新核對，不能降版遺失見證");
   else if(!root.confirm("未選資料夾：只可輸出 v1 無檔案 SHA256 見證，未來白名單變更不能遷移。是否仍要匯出？"))return;
   const blob=new Blob([JSON.stringify(out,null,2)+"\n"],{type:"application/json"}),url=URL.createObjectURL(blob),a=el("a");a.href=url;a.download="part1-bindings.json";doc.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
   state=out;protectedWitnesses=out.assetWitnesses||{};message("已匯出 "+(out.version===WITNESS_VERSION?"v2 SHA256 見證":"v1（不可跨白名單版本遷移）")+" JSON；尚未寫入遊戲。");render();
  }catch(e){message(e.message,true);}
 });
 $("reset").addEventListener("click",()=>{if(root.confirm("清空本次畫面草稿？已下載的 JSON 不受影響。")){state=empty(ref);pending=null;protectedWitnesses={};$("migrate").disabled=true;$("migration-review").textContent="";clearPreview();render();message("本次畫面草稿已清空。");}});
 render();
 return {snapshot:()=>validate(state,ref)};
}
const api={empty,validate,witness,migrate,mount};
if(typeof module==="object")module.exports=api;else{root.IWTPart1CueBindings=api;if(root.document&&root.IWT_PART1_CUES)mount(root.document,root.IWT_PART1_CUES);}
})(globalThis);
