/* Offline preflight: exact used asset IDs and bounded route analysis, no story prose in report. */
const fs=require('node:fs'),A=require('../editor/asset-core.js'),L=require('../editor/story-core.js');
const [storyFile,catalogFile]=process.argv.slice(2);const out={errors:[],warnings:[],referenced:[],route:null,counts:null};
try{
 if(!storyFile||!catalogFile)throw Error('Usage: audit_story.cjs story.json assets.csv');
 const p=L.parse(fs.readFileSync(storyFile,'utf8')),catalog=A.parseCatalog(fs.readFileSync(catalogFile,'utf8')),byId=new Map(catalog.map(a=>[a.id,a])),used=new Map();
 const ref=(id,context)=>{if(!id)return;if(!used.has(id))used.set(id,new Set());used.get(id).add(context);};
 for(const c of p.direction.compositions){ref(c.layout.background,'composition:'+c.id);for(const s of c.layout.slots){ref(s.asset,'sprite:'+c.id);ref(s.portrait?.asset,'portrait:'+c.id);ref(s.blink?.asset,'blink:'+c.id);}}
 for(const cue of p.direction.cues){if(cue.type==='audio'&&cue.data.action==='play')ref(cue.data.asset,'audio:'+cue.id);if(cue.type==='glass'&&cue.data.show)ref('window_card','glass:'+cue.id);if(cue.type==='transition'&&cue.data.mode==='mask')ref(cue.data.maskAsset,'mask:'+cue.id);}
 for(const adapter of p.interactions||[])for(const e of adapter.evidence||[])ref(e.asset,'evidence:'+adapter.scene);
 const check=L.validate(p,catalog);out.errors.push(...check.errors);out.warnings.push(...check.warnings);
 const script=L.script(p);out.counts={scenes:script.scenes.length,lines:script.scenes.reduce((n,s)=>n+s.lines.length,0),choices:script.scenes.reduce((n,s)=>n+s.choices.length,0),cues:p.direction.cues.length,compositions:p.direction.compositions.length,interactions:(p.interactions||[]).length,cueRules:(p.cueRules||[]).length,continuityRules:(p.continuityRules||[]).length};
 if(!check.errors.length){const scan=L.scan(p);out.route={visited:scan.visited,cap:10000,truncated:scan.truncated,dead:scan.dead.map(d=>d.scene),unreachable:scan.unreachable,cycles:scan.cycles,continuity:scan.continuity,fixedEnding:scan.fixedEnding};
  if(scan.fixedEnding&&(scan.fixedEnding.missing||scan.fixedEnding.unexpected.length))out.errors.push('作者指定固定終點未通過：'+scan.fixedEnding.expected);
  for(const r of scan.continuity){if(r.failures)(r.severity==='error'?out.errors:out.warnings).push('敘事檢核未通過：'+r.id+'（'+r.failures+' 個狀態）');else if(!r.checked)out.warnings.push('敘事檢核尚未觸發：'+r.id);}
  if(scan.dead.length)out.errors.push('可達狀態有無選項死路');
  if(scan.truncated)out.errors.push('路線探索達上限，未完成全路線驗證');
  if(scan.unreachable.length)out.warnings.push('存在未能由入口抵達場次');
  if(scan.cycles.length)out.warnings.push('存在不能抵達收尾的狀態');
 }
 out.referenced=[...used.entries()].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0).map(([id,contexts])=>{const a=byId.get(id);return {id,uses:[...contexts].sort(),known:!!a,category:a?.category??'',review:a?.review??'',use:a?.use??'',path:a?.path??'',engineReady:a?A.engineReady(a):false};});
 for(const a of out.referenced)if(!a.known)out.errors.push('清單未知素材 ID：'+a.id);
}catch(e){out.errors.push(e.message);}
console.log(JSON.stringify(out,null,2));
