const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process');
const L=require('../editor/story-core.js'),T=require('../editor/localization-core.js');
const root=fs.mkdtempSync(path.join(os.tmpdir(),'iwt-evidence-'));
try{
 const file=path.join(root,'story.json');cp.execFileSync('node',[path.join(__dirname,'test_story_editor.cjs'),'--fixture',path.join(root,'draft.rpy'),file]);const p=JSON.parse(fs.readFileSync(file));const before=L.scan(p);
 const r=L.newInteraction(p,'start','investigation');r.evidence=[{asset:'sheet_old',title:'Old record',note:'Technical note.'},{asset:'sheet_new',title:'New record',note:'Do not infer differences.'}];p.interactions=[r];
 const catalog=[{id:'sheet_old',category:'道具',review:'已完成',use:'引擎',path:'game/art/old.png'},{id:'sheet_new',category:'道具',review:'尚未製作',use:'待接入',path:''}];
 const v=L.validate(p,catalog);assert(!v.errors.length&&v.warnings.some(x=>x.includes('sheet_new')));assert.deepEqual(L.scan(p),before);
 const wrong=structuredClone(catalog);wrong[1].category='音效';assert(L.validate(p,wrong).errors.length);
 const unknown=structuredClone(p);unknown.interactions[0].evidence[1].asset='missing';assert(L.validate(unknown,catalog).errors.length);
 const dupe=structuredClone(p);dupe.interactions[0].evidence[1].asset='sheet_old';assert(L.validate(dupe,catalog).errors.length);
 const mode=structuredClone(p);mode.interactions[0].kind='schedule';assert(L.validate(mode,catalog).errors.length);
 const table=T.create(p,'en-US');for(const x of table.entries)x.translation=x.key==='evidence_title:start:sheet_old'?'Archived record':x.source;
 const t=T.apply(p,table);assert(t.interactions[0].evidence[0].title==='Archived record'&&t.interactions[0].evidence[0].asset==='sheet_old');assert.deepEqual(L.scan(t),before);
 assert(L.compile(p,{directed:true}).includes('sheet_old'));assert(!L.compile(p,{directed:false}).includes('sheet_old'));
 if(process.argv[2]==='--fixture')fs.writeFileSync(process.argv[3],JSON.stringify(p));
 console.log('OK evidence: known missing warnings, unknown/wrong/duplicate rejection, translations, no route mutation, native adapter only.');
}finally{fs.rmSync(root,{recursive:true,force:true})}
