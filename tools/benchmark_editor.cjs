/* Repeatable, bounded synthetic text/route workload. No canon, no AI, no network. */
const assert=require('node:assert/strict'),{performance}=require('node:perf_hooks');
const C=require('../editor/core.js'),D=require('../editor/timeline-core.js'),L=require('../editor/story-core.js'),T=require('../editor/localization-core.js');
const input=C.fresh();input.title='Technical benchmark';input.entry='s0';input.scenes=[];
const SCENES=120,LINES=40;
for(let i=0;i<SCENES;i++)input.scenes.push({id:'s'+i,title:'Test scene '+i,lines:Array.from({length:LINES},(_,n)=>({speaker:n%2?'nora':'narrator',text:'Technical reading test '+i+'-'+n+'. '+('Sample. '.repeat(12))})),choices:[],next:i+1<SCENES?'s'+(i+1):''});
const p=L.fresh(D.fresh(input));p.flags=[{id:'count',title:'Test count',type:'int',min:0,max:999,initial:0}];
for(let i=0;i<SCENES;i++)for(let n=0;n<LINES;n+=5)p.lineRules.push({scene:'s'+i,index:n,anchor:L.lineAnchor(p,'s'+i,n),effects:[{kind:'add',flag:'count',value:1}]});
const timings={};function timed(key,f){const start=performance.now(),result=f();timings[key]=Math.round((performance.now()-start)*10)/10;return result;}
assert.equal(timed('validate_ms',()=>L.validate(p)).errors.length,0);
const scan=timed('route_ms',()=>L.scan(p));assert.equal(scan.visited,SCENES);assert(!scan.truncated&&!scan.dead.length);
const table=timed('translation_export_ms',()=>T.create(p,'en-US'));assert.equal(table.entries.filter(r=>r.kind==='line').length,SCENES*LINES);
const translated=timed('translation_apply_ms',()=>T.apply(p,table,{allowFallback:true}));assert.deepEqual(L.scan(translated),scan);
const rpy=timed('compile_ms',()=>L.compile(p,{directed:true}));assert(rpy.includes('label iwt_logic_scene_s119:'));
console.log(JSON.stringify({kind:'synthetic-editor-benchmark',scenes:SCENES,lines:SCENES*LINES,rules:p.lineRules.length,visited:scan.visited,output_bytes:Buffer.byteLength(rpy),timings},null,2));
