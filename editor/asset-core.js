/* Offline scene tooling. No runtime-game dependencies or hardcoded paths. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.IWTAssets=api;})(typeof globalThis!=='undefined'?globalThis:this,function(){
 'use strict';
 const WIDTH=1280,HEIGHT=720,DIALOGUE=188,SCHEMA=1;
 const COLUMNS=['id','類別','審核','使用','路徑','規格','場景或事件','備註'];
 const ID=/^[a-z][a-z0-9_]*$/;
 const isNum=v=>typeof v==='number'&&Number.isFinite(v);
 function csvRows(source){
  if(typeof source!=='string')throw Error('CSV 格式錯誤');
  let s=source.replace(/^\uFEFF/,''),rows=[],row=[],field='',quoted=false,closed=false;
  const pushField=()=>{row.push(field);field='';closed=false;};
  const pushRow=()=>{pushField();if(row.length!==1||row[0]!=='')rows.push(row);row=[];};
  for(let i=0;i<s.length;i++){const c=s[i];
   if(quoted){if(c==='"'){if(s[i+1]==='"'){field+='"';i++;}else{quoted=false;closed=true;}}else field+=c;continue;}
   if(closed&&c!==','&&c!=='\r'&&c!=='\n')throw Error('CSV 引號後含非法字元');
   if(c==='"'){if(field)throw Error('CSV 引號位置錯誤');quoted=true;}
   else if(c===',')pushField();
   else if(c==='\r'||c==='\n'){if(c==='\r'&&s[i+1]==='\n')i++;pushRow();}
   else field+=c;
  }
  if(quoted)throw Error('CSV 引號未關閉');
  if(row.length||field||closed)pushRow();return rows;
 }
 function safePath(path){return typeof path==='string'&&path.length>0&&!path.startsWith('/')&&!path.includes('\\')&&!/[\x00-\x1f\x7f:#?%]/.test(path)&&path.split('/').every(x=>x&&x!=='.'&&x!=='..');}
 function parseCatalog(text){const rows=csvRows(text);const head=rows.shift();if(!head||head.join('\0')!==COLUMNS.join('\0'))throw Error('需要 IWT docs/assets.csv 八欄清單');
  const ids=new Set(),paths=new Set();return rows.map((r,i)=>{
   if(r.length!==COLUMNS.length)throw Error(`第 ${i+2} 列不是 8 欄`);
   const [id,category,review,use,path,spec,context,note]=r;
   if(!ID.test(id)||ids.has(id))throw Error(`ID 無效或重複：${id}`);ids.add(id);
   if(!['待審','已完成','需修正','尚未製作'].includes(review)||!['引擎','網頁','參考','待接入'].includes(use))throw Error(`狀態無效：${id}`);
   if(path&&(!safePath(path)||paths.has(path)))throw Error(`素材路徑無效或重複：${id}`);if(path)paths.add(path);
   if(review==='尚未製作'&&path)throw Error(`未製作素材不應有路徑：${id}`);
   return {id,category,review,use,path,spec,context,note};
  });
 }
 function imageAsset(a){return !!a&&safePath(a.path)&&/\.(png|webp|jpe?g|svg)$/i.test(a.path);}
 function backgroundAsset(a){return imageAsset(a)&&['背景','事件圖'].includes(a.category);}
 function spriteAsset(a){return imageAsset(a)&&a.category==='立繪'&&/(透明\s*PNG|RGBA)/i.test(a.spec)&&!/(圖集|每格|atlas)/i.test(a.spec)&&a.path.toLowerCase().endsWith('.png');}
 function assetExtent(a){const m=a?.spec?.match(/^(\d+)x(\d+)/i);return m?{w:Number(m[1]),h:Number(m[2])}:null;}
 function validCrop(c,a){const b=assetExtent(a);return c==null||!!c&&[c.x,c.y,c.w,c.h].every(Number.isInteger)&&c.x>=0&&c.y>=0&&c.w>0&&c.h>0&&(!b||(c.x+c.w<=b.w&&c.y+c.h<=b.h));}
 function spriteSlotAsset(a,slot){return spriteAsset(a)&&validCrop(slot?.crop,a)||!!slot?.crop&&imageAsset(a)&&a.category==='立繪'&&/\.png$/i.test(a.path)&&validCrop(slot.crop,a);}
 function frameSize(a,crop){return crop?{w:crop.w,h:crop.h}:assetExtent(a);}
 function validBlink(blink,base,catalog){if(!base?.asset||!blink||typeof blink.asset!=='string'||!blink.asset||!Number.isInteger(blink.interval)||blink.interval<1000||blink.interval>15000||!Number.isInteger(blink.duration)||blink.duration<60||blink.duration>500||blink.duration>=blink.interval)return false;const byId=new Map(catalog.map(a=>[a.id,a]));const first=byId.get(base.asset),second=byId.get(blink.asset);if(!validCrop(blink.crop,second))return false;if(catalog.length&&!spriteSlotAsset(second,blink))return false;const a=frameSize(first,base.crop),b=frameSize(second,blink.crop);return !a||!b||a.w===b.w&&a.h===b.h;}
 function engineReady(a){return !!a&&a.review==='已完成'&&a.use==='引擎'&&safePath(a.path);}
 function filterCatalog(assets,{query='',category='',review='',use=''}={}){const q=query.trim().toLowerCase();return assets.filter(a=>(!category||a.category===category)&&(!review||a.review===review)&&(!use||a.use===use)&&(!q||Object.values(a).join(' ').toLowerCase().includes(q)));}
 function normalizeManifest(files){const index=new Map();for(const f of files){const path=f.webkitRelativePath||f.relativePath;if(typeof path!=='string')continue;const slash=path.indexOf('/');if(slash<0)continue;const rel=path.slice(slash+1);if(safePath(rel)){if(index.has(rel))throw Error('資料夾內路徑重複：'+rel);index.set(rel,f);}}return index;}
 function alphaBounds(data,w,h,threshold=24){if(!Number.isInteger(w)||!Number.isInteger(h)||w<1||h<1||data.length!==w*h*4)throw Error('像素資料格式錯誤');let left=w,top=h,right=-1,bottom=-1;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){if(data[(y*w+x)*4+3]>=threshold){if(x<left)left=x;if(x>right)right=x;if(y<top)top=y;if(y>bottom)bottom=y;}}
  if(right<0)return null;
  // Foot anchor: midpoint of opaque pixels in the lowest 2% of the visible figure.
  const start=Math.max(top,bottom-Math.max(1,Math.round((bottom-top+1)*.02))+1);let lo=w,hi=-1;
  for(let y=start;y<=bottom;y++)for(let x=left;x<=right;x++)if(data[(y*w+x)*4+3]>=threshold){lo=Math.min(lo,x);hi=Math.max(hi,x);}
  return {w,h,left,top,right:right+1,bottom:bottom+1,anchorX:(lo+hi+1)/2,anchorY:bottom+1};
 }
 function newScene(){return {schema:SCHEMA,title:'構圖草稿',background:'',dialogueGuide:true,slots:[]};}
 function newSlot(asset,x=WIDTH/2,feet=HEIGHT-20,height=440){return {asset,x,feet,height,offsetX:0,offsetY:0};}
 function slotRect(slot,m){const visible=m.bottom-m.top;if(!isNum(visible)||visible<=0)throw Error('立繪沒有可見範圍');const scale=slot.height/visible;const x=slot.x-(m.anchorX+slot.offsetX)*scale,y=slot.feet-(m.anchorY+slot.offsetY)*scale;return {x,y,width:m.w*scale,height:m.h*scale,visibleLeft:x+m.left*scale,visibleTop:y+m.top*scale,visibleRight:x+m.right*scale,visibleBottom:y+m.bottom*scale};}
 function validateScene(p,catalog=[]){const errors=[],warnings=[];if(!p||p.schema!==SCHEMA||typeof p.title!=='string'||typeof p.background!=='string'||typeof p.dialogueGuide!=='boolean'||!Array.isArray(p.slots)||p.slots.length>16)return {errors:['不支援的構圖格式'],warnings:[]};
  const byId=new Map(catalog.map(a=>[a.id,a]));const check=(id,kind,slot)=>{if(!ID.test(id)){errors.push(`無效素材 ID：${id}`);return;}if(!catalog.length)return;const a=byId.get(id);if(!a){errors.push(`清單未找到：${id}`);return;}if(!(kind==='bg'?backgroundAsset(a):kind==='portrait'?imageAsset(a)&&validCrop(slot?.crop,a):spriteSlotAsset(a,slot)))errors.push(`素材類型不合：${id}`);if(!engineReady(a))warnings.push(`${id}｜${a.review}・${a.use}，僅供預覽，未可正式接入`);};
  if(p.background)check(p.background,'bg');for(const [i,s] of p.slots.entries()){if(!s||typeof s.asset!=='string'||!['x','feet','height','offsetX','offsetY'].every(k=>isNum(s[k]))||s.x<0||s.x>WIDTH||s.feet<0||s.feet>HEIGHT||s.height<20||s.height>1200||Math.abs(s.offsetX)>1024||Math.abs(s.offsetY)>1536){errors.push(`第 ${i+1} 個角色配置無效`);continue;}if(!validCrop(s.crop,byId.get(s.asset))||(s.character!==undefined&&(typeof s.character!=='string'||!ID.test(s.character)))||(s.variant!==undefined&&(typeof s.variant!=='string'||!ID.test(s.variant)))){errors.push(`第 ${i+1} 個角色裁切或配置 ID 無效`);continue;}check(s.asset,'sprite',s);if(s.portrait!==undefined){const r=s.portrait;if(!r||typeof r.asset!=='string'||!validCrop(r.crop,byId.get(r.asset)))errors.push(`第 ${i+1} 個頭像配置無效`);else check(r.asset,'portrait',r);}if(s.blink!==undefined){if(!validBlink(s.blink,s,catalog))errors.push(`第 ${i+1} 個眨眼差分尺寸、裁切或時間無效`);else check(s.blink.asset,'sprite',s.blink);}}
  return {errors,warnings:[...new Set(warnings)]};
 }
 function parseScene(text){const p=JSON.parse(text),v=validateScene(p);if(v.errors.length)throw Error(v.errors.join('\n'));return p;}
 return {WIDTH,HEIGHT,DIALOGUE,SCHEMA,parseCatalog,safePath,normalizeManifest,imageAsset,backgroundAsset,spriteAsset,spriteSlotAsset,validCrop,assetExtent,frameSize,validBlink,engineReady,filterCatalog,alphaBounds,newScene,newSlot,slotRect,validateScene,parseScene};
});
