/* Author-facing manuscript exchange: deterministic, readable, no inferred story logic. */
(function(root,factory){const api=typeof module==='object'&&module.exports?factory(require('./core.js')):factory(root.IWTEditor);if(typeof module==='object'&&module.exports)module.exports=api;else root.IWTManuscript=api;})(typeof globalThis!=='undefined'?globalThis:this,function(C){
 'use strict';
 const HEADER='@iwt-manuscript 1',ID=/^[a-z][a-z0-9_]{0,39}$/;
 function validated(p){const v=C.validate(p);if(v.errors.length)throw Error(v.errors.join('\n'));return p;}
 function exportText(p){
  validated(p);const rows=[HEADER,'@title '+JSON.stringify(p.title),'@entry '+p.entry];if(p.stablePages)rows.push('@stable-pages');
  function block(kind,value,text){rows.push('@'+kind+' '+value);for(const line of text.replace(/\r\n|\r/g,'\n').split('\n'))rows.push(line.startsWith('@')?'@'+line:line);rows.push('@end');}
  for(const s of p.scenes){
   rows.push('','@scene '+s.id+' '+JSON.stringify(s.title));if(s.sceneKey)rows.push('@scene-key '+s.sceneKey);
   for(const l of s.lines)block('line',l.speaker+(l.pageId?' '+l.pageId:''),l.text);
   for(const c of s.choices)block('choice',c.target,c.text);
   if(s.next)rows.push('@next '+s.next);
   rows.push('@end-scene');
  }
  return rows.join('\n')+'\n';
 }
 function readText(raw){
  if(typeof raw!=='string'||raw.length>5*1024*1024)throw Error('手稿文字過大');
  const lines=raw.replace(/^\uFEFF/,'').replace(/\r\n|\r/g,'\n').split('\n');let i=0;
  function fail(text){throw Error('第 '+(i+1)+' 行：'+text);}
  function skip(){while(i<lines.length&&!lines[i].trim())i++;}
  function quoted(value){try{const s=JSON.parse(value);if(typeof s!=='string')fail('請使用雙引號字串');return s;}catch(e){fail('標題需使用 JSON 雙引號字串');}}
  function block(){i++;const b=[];while(i<lines.length&&lines[i]!=='@end'){const row=lines[i];if(row.startsWith('@')&&!row.startsWith('@@'))fail('正文以 @ 開頭時須寫成 @@；區塊用 @end 結尾');b.push(row.startsWith('@@')?row.slice(1):row);i++;}if(i>=lines.length)fail('缺少 @end');i++;return b.join('\n');}
  if(lines[i++]!==HEADER)fail('不支援的手稿版本');
  if(!lines[i]?.startsWith('@title '))fail('缺少 @title');const title=quoted(lines[i++].slice(7));
  if(!lines[i]?.startsWith('@entry '))fail('缺少 @entry');const entry=lines[i++].slice(7).trim();if(!ID.test(entry))fail('入口場次 ID 無效');
  const p={schema:1,title,entry,scenes:[]};if(lines[i]==='@stable-pages'){p.stablePages=true;i++;}skip();
  while(i<lines.length){
   const m=lines[i]?.match(/^@scene ([a-z][a-z0-9_]{0,39}) (.+)$/);if(!m)fail('缺少 @scene 場次 ID 與雙引號標題');
   const s={id:m[1],title:quoted(m[2]),lines:[],choices:[],next:''};i++;const key=lines[i]?.match(/^@scene-key (s_[0-9a-f]{32})$/);if(key){s.sceneKey=key[1];i++;}
   while(i<lines.length&&lines[i]!=='@end-scene'){
    if(!lines[i].trim()){i++;continue;}
    const line=lines[i].match(/^@line ([a-z][a-z0-9_]{0,39})(?: (p_[0-9a-f]{32}))?$/);if(line){if(s.choices.length||s.next)fail('選項或接續後不可再寫台詞，請新增場次');if(!Object.prototype.hasOwnProperty.call(C.CAST,line[1]))fail('未知說話者 '+line[1]);s.lines.push({speaker:line[1],text:block(),...(line[2]?{pageId:line[2]}:{})});continue;}
    const c=lines[i].match(/^@choice ([a-z][a-z0-9_]{0,39})$/);if(c){s.choices.push({target:c[1],text:block()});continue;}
    const n=lines[i].match(/^@next ([a-z][a-z0-9_]{0,39})$/);if(n){if(s.next)fail('同一場有兩個 @next');s.next=n[1];i++;continue;}
    fail('未知場次指令');
   }
   if(i>=lines.length)fail('缺少 @end-scene');i++;p.scenes.push(s);if(p.scenes.length>1000)fail('場次超過上限');skip();
  }
  return validated(C.parse(JSON.stringify(p)));
 }
 function paragraphs(raw,title='匯入手稿'){
  if(typeof raw!=='string'||raw.length>5*1024*1024)throw Error('手稿文字過大');
  const text=raw.replace(/^\uFEFF/,'').replace(/\r\n|\r/g,'\n');
  const chunks=text.split(/\n[\t ]*\n(?:[\t ]*\n)*/).filter(x=>x.trim());
  const p={schema:1,title,entry:'start',scenes:[{id:'start',title:'匯入手稿',lines:chunks.map(text=>({speaker:'narrator',text})),choices:[],next:''}]};
  return validated(C.parse(JSON.stringify(p)));
 }
 // V6 explicit syntax only. Unknown prose remains narration; visual notes are
 // preserved separately rather than converted to playable dialogue or cues.
 function v6(raw,title='V6 手稿',sourceName=''){
  if(typeof raw!=='string'||raw.length>5*1024*1024)throw Error('手稿文字過大');
  const chunks=raw.replace(/^\uFEFF/,'').replace(/\r\n|\r/g,'\n').split(/\n[\t ]*\n(?:[\t ]*\n)*/).filter(x=>x.trim());
  const names=Object.fromEntries(Object.entries(C.CAST).map(([id,name])=>[name,id]));
  // 01's legacy author labels remain input-only aliases. All new display labels use the director's new name.
  Object.assign(names,{'埃斯特・魏斯':'nora','Esther':'nora','Esther Weiss':'nora','諾拉':'nora','諾拉・魏斯':'nora','Nora':'nora','Nora Weiss':'nora'});
  const rolePattern=new RegExp('^('+Object.keys(names).sort((a,b)=>b.length-a.length).join('|')+')(?:[（(]內心[）)])?');
  const scenes=[],notes=[],warnings=[];let scene=null,pending='',seenHeading=false,choiceBlock=false;
  const ensure=()=>{if(!scene){scene={id:'start',title:'匯入手稿',lines:[],choices:[],next:''};scenes.push(scene);}return scene;};
  const note=(kind,source,paragraph,detail='')=>{const s=ensure();notes.push({kind,scene:s.id,beforeLine:s.lines.length,source,paragraph,detail,status:'pending'});};
  const marker=/[［\[]((?:主場(?:切換)?[=:：]|顯色[=:：]|單句顯色[=:：]|抽空(?:環境音|聲音)|(?:換|切入)\s*(?:Event\s*)?CG|音效[=:：])[^］\]\n]*)[］\]]/gi;
  for(const [i,chunk] of chunks.entries()){
   const p=i+1,trim=chunk.trim();
   const heading=trim.match(/^(CH\d{1,3}_SC\d{1,3})(?:\s*[｜|]\s*([^\n]*))?$/i);
   if(heading){
    if(pending)throw Error('第 '+p+' 段：前一角色標記沒有正文');
    const id=heading[1].toLowerCase();if(scenes.some(s=>s.id===id))throw Error('重複場次 ID：'+id);
    scene={id,title:heading[2]?.trim()||heading[1],lines:[],choices:[],next:''};scenes.push(scene);seenHeading=true;choiceBlock=false;continue;
   }
   const next=trim.match(/^下一場[：:]\s*(CH\d{1,3}_SC\d{1,3})$/i);
   if(next){const s=ensure();if(s.next)throw Error('同一場重複下一場：'+s.id);s.next=next[1].toLowerCase();choiceBlock=false;continue;}
   if(/^【\s*玩家選項\s*】/.test(trim)){choiceBlock=true;note('choice',chunk,p,'選項待作者填寫明確去向，未推測分支');continue;}
   if(/^【\s*(?:視聽[^】]*|離場備註|鏡頭[^】]*|舞台[^】]*)】/.test(trim)||/^[（(]\s*(?:動作|鏡頭|音效|停頓)(?:[^）)]*)[）)]/.test(trim)){choiceBlock=false;note('direction',chunk,p,'舞台備忘，不直接播放');continue;}
   if(choiceBlock&&/^[A-H][.．、)）]\s*/i.test(trim)){note('choice',chunk,p,'選項待作者指定去向');continue;}
   const marked=[...chunk.matchAll(marker)];
   let content=chunk.replace(marker,'');
   const role=content.trimStart().match(rolePattern);let who='';
   if(role){
    const tail=content.trimStart().slice(role[0].length);
    if(/^[：:]/.test(tail)){who=names[role[1]];content=tail.slice(1);choiceBlock=false;}
    else if(!tail.trim()){if(pending)throw Error('第 '+p+' 段：前一角色標記沒有正文');pending=names[role[1]];if(marked.length)note('direction',chunk,p,marked.map(x=>x[1]).join('；'));choiceBlock=false;continue;}
   }
   if(marked.length)note('direction',chunk,p,marked.map(x=>x[1]).join('；'));
   if(!content.trim())continue;
   if(pending&&who)throw Error('第 '+p+' 段：相鄰角色標記沒有正文');
   if(choiceBlock){note('choice',chunk,p,'選項區段文字待人工核對');continue;}
   const s=ensure();if(s.next)throw Error('第 '+p+' 段：下一場標記後不應再出現正文');
   s.lines.push({speaker:who||pending||'narrator',text:content});pending='';
   if(!who&&/^[^\n：:]{1,16}[：:]/.test(trim)&&!marked.length)warnings.push('第 '+p+' 段有未辨識角色或標籤，照原文保留為旁白');
  }
  if(pending)throw Error('最後角色標記沒有正文');
  if(!seenHeading)warnings.push('未辨識明確 CHxx_SCxx 場次，保留為單一草稿場次');
  if(notes.some(n=>n.kind==='choice'))warnings.push('選項備忘未轉為遊戲分支；作者須設定去向');
  if(scenes.length>1&&scenes.some((s,i)=>i<scenes.length-1&&!s.next))warnings.push('多場次但未明確寫「下一場」，沒有替作者推測路線');
  const p={schema:1,title,entry:scenes[0]?.id,scenes,manuscriptImport:{schema:1,kind:'v6-review',sourceName:String(sourceName||''),notes,warnings}};
  return validated(C.parse(JSON.stringify(p)));
 }
 return {HEADER,exportText,readText,paragraphs,v6};
});
