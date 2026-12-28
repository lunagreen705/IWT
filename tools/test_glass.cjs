const assert=require('node:assert/strict');const C=require('../editor/core.js'),D=require('../editor/timeline-core.js'),G=require('../editor/glass-core.js'),L=require('../editor/story-core.js');
assert.deepEqual(G.ACTORS.map(a=>G.operations([a]).length),[90,61,319,42,55]);
for(let mask=0;mask<32;mask++){const traces=G.ACTORS.filter((a,i)=>mask&(1<<i));assert.deepEqual(G.operations(traces),G.operations([...traces].reverse()));assert.equal(G.operations(traces).length,traces.reduce((n,a)=>n+G.operations([a]).length,0));}
const s=C.fresh();s.scenes[0].lines=[{speaker:'narrator',text:'Technical glass test.'},{speaker:'nora',text:'Glass remains.'},{speaker:'narrator',text:'Glass hides.'}];const d=D.fresh(s),show=D.cue(d,'glass_show','start',0,'glass'),hide=D.cue(d,'glass_hide','start',2,'glass');hide.data.show=false;d.cues=[show,hide];
const catalog=[{id:'window_card',category:'扉頁',review:'已完成',use:'引擎',path:'game/art/ink/clear-window.png',spec:'400x460'}];
assert.equal(D.validate(d,catalog).errors.length,0);assert.deepEqual(D.priorState(d,'start',1).glass,show.data);assert.equal(D.priorState(d,'start',0).glass,null);assert.deepEqual(D.parse(JSON.stringify(d)),d);
const bad=structuredClone(d);bad.cues[0].data.x=1270;assert(D.validate(bad,catalog).errors.length);
const pending=structuredClone(catalog);pending[0].use='待接入';assert(D.validate(d,pending).warnings.some(x=>x.includes('彩窗')));
const logic=L.fresh(d),before=L.scan(logic);logic.direction.cues=[];assert.deepEqual(L.scan(logic),before);
if(process.argv[2]==='--fixture')require('node:fs').writeFileSync(process.argv[3],JSON.stringify(d));
console.log('OK glass: original operation counts, all 32 combinations, cue prior state, boundaries, approval warnings, no route mutation.');
