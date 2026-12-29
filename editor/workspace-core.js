/* One author-owned project bundle. Existing editors share canonical data, not source files. */
(function(root,factory){const api=typeof module==='object'&&module.exports?factory(require('./core.js'),require('./asset-core.js'),require('./character-core.js'),require('./timeline-core.js'),require('./story-core.js'),require('./localization-core.js')):factory(root.IWTEditor,root.IWTAssets,root.IWTCharacters,root.IWTTimeline,root.IWTStory,root.IWTLocalization);if(typeof module==='object'&&module.exports)module.exports=api;else root.IWTWorkspace=api;})(typeof globalThis!=='undefined'?globalThis:this,function(C,A,P,D,L,T){
 'use strict';const KIND='iwt-workspace',SCHEMA=1,clone=x=>JSON.parse(JSON.stringify(x));
 const TOOL=['script','characters','assets','timeline','story','graph','localization'];
 function fresh(logic=L.fresh()){return {kind:KIND,schema:SCHEMA,title:'IWT 工作區',logic:clone(logic),profiles:P.fresh(),layoutDraft:A.newScene(),translations:[]};}
 function parse(text){const v=JSON.parse(text);if(!v||v.kind!==KIND||v.schema!==SCHEMA||typeof v.title!=='string'||!Array.isArray(v.translations)||v.translations.length>20)throw Error('工作區格式錯誤');L.parse(JSON.stringify(v.logic));P.parse(JSON.stringify(v.profiles));A.parseScene(JSON.stringify(v.layoutDraft));const langs=new Set();for(const t of v.translations){T.parse(JSON.stringify(t));if(langs.has(t.targetLanguage))throw Error('重複語系');langs.add(t.targetLanguage);}return v;}
 function snapshot(w,tool,language=''){
  switch(tool){
   case 'script':return clone(L.script(w.logic));
   case 'characters':return clone(w.profiles);
   case 'assets':return clone({layout:w.layoutDraft,profiles:w.profiles});
   case 'timeline':return clone(w.logic.direction);
   case 'story':case 'graph':return clone(w.logic);
   case 'localization':return clone({source:w.logic,table:w.translations.find(t=>t.targetLanguage===language)||null});
   default:throw Error('未知工具');
  }
 }
 function accept(w,tool,data){
  const next=clone(w);
  switch(tool){
   case 'script':next.logic.direction.script=C.parse(JSON.stringify(data));break;
   case 'characters':next.profiles=P.parse(JSON.stringify(data));break;
   case 'assets':next.layoutDraft=A.parseScene(JSON.stringify(data.layout));break;
   case 'timeline':next.logic.direction=D.parse(JSON.stringify(data));break;
   case 'story':case 'graph':next.logic=L.parse(JSON.stringify(data));break;
   case 'localization':{
    if(!data||!data.table)throw Error('尚未建立翻譯表');const table=T.parse(JSON.stringify(data.table)),v=T.validate(next.logic,table);if(v.errors.length)throw Error(v.errors.join('\n'));
    const i=next.translations.findIndex(t=>t.targetLanguage===table.targetLanguage);if(i>=0)next.translations[i]=table;else next.translations.push(table);break;
   }
   default:throw Error('未知工具');
  }
  return parse(JSON.stringify(next));
 }
 function mergeProfiles(w,seed){
  const next=clone(w),incoming=P.parse(JSON.stringify(seed)),known=new Set(next.profiles.characters.map(c=>c.id)),added=[],skipped=[];
  for(const role of incoming.characters){if(known.has(role.id)){skipped.push(role.id);continue;}next.profiles.characters.push(clone(role));known.add(role.id);added.push(role.id);}
  return {workspace:next,added,skipped};
 }
 function applyProportions(w,seed){const next=clone(w),byId=new Map(P.parse(JSON.stringify(seed)).characters.map(c=>[c.id,c]));const updated=[];for(const c of next.profiles.characters){const s=byId.get(c.id);if(!s||s.heightCm===null||!Array.isArray(s.headRatios))continue;c.heightCm=s.heightCm;c.headRatios=clone(s.headRatios);updated.push(c.id);}return {workspace:next,updated};}
 function addLayout(w,id){if(typeof id!=='string'||!/^[a-z][a-z0-9_]{0,39}$/.test(id))throw Error('請指定小寫構圖 ID');const next=clone(w);if(next.logic.direction.compositions.some(c=>c.id===id))throw Error('構圖 ID 已存在，不覆寫');next.logic.direction.compositions.push({id,layout:clone(next.layoutDraft)});return next;}
 function validate(w,catalog=[]){
  const errors=[],warnings=[],l=L.validate(w.logic,catalog),p=P.validate(w.profiles,catalog),a=A.validateScene(w.layoutDraft,catalog);
  for(const [section,v] of [['劇情',l],['角色',p],['構圖草稿',a]]){errors.push(...v.errors.map(x=>section+'｜'+x));warnings.push(...v.warnings.map(x=>section+'｜'+x));}
  for(const t of w.translations){try{const v=T.validate(w.logic,t);warnings.push(...v.errors.map(e=>t.targetLanguage+' 過期｜'+e));if(v.missing.length)warnings.push(t.targetLanguage+'｜'+v.missing.length+' 條未譯');}catch(e){warnings.push(t.targetLanguage+'｜原稿先修正：'+e.message);}}
  return {errors,warnings,logicErrors:l.errors};
 }
 function buildable(w,catalog=[]){const v=L.validate(w.logic,catalog);if(v.errors.length)throw Error(v.errors.join('\n'));const r=L.scan(w.logic);if(r.dead.length)throw Error('條件死路，不能輸出排演');if(r.fixedEnding&&(r.fixedEnding.missing||r.fixedEnding.unexpected.length))throw Error('作者指定固定終點未通過');if(r.continuity.some(x=>x.severity==='error'&&x.failures))throw Error('作者指定的敘事檢核未通過，請到劇情條件工具查看路線');if(r.truncated)throw Error('路線探索達上限，需人工縮小或核對狀態');return clone(w.logic);}
 return {KIND,SCHEMA,TOOL,fresh,parse,snapshot,accept,mergeProfiles,applyProportions,addLayout,validate,buildable};
});
