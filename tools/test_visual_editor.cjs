const assert=require('node:assert/strict'),S=require('../editor/core.js'),T=require('../editor/timeline-core.js'),V=require('../editor/visual-core.js');
const traces=['vera','mila','laurent','gideon','aurelia'];
for(const mode of V.EFFECTS){const a=V.particles(mode,.5,1000,false,traces),b=V.particles(mode,.5,1000,false,traces);assert.deepEqual(a,b);assert(a.every(x=>x.alpha<=.3));assert.deepEqual(V.particles(mode,.5,1000,true,traces),V.particles(mode,.5,2000,true,traces));if(mode!=='off'){assert(a.length>0);assert.notDeepEqual(a,V.particles(mode,.5,2300,false,traces));}}
assert.deepEqual(V.particles('trace_echo',1,1000,false,[]),[]);
assert.deepEqual(V.particles('trace_echo',1,1000,false,['nora','unknown']),[]);
assert(!V.activeEffect({mode:'trace_echo',intensity:.8},[]));
assert(V.activeEffect({mode:'trace_echo',intensity:.8},['mila']));
const colors={vera:['#50da98'],mila:['#f04454'],laurent:['#80bbff'],gideon:['#ffe362'],aurelia:['#c387ff','#ff943e']};
for(let mask=0;mask<32;mask++){
 const active=traces.filter((_,i)=>mask&(1<<i)),ops=V.particles('trace_echo',1,1250,false,active);
 assert.deepEqual(new Set(ops.map(x=>x.color)),new Set(active.flatMap(x=>colors[x])));
 assert.deepEqual(ops,V.particles('trace_echo',1,1250,false,[...active].reverse()));
 assert(ops.every(x=>x.y<460&&(!('y2'in x)||x.y2<460)&&x.alpha<=.220001));
}
assert(V.particles('window_light',1,0).every(x=>x.color==='#d7dfdf'&&x.alpha<=.120001));
assert(V.particles('paper_dust',1,0).length===32);
for(const mode of ['paper_dust','window_light','trace_echo'])assert.deepEqual(V.particles(mode,0,1000,false,traces),[]);
assert.deepEqual(V.particles('off',1,100),[]);assert.deepEqual(V.shake(12,400,0),{x:0,y:0});assert.deepEqual(V.shake(12,400,400),{x:0,y:0});assert.deepEqual(V.shake(12,400,90,true),{x:0,y:0});assert(Math.abs(V.shake(12,400,90).x)<=12);
const s=S.fresh();s.scenes[0].lines=[{speaker:'nora',text:'a'},{speaker:'vera',text:'b'}];const p=T.fresh(s);let c=T.cue(p,'fx','start',0,'effect');p.cues.push(c);c=T.cue(p,'shake','start',0,'shake');p.cues.push(c);c=T.cue(p,'transition','start',0,'transition');p.cues.push(c);assert.deepEqual(T.validate(p).errors,[]);assert.deepEqual(T.priorState(p,'start',1).effect,{mode:'rain',intensity:.3});assert(!Object.hasOwn(T.priorState(p,'start',1),'shake'));p.cues[2].data.mode='wipe_left';assert.deepEqual(T.validate(p).errors,[]);delete p.cues[2].data.mode;assert.deepEqual(T.validate(p).errors,[]);p.cues[1].data.amplitude=1000;assert(T.validate(p).errors.some(x=>x.includes('振幅')));p.cues[1].data.amplitude=8;p.cues[0].data.intensity=2;assert(T.validate(p).errors.some(x=>x.includes('強度')));console.log('OK cinematic: deterministic eleven effects, trace gating, reduced motion, bounded shake, transition compatibility, cue validation and persistent effect.');
const A=require('../editor/asset-core.js');const layout=A.newScene();layout.slots=[{...A.newSlot('spr_nora_01',150,700,440),character:'nora'}];const q=T.fresh(s);q.compositions=[{id:'comp',layout}];let m=T.cue(q,'move','start',0,'motion');m.data={actor:'nora',dx:20,dy:-30,scale:1.2,opacity:.8,duration:400,breath:true};q.cues.push(m);let light=T.cue(q,'light','start',0,'lighting');light.data={target:'actor',actor:'nora',color:'#ffaa88',opacity:.3,blur:0};q.cues.push(light);assert.deepEqual(T.validate(q).errors,[]);const state=T.priorState(q,'start',1);assert.equal(state.motions.nora.dx,20);assert.equal(state.actorLights.nora.color,'#ffaa88');const r=V.actorRect({x:100,y:250,width:100,height:450},layout.slots[0],m.data,2000,true);assert.deepEqual(r,{x:110,y:130,width:120,height:540,opacity:.8});assert(V.actorRect({x:100,y:250,width:100,height:450},layout.slots[0],m.data,2000,false).height>r.height);assert.equal(V.tintColor('#000000',.5),'#808080');m.data.actor='missing';assert(T.validate(q).errors.some(x=>x.includes('人物動作')));console.log('OK motion/light: foot anchor, breathing suppression, localized tint, persistent actor state.');

const authored=['nora_observe','nora_reciprocal','aurelia_outward','aurelia_inward'];
for(const [mode,color] of authored.map((m,i)=>[m,['#e6e4db','#e6e4db','#ff943e','#c387ff'][i]])){
 const marks=V.particles(mode,1,1250,false,[]);
 assert(marks.length>0 && marks.length<=9);
 assert(marks.every(x=>x.color===color&&x.alpha<=.120001&&x.y<460&&(!('y2'in x)||x.y2<460)));
 assert.deepEqual(marks,V.particles(mode,1,1250,false,traces));
 assert.deepEqual(V.particles(mode,0,1000,false,[]),[]);
 assert(V.activeEffect({mode,intensity:1},[]));
 const draft=T.fresh(s);const cue=T.cue(draft,'author_fx','start',0,'effect');cue.data={mode,intensity:.5};draft.cues.push(cue);
 assert.deepEqual(T.validate(draft).errors,[]);assert.deepEqual(T.priorState(draft,'start',1).effect,cue.data);
}
console.log('OK B63 explicit four character modes, neutral white, separate orange/purple, contrast and persistence.');
