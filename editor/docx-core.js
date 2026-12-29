/* Read-only OOXML body extraction. No remote requests, macros, or embedded objects. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.IWTDocx=api;})(typeof globalThis!=='undefined'?globalThis:this,function(){
 'use strict';
 const MAX_FILE=20*1024*1024,MAX_XML=8*1024*1024,MAX_TEXT=5*1024*1024,MAX_ENTRIES=4096;
 const W='http://schemas.openxmlformats.org/wordprocessingml/2006/main',WS='http://purl.oclc.org/ooxml/wordprocessingml/main';
 const decoder=new TextDecoder('utf-8',{fatal:true});
 function crc32(bytes){let c=0xffffffff;for(const b of bytes){c^=b;for(let k=0;k<8;k++)c=(c>>>1)^((c&1)?0xedb88320:0);}return (c^0xffffffff)>>>0;}
 async function unzipDocument(input){
  const bytes=input instanceof Uint8Array?input:new Uint8Array(input);
  if(bytes.length>MAX_FILE||bytes.length<22)throw Error('DOCX 檔案大小超出限制或不是有效 ZIP');
  const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),u16=o=>v.getUint16(o,true),u32=o=>v.getUint32(o,true);
  let e=-1;
  for(let i=bytes.length-22;i>=Math.max(0,bytes.length-22-65535);i--)if(u32(i)===0x06054b50&&i+22+u16(i+20)===bytes.length){e=i;break;}
  if(e<0)throw Error('DOCX ZIP 結尾損壞');
  const count=u16(e+10),size=u32(e+12),offset=u32(e+16);
  if(u16(e+4)||u16(e+6)||u16(e+8)!==count||count>MAX_ENTRIES||offset+size!==e)throw Error('不支援分割、ZIP64 或異常 DOCX ZIP');
  let pos=offset,entry=null;const names=[];
  for(let i=0;i<count;i++){
   if(pos+46>e||u32(pos)!==0x02014b50)throw Error('DOCX ZIP 目錄損壞');
   const flags=u16(pos+8),method=u16(pos+10),crc=u32(pos+16),packed=u32(pos+20),unpacked=u32(pos+24),nl=u16(pos+28),extra=u16(pos+30),comment=u16(pos+32),local=u32(pos+42),next=pos+46+nl+extra+comment;
   if(next>e||u16(pos+34)!==0)throw Error('DOCX ZIP 目錄超界');
   let name;try{name=decoder.decode(bytes.subarray(pos+46,pos+46+nl));}catch{throw Error('DOCX ZIP 檔名無法辨識');}
   names.push(name);
   if(name==='word/document.xml'){
    if(entry)throw Error('DOCX 有重複正文，拒絕匯入');
    if(flags&1||![0,8].includes(method)||packed>MAX_FILE||unpacked>MAX_XML||!unpacked||local+30>offset||u32(local)!==0x04034b50)throw Error('DOCX 正文已加密、過大或壓縮格式不支援');
    const ln=u16(local+26),le=u16(local+28),start=local+30+ln+le;
    if(start+packed>offset||decoder.decode(bytes.subarray(local+30,local+30+ln))!==name||u16(local+8)!==method||u16(local+6)!==flags)throw Error('DOCX 正文位置／檔名不一致');
    entry={start,packed,unpacked,method,crc};
   }
   pos=next;
  }
  if(pos!==e||!entry)throw Error('找不到 word/document.xml，或 ZIP 目錄不一致');
  if(names.some(n=>/vbaProject\.bin$/i.test(n)))throw Error('含 VBA 巨集的文件不在 DOCX 匯入範圍');
  const packed=bytes.subarray(entry.start,entry.start+entry.packed);let data;
  if(entry.method===0)data=packed;
  else{
   if(typeof DecompressionStream!=='function')throw Error('此瀏覽器不支援 DOCX 解壓；請使用新版 Chromium 或另存 TXT');
   const reader=new Blob([packed]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader();
   const chunks=[];let n=0;
   try{for(;;){const r=await reader.read();if(r.done)break;n+=r.value.length;if(n>MAX_XML||n>entry.unpacked){await reader.cancel();throw Error('DOCX 解壓資料超出安全上限');}chunks.push(r.value);}}finally{reader.releaseLock();}
   data=new Uint8Array(n);let at=0;for(const x of chunks){data.set(x,at);at+=x.length;}
  }
  if(data.length!==entry.unpacked||crc32(data)!==entry.crc)throw Error('DOCX 正文校驗失敗');
  return {xml:decoder.decode(data),names};
 }
 function extract({xml,names=[]}){
  if(typeof DOMParser!=='function')throw Error('此環境無法解析 Word XML');
  if(/<!DOCTYPE|<!ENTITY/i.test(xml))throw Error('DOCX 正文含不支援的 XML 宣告');
  const doc=new DOMParser().parseFromString(xml,'application/xml'),root=doc.documentElement;
  if(root.localName!=='document'||![W,WS].includes(root.namespaceURI)||doc.getElementsByTagName('parsererror').length)throw Error('DOCX Word 正文格式錯誤');
  const ns=root.namespaceURI,warnings=new Set(),paragraphs=[];
  const is=(e,n)=>e.nodeType===1&&e.namespaceURI===ns&&e.localName===n;
  const body=[...root.children].find(x=>is(x,'body'));if(!body)throw Error('Word 文件無正文');
  function paragraph(p){
   let out='';
   function walk(e){
    if(e.nodeType!==1)return;
    if(e.namespaceURI!==ns){if(e.localName==='oMath'||e.localName==='AlternateContent')warnings.add('含公式或替代內容；此類非純文字未匯入');return;}
    if(['del','moveFrom'].includes(e.localName)){warnings.add('含修訂；已刪除／移出的文字未匯入');return;}
    if(['ins','moveTo'].includes(e.localName))warnings.add('含修訂；保留插入／移入的可見文字');
    if(['drawing','pict','object','altChunk','sym','footnoteReference','endnoteReference','commentReference'].includes(e.localName)){warnings.add('圖片、嵌入物、註腳或特殊符號未匯入，請對原稿');return;}
    if(e.localName==='t'){out+=e.textContent;return;}
    if(e.localName==='tab'){out+='\t';return;}
    if(['br','cr'].includes(e.localName)){out+='\n';return;}
    if(e.localName==='noBreakHyphen'){out+='\u2011';return;}
    if(e.localName==='softHyphen'){out+='\u00ad';return;}
    if(e.localName==='instrText'){warnings.add('Word 欄位指令未執行；僅讀可見文字');return;}
    for(const c of e.children)walk(c);
   }
   walk(p);return out;
  }
  function bodyBlock(e){
   if(is(e,'p'))paragraphs.push(paragraph(e));
   else if(is(e,'tbl')){
    warnings.add('含表格：按列及儲存格原順序，以定位字元分隔；請人工核對表格語意');
    for(const tr of e.children)if(is(tr,'tr')){
     const cells=[];for(const tc of tr.children)if(is(tc,'tc')){
      const lines=[];for(const c of tc.children){if(is(c,'p'))lines.push(paragraph(c));else if(is(c,'tbl'))warnings.add('巢狀表格不在本次匯入範圍，請核對原稿');}
      cells.push(lines.join('\n'));
     }paragraphs.push(cells.join('\t'));
    }
   }else if(is(e,'sdt')){warnings.add('含 Word 內容控制項，依內層正文順序擷取');for(const c of e.children)if(is(c,'sdtContent'))for(const q of c.children)bodyBlock(q);}
   else if(!is(e,'sectPr'))warnings.add('部分非段落結構未匯入；請核對原稿');
  }
  for(const e of body.children)bodyBlock(e);
  if(names.some(n=>/^word\/(header|footer|footnotes|endnotes|comments)/.test(n)))warnings.add('頁首頁尾、註腳與批註不屬正文，未匯入');
  const text=paragraphs.join('\n\n');if(text.length>MAX_TEXT)throw Error('Word 正文超過 5 MiB 文字上限');
  if(!text.trim())throw Error('Word 正文沒有可匯入文字');
  return {text,paragraphCount:paragraphs.length,warnings:[...warnings]};
 }
 async function read(bytes){return extract(await unzipDocument(bytes));}
 return {unzipDocument,extract,read,crc32,MAX_FILE,MAX_XML};
});
