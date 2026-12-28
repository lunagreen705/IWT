const A=require('node:assert/strict'),F=require('node:fs'),P=require('node:path'),O=require('node:os'),CP=require('node:child_process');
const L=require('../editor/story-core.js'),G=require('../editor/graph-core.js'),T=require('../editor/localization-core.js');
const root=F.mkdtempSync(P.join(O.tmpdir(),'iwt-interaction-'));
try{
 const file=P.join(root,'source.json');CP.execFileSync('node',[P.join(__dirname,'test_story_editor.cjs'),'--fixture',P.join(root,'draft.rpy'),file]);
 const p=JSON.parse(F.readFileSync(file)),before=L.scan(p),s=L.afterLines(p,'start',L.initial(p));const a=L.newInteraction(p,'start','terminal');a.prompt='Enter an archive code.';a.entries[0].aliases=['W17','INDEX'];a.entries[1].aliases=['SKIP'];p.interactions=[a];
 A.equal(L.validate(p).errors.length,0);A.deepEqual(L.scan(p),before);const available=L.available(p,'start',s);
 A.equal(L.matchCommand(a,available,' w17 ').text,'Wait one minute');A.equal(L.matchCommand(a,available,'SKIP'),null);A.equal(L.matchCommand(a,available,'w17;ls'),null);A.equal(L.matchCommand(a,available,'unknown'),null);
 A(L.compile(p,{directed:true}).includes('menu (iwt_interaction='));A(L.compile(p,{directed:true}).includes('(iwt_index=0) if'));A(!L.compile(p).includes('iwt_index'));
 const duplicate=structuredClone(p);duplicate.interactions[0].entries[1].aliases=['w17'];A(L.validate(duplicate).errors.some(x=>x.includes('重複')));
 const stale=structuredClone(p);stale.direction.script.scenes[0].choices[0].text+='changed';A(L.validate(stale).errors.some(x=>x.includes('互動選項錨點')));
 const renamed=structuredClone(p);G.rename(renamed,'end','ending');A.equal(renamed.interactions[0].entries[0].anchor.target,'ending');G.rename(renamed,'start','beginning');A.equal(renamed.interactions[0].scene,'beginning');A.equal(L.validate(renamed).errors.length,0);
 const table=T.create(p,'en-US');for(const r of table.entries){r.translation=r.key==='interaction_title:start'?'Archive terminal':r.key==='choice:start:0'?'New choice caption':r.source;}
 const translated=T.apply(p,table);A.equal(translated.interactions[0].title,'Archive terminal');A.equal(translated.interactions[0].entries[0].anchor.text,'New choice caption');A.deepEqual(translated.interactions[0].entries[0].aliases,['W17','INDEX']);A.deepEqual(L.scan(translated),before);
 for(const kind of ['investigation','schedule']){const q=structuredClone(p);q.interactions=[L.newInteraction(q,'start',kind)];A.equal(L.validate(q).errors.length,0);A.deepEqual(L.scan(q),before);}
 if(process.argv[2]==='--fixture')F.writeFileSync(process.argv[3],JSON.stringify(p));
 console.log('OK interaction: normal form, visible-command matching and injection rejection, route/state parity, translated prompts/anchors, graph rename and three modes.');
}finally{F.rmSync(root,{recursive:true,force:true});}
