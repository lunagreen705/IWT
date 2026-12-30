"use strict";
const embedded=JSON.parse(document.getElementById("manuscript").textContent);
const frozenOpening=JSON.parse(document.getElementById("dos-opening").textContent);
const clone=x=>JSON.parse(JSON.stringify(x)), legacyKey="iwt-author-"+embedded.revision;
const baseKey=legacyKey+(frozenOpening?"-dos010":"");
const lockedOpening=()=>active===0&&!!frozenOpening;
let archivedDraft=false;
let data=clone(embedded), restored=false;
try{const s=localStorage.getItem(baseKey);if(s){const x=JSON.parse(s);if(validateDraft(x,false).length===0){data=x;restored=true}}else if(frozenOpening){const prior=localStorage.getItem(legacyKey);if(prior){const x=JSON.parse(prior);if(validateDraft(x,false).length===0){data=x;restored=true}else archivedDraft=true}}}catch{}
let active=0, showCues=false, query="", currentPage=0, history=[], queue=[], autosave=null;
const labels={narration:"旁白",inner:"內心",dialogue:"對話",direction:"演出備忘",menu:"選項分支",system:"終端／系統",reference:"製作附錄",recall:"先前選項回應",shot:"無旁白鏡頭"};
const app=document.getElementById("app");app.innerHTML=`<header><div class="brand"><div class="icon">I</div><div><small>I WONDER, TOO · AUTHOR DESK</small><strong>第一部　劇本工作台</strong></div></div><div class="actions"><span id="status"></span><button id="save" class="primary">儲存可編輯版本</button><button id="export">匯出文本</button><div class="more"><details><summary>更多 ▾</summary><div class="dropdown"><button id="json">匯出給製作組（JSON）</button><button id="import">開啟已儲存 JSON</button><button id="validate">檢查修訂稿</button><button id="original">下載原 Word 序章文字</button></div></details></div><input id="import-file" type="file" accept=".json,application/json" hidden></div></header><div class="layout"><aside id="chapters" aria-label="章節"></aside><main><div class="eyebrow" id="eyebrow"></div><h1 id="chapter-title"></h1><div class="view" id="pov"></div><div class="bar"><input id="search" type="search" placeholder="搜尋本章文字" aria-label="搜尋本章文字"><label><input id="show-cues" type="checkbox"> 顯示演出備忘</label><button class="btn" id="add">＋ 新增段落</button><span id="count" class="muted"></span></div><div id="validation" role="status" hidden></div><div id="blocks"></div><div class="footerline"><button class="btn" id="next-chapter">下一章 →</button><span class="muted" id="footer-note">文字修改會暫存在本機；使用上方儲存下載完整新副本。</span></div></main><section class="preview"><div class="p-head"><span>劇本試讀</span><button class="btn" id="start-preview">從本章開始</button></div><div class="p-body"><div class="frame"><div id="reading-pov" class="pov"></div><div class="talk"><div id="speaker" class="speaker"></div><div id="reading" class="reading"></div><div id="choices" class="choices"></div></div></div><div class="p-nav"><button id="prev-page">← 上一頁</button><span id="pos"></span><button id="next-page">下一頁 →</button></div><p class="note">試讀依照已編輯的文字呈現。試讀會記住已點選的分支。跨章略讀時，未選過的分支可在「先前選項回應」對照，音畫以遊戲為準。</p></div></section></div>`;
const $=id=>document.getElementById(id);
const escJson=x=>JSON.stringify(x).replace(/</g,"\\u003c").replace(/>/g,"\\u003e").replace(/&/g,"\\u0026");
function toast(t){document.querySelector(".toast")?.remove();let e=document.createElement("div");e.className="toast";e.setAttribute("role","status");e.textContent=t;document.body.append(e);setTimeout(()=>e.remove(),3500)}
function status(t){$("status").textContent=t}
function persist(){clearTimeout(autosave);try{localStorage.setItem(baseKey,JSON.stringify(data));status("已暫存在本機")}catch{status("本機暫存不可用，請儲存副本")}}
function dirty(){$("validation").hidden=true;status("正在編輯…");clearTimeout(autosave);autosave=setTimeout(persist,250)}
function openingChapter(){return {...data.chapters[0],blocks:frozenOpening.pages.map((text,i)=>({kind:i===0||i===7?"system":"narration",text}))}}
function chapter(){return lockedOpening()?openingChapter():active===14?{id:"appendix",title:"製作附錄",view:"原 Word 附錄｜五色留痕、時間軸與演出備忘",blocks:data.appendix}:data.chapters[active]}
function nav(){const n=$("chapters");n.replaceChildren();const title=document.createElement("div");title.className="aside-title";title.textContent="CD /NARROW ISLANDS";n.append(title);
data.chapters.concat([{id:"appendix",title:"製作附錄"}]).forEach((c,i)=>{if(i===7||i===14){let d=document.createElement("div");d.className="sep";d.textContent=i===7?"下冊":"製作參照";n.append(d)}let b=document.createElement("button");b.type="button";b.className="chap"+(active===i?" active":"");b.setAttribute("aria-current",active===i?"page":"false");let s=document.createElement("span");s.textContent=i===0?"PROLOGUE":i===14?"APPENDIX":"CH "+String(i).padStart(2,"0");b.append(s,document.createTextNode(c.title.replace(/^第\d+章\s*/,"")));b.onclick=()=>{persist();active=i;query="";$("search").value="";render();if(innerWidth<781)window.scrollTo({top:0});else window.scrollTo({top:0})};n.append(b)})}
function autoSize(ta){ta.style.height="auto";if(ta.offsetWidth)ta.style.height=Math.max(35,ta.scrollHeight+2)+"px"}
function filter(){let shown=0;const bs=$("blocks").querySelectorAll(".block");bs.forEach((e,i)=>{const b=chapter().blocks[i];e.hidden=(!showCues&&b.kind==="direction"&&!query)||(query&&!b.text.toLowerCase().includes(query.toLowerCase()));if(!e.hidden){shown++;e.querySelectorAll("textarea").forEach(autoSize)}});$("count").textContent=shown+" / "+bs.length+" 段"}
function isProse(kind){return ["narration","inner","dialogue","system"].includes(kind)}
function isDirectionLine(t){return /^(play |stop |show |hide |scene |with |#|pause\b)/.test(t)}
function strictMenu(text){
  const rows=text.split("\n"), branches=[];
  if(rows[0]!=="menu:  # 玩家互動選項分支")throw Error("選項標頭有誤");
  for(const [i,line] of rows.entries()){
    if(i===0)continue;
    const m=line.match(/^(▸ 選項 ([AB])｜)(.*?)(\s+\$ (flag_[a-z0-9_]+) = True)$/);
    if(m){branches.push({letter:m[2],flag:m[5],prompt:m[3],prefix:m[1],suffix:m[4],responses:[]})}
    else if(branches.length)branches.at(-1).responses.push(line);
    else throw Error("選項回應沒有前置選項")
  }
  if(branches.map(b=>b.letter).join("")!=="AB"||branches.some(b=>!b.responses.length))throw Error("每組必須有 A、B 兩個選項及回應");
  return branches;
}
function menuText(branches){
  return ["menu:  # 玩家互動選項分支",...branches.flatMap(b=>[b.prefix+b.prompt+b.suffix,...b.responses])].join("\n")
}
function validateDraft(candidate,checkTextFields=true){
  const errors=[], stable=x=>x&&typeof x==="object"?(Array.isArray(x)?x.map(stable):Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])]))):x, same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
  const protectedKeys=["project","schema","source","sourceLower","originalPrologue","appendix"];
  if(!candidate||typeof candidate!=="object"||Array.isArray(candidate)||Object.keys(candidate).sort().join(",")!==Object.keys(embedded).sort().join(","))return ["文件格式不是 IWT 第一部修訂稿"];
  for(const k of protectedKeys)if(!same(candidate[k],embedded[k]))errors.push("原始來源、附錄或版本規格被修改："+k);
  if(typeof candidate.revision!=="string"||!/^[A-Za-z0-9_-]{1,100}$/.test(candidate.revision))errors.push("版本識別無效");
  if(!Array.isArray(candidate.chapters)||candidate.chapters.length!==14)return errors.concat("必須保留序章及十三章");
  const actors=["埃斯特","奧蕾莉亞","維拉","米拉","基甸","洛朗","？？？","教務主任","評議會書記官","女學生甲","女學生乙","結構科教授","高年級首席助教","核心區女生甲","核心區女生乙"];
  function checkText(t,kind,where){
    if(typeof t!=="string"||!t.trim()||t.length>20000||/[\x00-\x08\x0b-\x1f\x7f]/.test(t)||/\n/.test(t))errors.push(where+"：正文請使用非空的單段文字、勿含控制字元；要換段請新增段落。");
    else if(isDirectionLine(t)||/^(?:\s*\$|\s*▸ 選項)/.test(t))errors.push(where+"：正文不能冒充演出指令或旗標");
    else if(kind==="dialogue"){
      const m=t.match(/^([^\s「]+)\s+(「.+)$/);
      if(!m||!actors.includes(m[1].split("［")[0]))errors.push(where+"：對話請用已知角色名＋空格＋「台詞」")
    }
  }
  function spine(c,check){
    const result=[];
    if(!Array.isArray(c.blocks)||!c.blocks.length||c.blocks.length>10000){errors.push("章節段落無效："+c.id);return result}
    for(const [i,b] of c.blocks.entries()){
      const where=c.id+" 第 "+(i+1)+" 段";
      if(!b||Object.keys(b).sort().join(",")!=="kind,text"||typeof b.text!=="string"){errors.push(where+"：格式無效");continue}
      if(["direction","recall","shot"].includes(b.kind))result.push([b.kind,b.text]);
      else if(b.kind==="menu"){
        try{
          const parts=strictMenu(b.text);
          if(check&&checkTextFields)for(const part of parts){
            checkText(part.prompt,"narration",where+" 選項 "+part.letter);
            for(const row of part.responses)if(!isDirectionLine(row))checkText(row,"narration",where+" 回應 "+part.letter);
          }
          result.push(["menu",...parts.map(p=>[p.flag,p.responses.filter(isDirectionLine)])])
        }catch(e){errors.push(where+"："+e.message)}
      }else if(check){if(!isProse(b.kind))errors.push(where+"：未知段落類型");else if(checkTextFields)checkText(b.text,b.kind,where)}
    }
    return result
  }
  for(const [i,c] of candidate.chapters.entries()){
    const ref=embedded.chapters[i];
    if(!c||Object.keys(c).sort().join(",")!==Object.keys(ref).sort().join(",")||["id","heading","title","view"].some(k=>c[k]!==ref[k])){errors.push("章節、標題或視角已被更改："+(i+1));continue}
    if(i===0&&frozenOpening&&!same(c,ref))errors.push("舊序章已封存；請勿將舊稿修改當作 DOS 0.10 正式修訂。");
    if(!same(spine(c,true),spine(ref,false)))errors.push(c.id+"：不得新增、刪除、移動或改寫演出錨點／選項旗標");
  }
  return errors
}
function showValidation(){
  const errors=validateDraft(data), panel=$("validation");
  panel.hidden=false;panel.className=errors.length?"validation error":"validation";
  panel.textContent=errors.length?("修訂稿尚不能交付：\n"+errors.slice(0,15).join("\n")+(errors.length>15?"\n…還有 "+(errors.length-15)+" 項":"")):"檢查通過：全冊章節、視角、演出錨點及 18 個旗標保留。未修改正式原稿。";
  return errors.length===0
}
function makeBlock(b,i){
  const wrap=document.createElement("article");wrap.className="block";wrap.dataset.kind=b.kind;
  const head=document.createElement("div");head.className="block-label";
  if(lockedOpening()){const label=document.createElement("span");label.textContent="0.10 原文｜第 "+(i+1)+" 頁（唯讀）";head.append(label)}else if(isProse(b.kind)){
    const select=document.createElement("select");select.setAttribute("aria-label","段落 "+(i+1)+" 類型");
    Object.entries(labels).filter(([k])=>isProse(k)).forEach(([k,v])=>{let o=document.createElement("option");o.value=k;o.textContent=v;select.append(o)});
    select.value=b.kind;head.append(select);
    select.onchange=()=>{b.kind=select.value;wrap.dataset.kind=b.kind;dirty();filter();resetPreview()};
  }else{
    const label=document.createElement("span");label.textContent=labels[b.kind]+"（"+(b.kind==="menu"?"文字可改、旗標鎖定":"原件唯讀")+"）";head.append(label);
  }
  const bt=document.createElement("div");bt.className="block-tools";
  if(active!==14&&!lockedOpening()){
    const p=document.createElement("button");p.textContent="＋";p.title="在此段後新增";p.type="button";p.setAttribute("aria-label","在第 "+(i+1)+" 段後新增");p.onclick=()=>addBlock(i+1);bt.append(p);
  }
  if(isProse(b.kind)&&!lockedOpening()){
    const del=document.createElement("button");del.textContent="×";del.type="button";del.title="刪除這一段";del.setAttribute("aria-label","刪除第 "+(i+1)+" 段");del.onclick=()=>{if(window.confirm("確定刪除這一段？未儲存的舊副本不受影響。")){chapter().blocks.splice(i,1);renderBlocks();resetPreview();dirty()}};bt.append(del);
  }
  head.append(bt);wrap.append(head);
  if(b.kind==="menu"){
    let parts=strictMenu(b.text);
    for(const part of parts){
      const group=document.createElement("div");group.className="menu-branch";
      const title=document.createElement("label");title.textContent="選項 "+part.letter+" ｜ "+part.flag;group.append(title);
      const prompt=document.createElement("textarea");prompt.rows=1;prompt.value=part.prompt;prompt.setAttribute("aria-label","第 "+(i+1)+" 段選項 "+part.letter+" 文字");group.append(prompt);
      const update=()=>{b.text=menuText(parts);dirty();resetPreview()};
      prompt.oninput=()=>{part.prompt=prompt.value.replace(/\n/g," ");if(prompt.value!==part.prompt)prompt.value=part.prompt;autoSize(prompt);update()};
      for(const [ri,row] of part.responses.entries()){
        const response=document.createElement("textarea");response.rows=1;response.value=row;
        response.readOnly=isDirectionLine(row);response.setAttribute("aria-label","第 "+(i+1)+" 段 "+part.letter+" 回應 "+(ri+1)+(response.readOnly?"（演出唯讀）":""));
        response.oninput=()=>{part.responses[ri]=response.value.replace(/\n/g," ");if(response.value!==part.responses[ri])response.value=part.responses[ri];autoSize(response);update()};group.append(response);
      }
      wrap.append(group);
    }
  }else{
    const ta=document.createElement("textarea");ta.rows=1;ta.value=b.text;ta.setAttribute("aria-label","段落 "+(i+1)+" "+labels[b.kind]);ta.spellcheck=false;ta.readOnly=lockedOpening()||!isProse(b.kind);
    ta.oninput=()=>{if(lockedOpening())return;b.text=ta.value;autoSize(ta);if(queue[currentPage]?.block===i&&queue[currentPage]?.type==="text"){queue[currentPage].text=b.text;renderPreview()}dirty()};
    ta.onfocus=()=>{if(isProse(b.kind)){const q=buildQueue();let at=q.findIndex(x=>x.block===i);if(at>=0){queue=q;currentPage=at;history=[];renderPreview()}}};wrap.append(ta);
  }
  return wrap
}
function addBlock(i){if(active===14||lockedOpening())return;chapter().blocks.splice(i,0,{kind:"narration",text:""});query="";$("search").value="";renderBlocks();const ta=$("blocks").children[i]?.querySelector("textarea");ta?.focus();dirty();resetPreview()}
function renderBlocks(){const root=$("blocks");root.replaceChildren();chapter().blocks.forEach((b,i)=>root.append(makeBlock(b,i)));filter()}
function render(){$("validation").hidden=true;$("add").disabled=active===14||lockedOpening();$("show-cues").disabled=lockedOpening();$("footer-note").textContent=lockedOpening()?"現行正式序章：核准的 DOS 0.10 共 72 頁，唯讀；如需修訂請另提原稿。原 Word 序章和舊暫存保留，第一至十三章仍可編輯。":"文字修改會暫存在本機；使用上方儲存下載完整新副本。";nav();const c=chapter();$("eyebrow").textContent=active===0?(frozenOpening?"PROLOGUE · 04-B / DOS 0.10":"PROLOGUE · 04-B"):active===14?"APPENDIX":"NARROW ISLANDS · CH "+String(active).padStart(2,"0");$("chapter-title").textContent=c.title;$("pov").textContent=c.view+(lockedOpening()?" ｜ 正式 0.10 原文 72 頁・唯讀・舊稿與暫存保留":"");$("next-chapter").disabled=active>=14;$("next-chapter").textContent=active===13?"製作附錄 →":"下一章 →";renderBlocks();resetPreview()}
function classify(t){if(/^內心｜/.test(t))return"inner";if(/^[^\n「]{1,16}\s+「/.test(t))return"dialogue";if(/^(scene|show|hide|play|stop|with|pause|jump|call|return|label)\b|^#|^\$/.test(t))return"direction";return"narration"}
// Preview only. Keep flag history local to the rehearsal, never the manuscript.
const previewFlags = new Set();
function selectPreview(option) {
  if (!option.flag) return;
  for(const c of data.chapters) for(const b of c.blocks) if(b.kind==="menu") {
    const pair=parseMenu(b.text);
    if(pair.some(o=>o.flag===option.flag)) {
      for(const o of pair)previewFlags.delete(o.flag);
      previewFlags.add(option.flag);
      return;
    }
  }
}
function recallPages(text,flags){
  let show=false,matched=false,pages=[];
  for(const line of text.split("\n")){
    const m=line.match(/^(?:if|elif) (flag_[a-z0-9_]+(?: and flag_[a-z0-9_]+)*):$/);
    if(m){show=!matched&&m[1].split(" and ").every(x=>flags.has(x));matched=matched||show}
    else if(show&&line)pages.push({kind:classify(line),text:line});
  }
  return pages;
}
function parseMenu(text){let opts=[],cur=null;for(let row of text.split("\n")){let m=row.match(/^▸\s*選項\s*([A-Z])｜(.*)$/);if(m){cur={label:m[1],flag:row.match(/\$ (flag_[a-z0-9_]+) = True$/)?.[1],text:m[2].replace(/\s*\$\s*flag_\w+\s*=.*$/,"").trim(),pages:[]};opts.push(cur)}else if(cur&&row.trim()&&classify(row)!=="direction")cur.pages.push({kind:classify(row),text:row})}return opts}
function buildQueue(){let out=[],pov=chapter().view;chapter().blocks.forEach((b,i)=>{if(b.kind==="direction"){const m=b.text.match(/【視角切換｜([^】]+)】/g);if(m)pov=m.at(-1).replace(/^【視角切換｜|】$/g,"");return}if(b.kind==="reference"||!b.text.trim())return;
if(b.kind==="recall"){
  const current=chapter().blocks.filter(b=>b.kind==="menu").flatMap(b=>parseMenu(b.text).map(o=>o.flag));
  if(!current.some(flag=>flag&&b.text.includes(flag)))for(const p of recallPages(b.text,previewFlags))out.push({...p,type:"text",block:i,pov});
  return;
}
if(b.kind==="shot")pov="無旁白鏡頭";if(b.kind==="menu"){const options=parseMenu(b.text);if(options.length)out.push({type:"menu",options,block:i,pov});else out.push({type:"text",kind:"system",text:"（此選項格式待核對；原稿完整保留。）",block:i,pov});return}out.push({type:"text",kind:b.kind,text:b.text,block:i,pov})});return out}
function resetPreview(){queue=buildQueue();history=[];currentPage=0;renderPreview()}
function renderPreview(){const q=queue[currentPage];$("reading-pov").textContent=q?.pov||chapter().view;$("speaker").textContent="";$("reading").textContent="";$("choices").replaceChildren();$("prev-page").disabled=!history.length;$("next-page").disabled=(!q||q.type==="menu"||currentPage>=queue.length-1);$("pos").textContent=queue.length?(currentPage+1)+" / "+queue.length:"—";
if(!q){$("reading").textContent=active===14?"此處是製作參考，不列入遊戲試讀。":"本章沒有可閱讀的正文。";return}
if(q.type==="menu"){$("speaker").textContent="選項";$("reading").textContent="你會怎麼回答？";q.options.forEach(o=>{let btn=document.createElement("button");btn.textContent=o.label+"　"+o.text;btn.onclick=()=>{history.push({queue:queue.slice(),at:currentPage,flags:[...previewFlags]});selectPreview(o);
const p=o.pages.map(x=>({...x,type:"text",pov:q.pov,block:q.block}));
queue.splice(currentPage,1,...p);
chapter().blocks.forEach((b,i)=>{
  if(b.kind!=="recall"||i<=q.block||!parseMenu(chapter().blocks[q.block].text).some(y=>y.flag&&b.text.includes(y.flag)))return;
  const at=queue.findIndex(x=>x.block>i);
  queue.splice(at<0?queue.length:at,0,...recallPages(b.text,previewFlags).map(x=>({...x,type:"text",block:i,pov:q.pov})));
});renderPreview()};$("choices").append(btn)});return}
let t=q.text;if(q.kind==="dialogue"){const m=t.match(/^([^\n「]{1,16})\s*「/);if(m){$("speaker").textContent=m[1].trim();t=t.slice(m[0].length).replace(/」$/,"")}}else if(q.kind==="inner")t=t.replace(/^內心｜/,"");else if(q.kind==="system")$("speaker").textContent="04-B / SYSTEM";$("reading").textContent=t}
function next(){if(currentPage<queue.length-1&&queue[currentPage]?.type!=="menu"){history.push({queue:queue.slice(),at:currentPage,flags:[...previewFlags]});currentPage++;renderPreview()}}
function prev(){if(history.length){const h=history.pop();queue=h.queue;currentPage=h.at;previewFlags.clear();for(const f of h.flags)previewFlags.add(f);renderPreview()}}
function download(name,content,type){const blob=new Blob([content],{type});const u=URL.createObjectURL(blob), a=document.createElement("a");a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),3000)}
function safeStamp(){return new Date().toISOString().slice(0,16).replace(/[:T]/g,"-")}
function save(){const okay=showValidation();if(!okay&&validateDraft(data,false).length)return;persist();const x=clone(data);x.revision=globalThis.crypto?.randomUUID?.().replaceAll("-","")||String(Date.now());let doc=document.documentElement.cloneNode(true);doc.querySelector("#app").replaceChildren();doc.querySelector("#manuscript").textContent=escJson(x);doc.querySelectorAll(".toast").forEach(e=>e.remove());download("IWT-NarrowIslands-劇本-"+safeStamp()+".html","<!doctype html>\n"+doc.outerHTML,"text/html;charset=utf-8");toast(okay?"已下載完整可編輯副本，下次直接雙擊該檔。":"已下載未完成草稿；修正檢查問題後才能匯出製作稿。")}
function sourceText(){return [data.project,...data.chapters.map((c,i)=>[c.heading,c.title,c.view,...(i===0&&frozenOpening?frozenOpening.pages:c.blocks.map(b=>b.text))].join("\n\n")),"製作附錄",...data.appendix.map(b=>b.text)].join("\n\n")}
$("save").onclick=save;$("export").onclick=()=>download("IWT-NarrowIslands-修訂稿.txt",sourceText(),"text/plain;charset=utf-8");$("json").onclick=()=>{if(showValidation())download("IWT-NarrowIslands-製作稿.json",JSON.stringify(data,null,2),"application/json")};
$("validate").onclick=showValidation;$("import").onclick=()=>$("import-file").click();
$("import-file").onchange=async event=>{
  const file=event.target.files[0];event.target.value="";if(!file)return;
  try{
    if(file.size>8*1024*1024)throw Error("修訂稿檔案超過 8 MB");
    const x=JSON.parse(await file.text()), errors=validateDraft(x);
    if(errors.length)throw Error(errors.slice(0,3).join("；"));
    if(!window.confirm("載入此修訂稿將取代工作台中的暫存。已下載的舊版本不受影響。"))return;
    previewFlags.clear();data=clone(x);active=0;query="";$("search").value="";persist();render();toast("已成功載入原件相容的修訂稿");
  }catch(e){toast("無法載入："+e.message)}
};$("original").onclick=()=>download("IWT-原Word序章.txt",[data.originalPrologue.heading,data.originalPrologue.title,data.originalPrologue.view,...data.originalPrologue.blocks.map(b=>b.text)].join("\n\n"),"text/plain;charset=utf-8");$("search").oninput=()=>{query=$("search").value.trim();filter()};$("show-cues").onchange=()=>{showCues=$("show-cues").checked;filter()};$("add").onclick=()=>addBlock(chapter().blocks.length);$("next-chapter").onclick=()=>{if(active<14){persist();active++;query="";$("search").value="";render();window.scrollTo({top:0})}};$("start-preview").onclick=resetPreview;$("prev-page").onclick=prev;$("next-page").onclick=next;
window.addEventListener("resize",()=>filter());window.addEventListener("pagehide",persist);document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="s"){e.preventDefault();save()}});
status(archivedDraft?"舊暫存仍保留（含舊序章修改，未自動載入）":restored?"已恢復本機暫存":"已載入全冊");render();
