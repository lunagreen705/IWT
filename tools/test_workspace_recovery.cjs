const assert=require('node:assert/strict'),R=require('../editor/workspace-recovery.js');
class Storage{
 constructor(limit=Infinity){this.m=new Map();this.limit=limit;}
 getItem(k){return this.m.get(k)??null;}
 setItem(k,v){if(v.length>this.limit)throw Object.assign(Error('quota'),{name:'QuotaExceededError'});this.m.set(k,v);}
}
(async()=>{
 const store=new Storage(),db=await R.open(null,store,'/editor/workspace.html');
 const raw=n=>JSON.stringify({title:'Technical draft',n});
 for(let n=0;n<15;n++)await R.write(db,raw(n),'test');
 const list=await R.list(db);assert.equal(list.length,R.LIMIT);assert.equal(await R.read(db,list[0].id),raw(14));assert.equal(await R.read(db,list.at(-1).id),raw(3));
 assert.equal(await R.write(db,raw(14),'same'),list[0].id);assert.equal((await R.list(db)).length,R.LIMIT);
 const reopened=await R.open(null,store,'/editor/workspace.html');assert.deepEqual(await R.list(reopened),list);
 const other=await R.open(null,store,'/other/workspace.html');assert.deepEqual(await R.list(other),[]);
 const prior=store.getItem(db.key);store.limit=prior.length-1;
 await R.write(db,raw(15),'smaller history');assert((await R.list(db)).length<R.LIMIT);const saved=store.getItem(db.key);
 store.limit=5;assert.throws(()=>R.write(db,raw(16),'quota'),/容量不足/);assert.equal(store.getItem(db.key),saved);
 store.m.set(db.key,'{truncated');assert.throws(()=>R.write(db,raw(16),'corrupt'));assert.equal(store.getItem(db.key),'{truncated');
 await assert.rejects(R.open(undefined,undefined,'/file'),/本機儲存/);
 console.log('OK workspace recovery journal: retention, atomic quota fallback, no overwrite on quota/corruption, path isolation, dedup and reopen.');
})().catch(e=>{console.error(e);process.exitCode=1;});
