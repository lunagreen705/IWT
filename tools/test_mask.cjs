const assert=require('node:assert/strict'),V=require('../editor/visual-core.js'),T=require('../editor/timeline-core.js'),C=require('../editor/core.js');
assert.equal(V.maskOldAlpha(255,0),255);assert.equal(V.maskOldAlpha(255,.5),0);assert.equal(V.maskOldAlpha(0,.5),255);assert.equal(V.maskOldAlpha(0,1),0);
assert.equal(V.maskOldAlpha(0,.5,8,true),0);assert.equal(V.maskOldAlpha(255,.5,8,true),255);
const s=C.fresh();s.scenes[0].lines=[{speaker:'narrator',text:'Technical mask.'}];const p=T.fresh(s);const c=T.cue(p,'test_mask','start',0,'transition');c.data={mode:'mask',duration:900,maskAsset:'test_mask',reverse:false,ramp:8};p.cues=[c];
const catalog=[{id:'test_mask',category:'動效',review:'已完成',use:'引擎',path:'game/art/mask.png'}];assert.equal(T.validate(p,catalog).errors.length,0);assert.deepEqual(T.parse(JSON.stringify(p)),p);
const bad=structuredClone(p);bad.cues[0].data.ramp=3;assert(T.validate(bad,catalog).errors.length);assert(T.validate(p,[{...catalog[0],category:'音效'}]).errors.length);assert(T.validate(p,[{...catalog[0],use:'待接入'}]).warnings.length);
console.log('OK mask: white/black ordering, reverse, ramp and catalogue validation, compatible JSON.');
