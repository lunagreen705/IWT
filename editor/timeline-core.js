/* Script-driven direction data: reusable, deterministic, no player/runtime mutation. */
(function(root,factory){const api=typeof module==='object'&&module.exports?factory(require('./core.js'),require('./asset-core.js'),require('./visual-core.js')):factory(root.IWTEditor,root.IWTAssets,root.IWTVisual);if(typeof module==='object'&&module.exports)module.exports=api;else root.IWTTimeline=api;})(typeof globalThis!=='undefined'?globalThis:this,function(S,A,V){
 'use strict';
 const KIND='iwt-direction',SCHEMA=1,CHANNELS=['music','ambience','sfx','detail'],TYPES=['composition','camera','shake','transition','effect','motion','lighting','glass','audio','dialogue'];
 const SPEAKER_CODES=Object.freeze({nora:"N.WEISS",vera:"V.STEIN",mila:"M.STEIN",laurent:"T.LAURENT",gideon:"G.VOSS",aurelia:"A.WEBER",narrator:""});
 const HOSTS=Object.freeze({nora:{color:'#d7dfdf',cursor:'_'},vera:{color:'#50da98',cursor:'—'},mila:{color:'#f04454',cursor:'■'},laurent:{color:'#80bbff',cursor:'◎'},gideon:{color:'#ffe362',cursor:'▲'},aurelia:{color:'#c387ff',secondary:'#ff943e',cursor:'╫'}});
 const ID=/^[a-z][a-z0-9_]{0,63}$/;const finite=n=>typeof n==='number'&&Number.isFinite(n);const inRange=(n,lo,hi)=>finite(n)&&n>=lo&&n<=hi;
 const clone=p=>JSON.parse(JSON.stringify(p));const cameraDefault=()=>({x:640,y:360,zoom:1,duration:0});
 function fresh(script=S.fresh()){return {kind:KIND,schema:SCHEMA,script:clone(script),compositions:[],cues:[]};}
 function anchor(script,scene,line){const s=script.scenes.find(x=>x.id===scene);const l=s?.lines[line];return l?{speaker:l.speaker,text:l.text,...(l.pageId?{pageId:l.pageId}:{})}:null;}
 function cue(p,id,scene,line,type){if(!anchor(p.script,scene,line))throw Error('找不到指定台詞');let data;if(type==='composition')data={composition:p.compositions[0]?.id||'',opacity:1};else if(type==='camera')data=cameraDefault();else if(type==='shake')data={amplitude:8,duration:400};else if(type==='transition')data={duration:450,mode:'dissolve'};else if(type==='effect')data={mode:'rain',intensity:.3};else if(type==='motion')data=V.motionDefault(p.compositions.flatMap(c=>c.layout.slots).find(s=>s.character)?.character||'');else if(type==='lighting')data={target:'scene',actor:'',color:'#b4c8db',opacity:.2,blur:0};else if(type==='glass')data={show:true,x:850,y:50,scale:.75,opacity:1};else if(type==='dialogue')data={host:'keep',color:''};else if(type==='audio')data={channel:'sfx',action:'play',asset:'',loop:false,volume:1,fadeIn:0,fadeOut:0,ramp:0};else throw Error('未知 cue 類型');return {id,scene,line,anchor:anchor(p.script,scene,line),at:0,type,data};}
 function audioAsset(a,channel){if(!a)return false;if(channel==='music')return a.category==='原創配樂';if(channel==='ambience')return a.category==='環境音';return ['音效','介面音效'].includes(a.category);}
 function validate(p,catalog=[]){const errors=[],warnings=[];if(!p||p.kind!==KIND||p.schema!==SCHEMA||!p.script||!Array.isArray(p.compositions)||!Array.isArray(p.cues)||p.compositions.length>256||p.cues.length>10000)return {errors:['時間軸格式不支援'],warnings:[]};
  const scriptCheck=S.validate(p.script);errors.push(...scriptCheck.errors.map(x=>'劇本：'+x));warnings.push(...scriptCheck.warnings.map(x=>'劇本：'+x));
  // The draft parser can preserve incomplete text and broken routes, but not malformed structures.
  try{S.parse(JSON.stringify(p.script));}catch(e){return {errors:[...errors,'劇本結構不合法：'+e.message],warnings};}
  const byId=new Map(catalog.map(a=>[a.id,a])),comps=new Set(),ids=new Set(),actors=new Set();
  for(const c of p.compositions){if(!c||typeof c.id!=='string'||!ID.test(c.id)||comps.has(c.id)){errors.push('構圖 ID 缺少、無效或重複');continue;}comps.add(c.id);for(const s of Array.isArray(c.layout?.slots)?c.layout.slots:[])if(s?.character)actors.add(s.character);const r=A.validateScene(c.layout,catalog);errors.push(...r.errors.map(x=>`${c.id}：${x}`));warnings.push(...r.warnings.map(x=>`${c.id}：${x}`));}
  for(const c of p.cues){if(!c||typeof c.id!=='string'||!ID.test(c.id)||ids.has(c.id)||typeof c.scene!=='string'||!Number.isInteger(c.line)||c.line<0||!Number.isInteger(c.at)||!inRange(c.at,0,30000)||!TYPES.includes(c.type)||!c.data||typeof c.data!=='object'){errors.push('Cue ID、頁錨點、時間或類型無效');continue;}ids.add(c.id);
   const expected=anchor(p.script,c.scene,c.line);if(!expected||!c.anchor||c.anchor.speaker!==expected.speaker||c.anchor.text!==expected.text||c.anchor.pageId&&c.anchor.pageId!==expected.pageId)errors.push(`${c.id}｜台詞已移動或改寫，請重新綁定頁錨點`);
   const d=c.data;
   if(c.type==='composition'){if(typeof d.composition!=='string'||!comps.has(d.composition)||!inRange(d.opacity,0,1))errors.push(`${c.id}｜構圖或背景不透明度無效`);}
   if(c.type==='camera'&&(!inRange(d.x,0,A.WIDTH)||!inRange(d.y,0,A.HEIGHT)||!inRange(d.zoom,1,3)||!Number.isInteger(d.duration)||!inRange(d.duration,0,30000)))errors.push(`${c.id}｜鏡頭中心、倍率或持續時間無效`);
   if(c.type==='shake'&&(!inRange(d.amplitude,0,35)||!Number.isInteger(d.duration)||!inRange(d.duration,0,3000)))errors.push(`${c.id}｜震動振幅或時間無效`);
   if(c.type==='transition'&&(!Number.isInteger(d.duration)||!inRange(d.duration,0,10000)||!V.TRANSITIONS.includes(d.mode===undefined?'dissolve':d.mode)))errors.push(`${c.id}｜轉場模式或時間無效`);
   if(c.type==='transition'&&d.mode==='mask'){
    if(typeof d.maskAsset!=='string'||!ID.test(d.maskAsset)||typeof d.reverse!=='boolean'||![1,2,4,8,16,32,64,128,256].includes(d.ramp))errors.push(c.id+'｜遮罩需素材 ID、方向及合法漸變長度');
    if(catalog.length){const a=catalog.find(a=>a.id===d.maskAsset);if(!a||a.category!=='動效'||a.path&&!/\.png$/i.test(a.path))errors.push(c.id+'｜遮罩需動效 PNG 素材');else if(!A.engineReady(a)||!A.imageAsset(a))warnings.push(c.id+'｜遮罩尚未核准／交件；預設以普通淡接替代');}
   }
   if(c.type==='glass'){
    if(typeof d.show!=='boolean'||!inRange(d.x,0,1280)||!inRange(d.y,0,720)||!inRange(d.scale,.25,1)||!inRange(d.opacity,0,1)||d.x+400*d.scale>1280||d.y+460*d.scale>720)errors.push(c.id+'｜彩窗需保持完整 400×460 比例並位於舞台內');
    if(d.show&&catalog.length){const card=catalog.find(a=>a.id==='window_card');if(!card||card.category!=='扉頁')errors.push(c.id+'｜找不到原有 window_card 扉頁');else if(!A.imageAsset(card)||!A.engineReady(card))warnings.push(c.id+'｜原彩窗缺件／未核准，正式排演不顯示');}
   }
   if(c.type==='effect'&&(!V.EFFECTS.includes(d.mode)||!inRange(d.intensity,0,1)))errors.push(`${c.id}｜特效模式或強度無效`);
   if(c.type==='motion'&&(!actors.has(d.actor)||!inRange(d.dx,-1280,1280)||!inRange(d.dy,-720,720)||!inRange(d.scale,.5,1.8)||!inRange(d.opacity,0,1)||!Number.isInteger(d.duration)||!inRange(d.duration,0,10000)||typeof d.breath!=='boolean'))errors.push(`${c.id}｜人物動作角色或位移／縮放／透明度／時間無效`);
   if(c.type==='lighting'&&(!['scene','actor'].includes(d.target)||d.target==='actor'&&!actors.has(d.actor)||typeof d.color!=='string'||!/^#[0-9a-fA-F]{6}$/.test(d.color)||!inRange(d.opacity,0,.65)||!inRange(d.blur,0,12)||d.target==='actor'&&d.blur!==0))errors.push(`${c.id}｜光影目標、色碼、濃度或背景模糊無效`);
   if(c.type==='dialogue'&&(c.at!==0||!['keep',...Object.keys(HOSTS)].includes(d.host)||typeof d.color!=='string'||d.color!==''&&!/^#[0-9a-fA-F]{6}$/.test(d.color)))errors.push(c.id+'｜對話主場／句色必須在頁面 0 ms、角色或 keep、空白或六位色碼');
   if(c.type==='audio'){
    if(!CHANNELS.includes(d.channel)||!['play','stop','volume'].includes(d.action)||typeof d.asset!=='string'||typeof d.loop!=='boolean'||!inRange(d.volume,0,1)||['fadeIn','fadeOut','ramp'].some(k=>d[k]!==undefined&&(!Number.isInteger(d[k])||!inRange(d[k],0,10000)))){errors.push(`${c.id}｜聲道或動作、音量無效`);continue;}
    if(d.action==='play'){
     if(!ID.test(d.asset))errors.push(`${c.id}｜播放必須指定素材 ID`);
     if(d.loop&&!['music','ambience'].includes(d.channel))errors.push(`${c.id}｜單次音效聲道不可循環`);
     if(catalog.length){const a=byId.get(d.asset);if(!audioAsset(a,d.channel))errors.push(`${c.id}｜聲音素材類別不合：${d.asset}`);else if(!A.engineReady(a))warnings.push(`${c.id}｜${d.asset} ${a.review}／${a.use}（缺件時靜音）`);}
    }
   }
  }
  const shakes=new Map();for(const c of p.cues)if(c&&c.type==='shake'){const k=c.scene+':'+c.line;if(!shakes.has(k))shakes.set(k,[]);shakes.get(k).push(c);}for(const a of p.cues)if(a&&a.type==='camera'&&a.data?.duration>0)for(const b of shakes.get(a.scene+':'+a.line)||[])if(b.at>=a.at&&b.at<a.at+a.data.duration)warnings.push(`${a.id}/${b.id}｜運鏡與震動時間重疊，原生排演可能直接採鏡頭目標；建議分段`);
  return {errors:[...new Set(errors)],warnings:[...new Set(warnings)]};
 }
 function parse(text){const p=JSON.parse(text);if(!p||p.kind!==KIND||p.schema!==SCHEMA||!Array.isArray(p.compositions)||!Array.isArray(p.cues)||p.compositions.length>256||p.cues.length>10000)throw Error('時間軸格式不支援');S.parse(JSON.stringify(p.script));
  // Persist incomplete/moved anchors safely, but reject malformed data that the form cannot edit.
  for(const c of p.compositions){if(!c||typeof c.id!=='string'||!ID.test(c.id)||!c.layout||A.validateScene(c.layout).errors.length)throw Error('構圖格式不支援');}
  for(const c of p.cues){if(!c||typeof c.id!=='string'||!ID.test(c.id)||typeof c.scene!=='string'||!Number.isInteger(c.line)||!Number.isInteger(c.at)||!TYPES.includes(c.type)||!c.data||typeof c.data!=='object'||!c.anchor||typeof c.anchor.speaker!=='string'||typeof c.anchor.text!=='string')throw Error('Cue 格式不支援');}
  if(new Set(p.compositions.map(c=>c.id)).size!==p.compositions.length||new Set(p.cues.map(c=>c.id)).size!==p.cues.length)throw Error('重複 ID');return p;
 }
 function ordered(p,scene,line){return p.cues.map((c,i)=>({c,i})).filter(x=>x.c.scene===scene&&x.c.line===line).sort((a,b)=>a.c.at-b.c.at||a.i-b.i).map(x=>x.c);}
 function priorState(p,scene,line,allow=()=>true){const state={composition:'',opacity:1,camera:cameraDefault(),effect:{mode:'off',intensity:0},motions:{},actorLights:{},sceneLight:null,glass:null,loops:{},host:'nora',lineColor:'#ffffff'};const prior=p.cues.map((c,i)=>({c,i})).filter(x=>x.c.scene===scene&&x.c.line<line&&allow(x.c)).sort((a,b)=>a.c.line-b.c.line||a.c.at-b.c.at||a.i-b.i).map(x=>x.c);
  for(const c of prior){const d=c.data;if(c.type==='composition'){state.composition=d.composition;state.opacity=d.opacity;state.motions={};state.actorLights={};}if(c.type==='motion')state.motions[d.actor]={...d,duration:0};if(c.type==='lighting'){if(d.target==='scene')state.sceneLight={...d};else state.actorLights[d.actor]={...d};}if(c.type==='camera')state.camera={...d,duration:0};if(c.type==='effect')state.effect={...d};if(c.type==='glass')state.glass={...d};if(c.type==='dialogue'&&d.host!=='keep'&&HOSTS[d.host])state.host=d.host;if(c.type==='audio'){if(d.action==='stop')delete state.loops[d.channel];else if(d.action==='volume'){if(state.loops[d.channel])state.loops[d.channel]={...state.loops[d.channel],volume:d.volume};}else if(d.loop)state.loops[d.channel]={...d};else delete state.loops[d.channel];}}
  return state;
 }
 function applyDialogue(state,d){if(d.host!=='keep'&&HOSTS[d.host])state.host=d.host;state.lineColor=d.color||'#ffffff';return state;}
 function replaceScript(p,next){const r=clone(p);r.script=clone(next);return r;}
 function rebind(p,id,scene,line){const c=p.cues.find(x=>x.id===id),a=anchor(p.script,scene,line);if(!c||!a)throw Error('無法重新綁定');c.scene=scene;c.line=line;c.anchor=a;}
 return {KIND,SCHEMA,CHANNELS,TYPES,HOSTS,SPEAKER_CODES,applyDialogue,fresh,clone,anchor,cue,validate,parse,ordered,priorState,replaceScript,rebind,audioAsset,cameraDefault};
});
