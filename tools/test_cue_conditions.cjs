const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process');
const L=require('../editor/story-core.js'),D=require('../editor/timeline-core.js'),G=require('../editor/graph-core.js'),T=require('../editor/localization-core.js');
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'iwt-cue-rules-'));
try{
 const f=path.join(tmp,'story.json');cp.execFileSync('node',[path.join(__dirname,'test_story_editor.cjs'),'--fixture',path.join(tmp,'draft.rpy'),f]);const p=JSON.parse(fs.readFileSync(f));const d=p.direction,cue=D.cue(d,'condition_audio','start',0,'audio');cue.data={channel:'ambience',asset:'amb_test',action:'play',loop:true,volume:.5};d.cues.push(cue);
 p.cueRules=[{cue:cue.id,anchor:L.cueAnchor(p,cue.id),when:[{kind:'flag',flag:'met',op:'eq',value:true},{kind:'trace',actor:'vera',has:true}]}];
 assert.equal(L.validate(p).errors.length,0);const initial=L.initial(p),after=L.afterLines(p,'start',initial);assert(!L.cuePermitted(p,cue.id,initial));assert(L.cuePermitted(p,cue.id,after));assert.deepEqual(D.priorState(d,'start',1,c=>L.cuePermitted(p,c.id,initial)).loops,{});assert(D.priorState(d,'start',1,c=>L.cuePermitted(p,c.id,after)).loops.ambience);
 const stale=structuredClone(p);stale.direction.cues[0].data.volume=.7;assert(!L.cueRuleCurrent(stale,cue.id));assert(L.validate(stale).errors.some(e=>e.includes('演出條件錨點')));
 const bad=structuredClone(p);bad.cueRules[0].when[0].flag='missing';assert(L.validate(bad).errors.length);
 const prev=L.scan(p),normal=structuredClone(p);delete normal.cueRules;assert.deepEqual(L.scan(normal),prev);
 const renamed=structuredClone(p);G.rename(renamed,'start','beginning');assert(L.cueRuleCurrent(renamed,cue.id));assert.equal(L.validate(renamed).errors.length,0);
 const table=T.create(p,'en-US');for(const r of table.entries)r.translation=r.key==='line:start:0'?'Translated technical line.':r.source;const translated=T.apply(p,table);assert(L.cueRuleCurrent(translated,cue.id));assert.deepEqual(L.scan(translated),prev);assert.deepEqual(translated.cueRules[0].when,p.cueRules[0].when);
 if(process.argv[2]==='--fixture')fs.writeFileSync(process.argv[3],JSON.stringify(p));
 console.log('OK cue conditions: typed flags/traces, exact cue anchors, prior-state filter, graph rename, localization, identical route graph.');
}finally{fs.rmSync(tmp,{recursive:true,force:true});}
