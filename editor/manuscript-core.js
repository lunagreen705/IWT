/* Author-facing manuscript exchange: deterministic, readable, no inferred story logic. */
(function(root,factory){const api=typeof module==='object'&&module.exports?factory(require('./core.js')):factory(root.IWTEditor);if(typeof module==='object'&&module.exports)module.exports=api;else root.IWTManuscript=api;})(typeof globalThis!=='undefined'?globalThis:this,function(C){
 'use strict';
 const HEADER='@iwt-manuscript 1',ID=/^[a-z][a-z0-9_]{0,39}$/;
 function validated(p){const v=C.validate(p);if(v.errors.length)throw Error(v.errors.join('\n'));return p;}
 function exportText(p){
  validated(p);const rows=[HEADER,'@title '+JSON.stringify(p.title),'@entry '+p.entry];
  function block(kind,value,text){rows.push('@'+kind+' '+value);for(const line of text.replace(/\r\n|\r/g,'\n').split('\n'))rows.push(line.startsWith('@')?'@'+line:line);rows.push('@end');}
  for(const s of p.scenes){
   rows.push('','@scene '+s.id+' '+JSON.stringify(s.title));
   for(const l of s.lines)block('line',l.speaker,l.text);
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
  const p={schema:1,title,entry,scenes:[]};skip();
  while(i<lines.length){
   const m=lines[i]?.match(/^@scene ([a-z][a-z0-9_]{0,39}) (.+)$/);if(!m)fail('缺少 @scene 場次 ID 與雙引號標題');
   const s={id:m[1],title:quoted(m[2]),lines:[],choices:[],next:''};i++;
   while(i<lines.length&&lines[i]!=='@end-scene'){
    if(!lines[i].trim()){i++;continue;}
    const line=lines[i].match(/^@line ([a-z][a-z0-9_]{0,39})$/);if(line){if(s.choices.length||s.next)fail('選項或接續後不可再寫台詞，請新增場次');if(!Object.prototype.hasOwnProperty.call(C.CAST,line[1]))fail('未知說話者 '+line[1]);s.lines.push({speaker:line[1],text:block()});continue;}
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
 return {HEADER,exportText,readText,paragraphs};
});
