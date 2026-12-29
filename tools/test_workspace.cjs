const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process');
const W=require('../editor/workspace-core.js'),L=require('../editor/story-core.js'),P=require('../editor/character-core.js'),T=require('../editor/localization-core.js');
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'iwt-workspace-'));
try{
 const file=path.join(tmp,'story.json');cp.execFileSync('node',[path.join(__dirname,'test_story_editor.cjs'),'--fixture',path.join(tmp,'draft.rpy'),file]);const logic=JSON.parse(fs.readFileSync(file));let w=W.fresh(logic),before=JSON.stringify(w);
 const script=W.snapshot(w,'script');script.scenes[0].title='Updated title';const n=W.accept(w,'script',script);assert.equal(JSON.stringify(w),before);assert.equal(W.snapshot(n,'timeline').script.scenes[0].title,'Updated title');assert.deepEqual(n.logic.flags,logic.flags);assert.deepEqual(n.logic.choiceRules,logic.choiceRules);
 let bad=W.snapshot(n,'script');bad.scenes[0].lines[0].text='unbound text';let broken=W.accept(n,'script',bad);assert(W.validate(broken).logicErrors.length);assert.throws(()=>W.buildable(broken),/重新綁定/);assert.equal(broken.logic.lineRules[0].anchor.text,'Read first.');
 let profile=P.fresh();profile.characters.push(P.character('nora','Esther',''));w=W.accept(n,'characters',profile);assert.equal(W.snapshot(w,'assets').profiles.characters[0].id,'nora');
 let layout=W.snapshot(w,'assets');layout.layout.title='Test composition';w=W.accept(w,'assets',layout);w=W.addLayout(w,'comp_test');assert.equal(W.snapshot(w,'timeline').compositions[0].layout.title,'Test composition');assert.throws(()=>W.addLayout(w,'comp_test'),/不覆寫/);
 let table=T.create(w.logic,'en-US');table.entries[0].translation='English title';w=W.accept(w,'localization',{table});let second=T.create(w.logic,'ja-JP');w=W.accept(w,'localization',{table:second});assert.equal(w.translations.length,2);assert.equal(W.snapshot(w,'localization','en-US').table.entries[0].translation,'English title');
 assert.deepEqual(W.parse(JSON.stringify(w)),w);assert.equal(W.buildable(w).direction.script.scenes[0].title,'Updated title');assert.deepEqual(W.snapshot(w,'graph'),w.logic);
 assert.deepEqual(L.scan(W.buildable(w)),L.scan(n.logic));
 if(process.argv[2]==='--fixture')fs.copyFileSync(file,process.argv[3]);
 console.log('OK workspace: canonical script/director/logic, preserve original anchors, character/composition handoff, no overwrite, multiple translation tables, JSON round trip and independent build.');
}finally{fs.rmSync(tmp,{recursive:true,force:true});}
