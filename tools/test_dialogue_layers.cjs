const assert=require('node:assert/strict'),fs=require('node:fs');
const S=require('../editor/core.js'),T=require('../editor/timeline-core.js'),L=require('../editor/story-core.js');
const script=S.fresh();script.title='NON-CANON LAYER TEST';
script.scenes[0].lines=[{speaker:'vera',text:'First.'},{speaker:'mila',text:'Interjection.'},{speaker:'nora',text:'Another page.'}];script.scenes[0].next='second';
script.scenes.push({id:'second',title:'Second',lines:[{speaker:'narrator',text:'New scene.'}],choices:[],next:''});
const d=T.fresh(script);
for(const [id,line,host,color] of [['first',0,'vera','#ffb46f'],['third',2,'aurelia','#c387ff']]){const c=T.cue(d,id,'start',line,'dialogue');c.data={host,color};d.cues.push(c);}
const p=L.fresh(d);p.lineRules=[{scene:'start',index:1,anchor:L.lineAnchor(p,'start',1),effects:[{kind:'trace',actor:'vera'}]}];
assert.deepEqual(L.validate(p).errors,[]);const a=T.priorState(d,'start',0);T.applyDialogue(a,d.cues[0].data);assert.equal(a.host,'vera');assert.equal(a.lineColor,'#ffb46f');
const b=T.priorState(d,'start',1);assert.equal(b.host,'vera');assert.equal(b.lineColor,'#ffffff');assert.equal(T.SPEAKER_CODES[d.script.scenes[0].lines[1].speaker],'M.STEIN');
const c=T.priorState(d,'start',2);T.applyDialogue(c,d.cues[1].data);assert.equal(c.host,'aurelia');assert.equal(c.lineColor,'#c387ff');
const e=T.priorState(d,'second',0);assert.equal(e.host,'nora');assert.equal(e.lineColor,'#ffffff');
assert.deepEqual(L.afterLines(p,'start',L.initial(p)).traces,['vera']);assert.equal(L.scan(p).visited,2);assert(L.compile(p,{directed:true}).includes('iwt_logic_mila "Interjection."'));
for(const change of [x=>x.at=1,x=>x.data.host='other',x=>x.data.color='blue']){const bad=T.clone(d);change(bad.cues[0]);assert(T.validate(bad).errors.some(x=>x.includes('對話主場')));}
assert.deepEqual(T.parse(JSON.stringify(d)),d);
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(p,null,2));
console.log('OK four layers: actual speaking actor, scene host, per-line reset, story traces and route are separate.');
