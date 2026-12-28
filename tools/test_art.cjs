// Exercise the retained local plate viewer and verify the original image dimensions.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {loadImage} = require('@napi-rs/canvas');
process.chdir(path.resolve(__dirname,'../web'));
const html = fs.readFileSync('art.html','utf8');
const read = file => fs.readFileSync(file,'utf8');
const events = {};
const el = () => ({
  dataset:{}, setAttribute(name,value){this[name]=value}, removeAttribute(name){delete this[name]},
  classList:{toggle(name,value){this[name]=value}}
});
const nodes = Object.fromEntries([...html.matchAll(/id="(\w+)"/g)].map(m=>[m[1],el()]));

const links = [...html.matchAll(/<a href="(#\w+)"(?: data-set="(\w+)")?/g)]
  .map(m=>Object.assign(el(),{hash:m[1],dataset:{set:m[2]}}));
const document = {
  getElementById:id=>nodes[id], querySelectorAll:()=>links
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

async function test(){
  const errors=[];
  new vm.Script(source).runInNewContext({
    document,location,Option:class{constructor(label,value){this.value=value}},
    addEventListener:(key,action)=>events[key]=action,console:{error:e=>errors.push(String(e))}
  });
  await new Promise(done=>setImmediate(done));
  assert.deepEqual(errors,[]);
  assert.equal(nodes.plate.textContent,'BG 01');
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
  location.hash='prop';
  await plate('PROP 01');
  location.hash='bg01';
  assert.equal(list.options.length,14);
  for(let i=1;i<=14;i++){
    await plate('BG '+String(i).padStart(2,'0'));
    assert(!nodes.rooms.hidden);
    nodes.next.onclick();
  }
  assert.equal(location.hash,'#bg01');
  nodes.prev.onclick();
  assert.equal(location.hash,'#bg14');
  list.onchange({target:{value:'bg10'}});
  assert(nodes.picture.src.endsWith('/backdrops/classroom.png'));
  location.hash='unknown';
  assert.equal(nodes.plate.textContent,'BG 01');
  assert.equal(paths.size,15);
  console.log('OK 15 unique plates, rotation and scene picker');
}
test().catch(e=>{console.error(e);process.exitCode=1});
