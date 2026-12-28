// Exercise the local plate viewer and its real dialogue pixels without a browser.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {GlobalFonts,createCanvas,Image,loadImage} = require('@napi-rs/canvas');
process.chdir(path.resolve(__dirname,'../web'));
const html = fs.readFileSync('art.html','utf8');
const read = file => fs.readFileSync(file,'utf8');
GlobalFonts.registerFromPath('../game/fonts/NotoSansMonoCJKtc-Regular.otf','Terminal');
const events = {};
const el = () => ({
  dataset:{}, setAttribute(name,value){this[name]=value}, removeAttribute(name){delete this[name]},
  classList:{toggle(name,value){this[name]=value}}
});
const nodes = Object.fromEntries([...html.matchAll(/id="(\w+)"/g)].map(m=>[m[1],el()]));
const layer = nodes.dialogue = Object.assign(createCanvas(1280,720),el());
const modes = [...html.matchAll(/data-mode="(\w+)"/g)].map(m=>Object.assign(el(),{dataset:{mode:m[1]}}));
const links = [...html.matchAll(/<a href="(#\w+)"(?: data-set="(\w+)")?/g)]
  .map(m=>Object.assign(el(),{hash:m[1],dataset:{set:m[2]}}));
const document = {
  getElementById:id=>nodes[id], fonts:{load:async()=>{}},createElement:()=>createCanvas(1,1),
  querySelectorAll:selector=>selector==='nav a'?links:modes
};
const list = nodes.pick;
list.options = [];
list.add = opt=>list.options.push(opt);
Object.defineProperty(list,'selectedIndex',{get:()=>list.options.findIndex(o=>o.value===list.value)});
const location = {
  get hash(){return this.current||''},
  set hash(key){this.current='#'+key; events.hashchange()}
};
const source = [...html.matchAll(/<script src="([^"]+)"/g)].map(m=>read(m[1])).join('\n');
const pending = [];
class LocalImage extends Image {
  decode(){const ready=super.decode();pending.push(ready);return ready}
}

async function test(){
  const errors=[];
  new vm.Script(source).runInNewContext({
    document,location,Image:LocalImage,Option:class{constructor(label,value){this.value=value}},
    addEventListener:(key,action)=>events[key]=action,console:{error:e=>errors.push(String(e))}
  });
  await Promise.all(pending);
  await new Promise(done=>setImmediate(done));
  assert.deepEqual(errors,[]);
  assert.equal(nodes.plate.textContent,'CG 02');
  assert.equal(layer['aria-label'],'米拉「妳把書倒過來看。」');
  assert(layer.hidden);
  const toggle = mode=>modes.find(x=>x.dataset.mode===mode).onclick();
  toggle('over');
  assert(!layer.hidden && !nodes.stage.classList.fit);
  const ctx = layer.getContext('2d');
  const pixel = y=>ctx.getImageData(0,y,1,1).data;
  assert.equal(pixel(531)[3],0);
  assert.equal(pixel(532)[3],255);
  const glyphs = ctx.getImageData(246,604,280,50).data;
  assert(glyphs.some((c,i)=>i%4===0 && c>200),'visible text');
  toggle('fit');
  assert(nodes.stage.classList.fit && !layer.hidden);
  const paths = new Set();
  async function plate(id){
    assert.equal(nodes.plate.textContent,id);
    const src = nodes.picture.src;
    assert.equal(nodes.original.href,src);
    assert(!paths.has(src),src);
    paths.add(src);
    const img=await loadImage(src);
    assert.deepEqual([img.width,img.height],[1672,941],src);
  }
  await plate('CG 02');
  const arrow=()=>events.keydown({key:'ArrowRight',target:{tagName:'BODY'},preventDefault(){}});
  arrow();
  await plate('CG 01');
  assert(nodes.stage.classList.fit && !layer.hidden);
  toggle('plain');
  assert(layer.hidden && !nodes.stage.classList.fit);
  location.hash='prop';
  await plate('PROP 01');
  assert(nodes.modes.hidden && layer.hidden);
  location.hash='bg01';
  assert.equal(list.options.length,14);
  for(let i=1;i<=14;i++){
    await plate('BG '+String(i).padStart(2,'0'));
    assert(!nodes.rooms.hidden && nodes.modes.hidden && layer.hidden);
    nodes.next.onclick();
  }
  assert.equal(location.hash,'#bg01');
  nodes.prev.onclick();
  assert.equal(location.hash,'#bg14');
  list.onchange({target:{value:'bg10'}});
  assert(nodes.picture.src.endsWith('/backdrops/classroom.png'));
  location.hash='unknown';
  assert.equal(nodes.plate.textContent,'CG 02');
  assert.equal(paths.size,17);
  console.log('OK 17 unique plates, rotation, scene picker, fifth cue, 532/188 overlay and fit state');
}
test().catch(e=>{console.error(e);process.exitCode=1});
