/* Offline VM test double. Exercises actual source paths, UI states and drawing geometry. */
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path')
const root=__dirname,requests=new Set(),nodes={},draws=[]
function check(p){assert(fs.existsSync(path.resolve(root,p)),p);requests.add(p)}
function el(){return {children:[],checked:false,textContent:'',value:0,attrs:{},setAttribute(k,v){this.attrs[k]=v},replaceChildren(...a){this.children=a},pause(){},getContext(){return ctx},
set href(p){check(p);this._href=p},get href(){return this._href},set src(p){check(p);this._src=p},get src(){return this._src}}}
const ctx={clearRect(){},drawImage(...a){draws.push(a)}}
let next=0
const global={document:{getElementById(id){return nodes[id]??=el()},createElement(){return el()}},Image:class{set src(p){check(p);this.path=p;Promise.resolve().then(()=>this.onload())}},console,setInterval(fn){global.tick=fn;return ++next},clearInterval(){global.tick=null}}
vm.createContext(global)
vm.runInContext(fs.readFileSync(path.join(root,'source-preview.html'),'utf8').match(/<script>\n([\s\S]+)<\/script>/)[1],global)
const run=s=>vm.runInContext(s,global)
;(async()=>{
 await new Promise(r=>setImmediate(r))
 let sound=0,frames=0
 for(let g=0;g<2;g++){
  run(`setSoundGroup(${g})`)
  for(let j=0;j<run('SOUND[soundGroup].length');j++){
   run(`setSound(${j})`);assert(nodes.wav.href.endsWith('.wav'));assert(nodes.player.src===nodes.ogg.href);sound++
  }
  run(`setFamily(${g})`)
  for(let i=0;i<run('FX[group].length');i++){
   await run(`pick(${i})`);const d=run('FX[group][index]')
   assert(nodes.fxStatus.textContent.includes('fps'))
   for(let j=0;j<d[3];j++){
    run(`frame=${j};draw()`);let call=draws.at(-1);assert.equal(call.length,9)
    assert.equal(call[1],j%d[2]*(g?1280:640));assert.equal(call[2],Math.floor(j/d[2])*(g?188:360))
    assert.equal(call[6],g?532:0);frames++
   }
  }
 }
 assert.equal(sound,16)
 assert.equal(frames,293)
 console.log('OK source preview: '+sound+' sound pairs, '+frames+' frames, '+requests.size+' real source paths (simulated Canvas)')
})().catch(e=>{console.error(e);process.exitCode=1})
