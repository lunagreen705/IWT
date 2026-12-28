const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const seed=require('../editor/approved-profiles.js'),P=require('../editor/character-core.js'),A=require('../editor/asset-core.js'),W=require('../editor/workspace-core.js');
const catalog=A.parseCatalog(fs.readFileSync(path.join(__dirname,'../docs/assets.csv'),'utf8'));
assert.equal(seed.characters.length,6);assert.equal(P.validate(seed,catalog).errors.length,0);
for(const p of seed.characters){const r=catalog.find(a=>a.id==='spr_'+p.id+'_01');assert.equal(p.base,r&&r.review==='已完成'?r.id:'');assert.equal(p.heightCm,null);assert.equal(p.portrait.crop,null);assert.equal(p.blink.asset,'');assert.equal(p.expressions.length,0);assert.equal(p.palette.length,0);}
const w=W.fresh();const one=W.mergeProfiles(w,seed);assert.equal(one.added.length,6);assert.equal(w.profiles.characters.length,0);
one.workspace.profiles.characters[0].notes='Keep author notes';const two=W.mergeProfiles(one.workspace,seed);
assert.equal(two.added.length,0);assert.equal(two.skipped.length,6);assert.equal(two.workspace.profiles.characters[0].notes,'Keep author notes');
console.log('OK approved profiles: six known catalogue roles, no invented heights or crops, merge never overwrites author records.');
