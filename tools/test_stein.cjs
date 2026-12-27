// Optional local Canvas test. Supply a standalone HTML path to test an offline export.
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict'),vm=require('node:vm');
const {GlobalFonts,createCanvas,Image}=require('@napi-rs/canvas');
const root=path.resolve(__dirname,'..');
const entry=path.resolve(process.argv[2] || path.join(root,'web/07.html'));
const html=fs.readFileSync(entry,'utf8');
process.chdir(path.join(root,'web'));
const source=Array.from(html.matchAll(/<script(?: src="([^"]+)")?>([\s\S]*?)<\/script>/g),
  m=>m[1]?fs.readFileSync(m[1],'utf8'):m[2]).join('\n');
const touch=()=>({dataset:{},setAttribute(name,value){this[name]=value},click(){if(!this.disabled)this.onclick()}});
const nodes=Object.fromEntries(Array.from(html.matchAll(/id="(\w+)"/g),m=>[m[1],touch()]));
const canvas=Object.assign(createCanvas(1280,720),touch());
nodes.game=canvas;
let now=0,frame,id=0;
const events={},media=()=>({matches:false,addEventListener(k,f){this.change=f}});
const size=media(),motion=media();
const document={getElementById:k=>nodes[k],createElement:()=>createCanvas(1,1),
  fonts:{load:async()=>{}},addEventListener(){},activeElement:{tagName:'BODY'}};
const key=k=>events.keydown({key:k,preventDefault(){}});
function advance(ms) {
  for(let i=0;i<ms;i+=100) {
    now+=100;
    if(frame){const cb=frame;frame=null;cb(now)}
  }
}
const screen=()=>canvas.dataset.cue;
const pixels=(x,y,w,h)=>Buffer.from(canvas.getContext('2d').getImageData(x,y,w,h).data);
const green=()=>pixels(0,canvas.height-(size.matches?12:8),1280,3);
GlobalFonts.registerFromPath('../game/fonts/NotoSansMonoCJKtc-Regular.otf','Terminal');
async function verify() {
  await new vm.Script(source).runInNewContext({
    document,Image,console,performance:{now:()=>now},
    matchMedia:s=>s.startsWith('(max')?size:motion,
    requestAnimationFrame:cb=>{frame=cb;return ++id},
    addEventListener:(k,cb)=>events[k]=cb
  });
  assert(nodes.info.hidden && screen()==='2-5');
  for(const mobile of [false,true]) {
    size.matches=mobile;size.change();assert.equal(canvas.height,mobile?1440:720);
    const top=mobile?876:532;
    key('2');key('Home');assert.equal(screen(),'2-0');
    const reference=green();
    assert.deepEqual([...reference.subarray(0,4)],[57,184,126,255]);
    for(let n=0;n<7;n++) {
      assert.equal(screen(),'2-'+n);
      assert.equal(+canvas.dataset.typed,1);
      nodes.stage.click();
      const full=nodes.say.textContent;
      assert.equal(full.slice(0,2),n%2?'維拉':'米拉');
      assert.equal(+canvas.dataset.typed,full.length-3);
      assert(green().equals(reference));
      key('3');assert.equal(screen(),'3-'+n);
      assert.equal(nodes.say.textContent,full);
      const edge=pixels(30,top,1210,22);
      assert(!green().equals(reference));
      advance(400);assert(edge.equals(pixels(30,top,1210,22)),'no automatic heat');
      if(n===6) {
        assert(full.includes('空白'));
        const still=pixels(24,top+24,1232,canvas.height-top-48);
        const stage=pixels(0,0,1280,top);
        nodes.test.click();advance(400);
        assert(!edge.equals(pixels(30,top,1210,22)),'test must heat edges');
        assert(still.equals(pixels(24,top+24,1232,canvas.height-top-48)),'text and portrait stay put');
        assert(stage.equals(pixels(0,0,1280,top)),'artwork stays put');
        advance(800);
        assert(edge.equals(pixels(30,top,1210,22)),'red frame returns to rest');
        key('g');const red=pixels(405,100,470,400);
        key('2');assert(!red.equals(pixels(405,100,470,400)));
        key('g');key('3');assert(stage.equals(pixels(0,0,1280,top)));
      }
      key('2');assert(green().equals(reference));key('ArrowRight');
    }
    assert.equal(screen(),'2-0');
    nodes.test.click();key('Home');
    for(let n=0;n<4;n++) {
      assert.equal(screen(),'1-'+n);
      nodes.stage.click();assert(green().equals(reference));
      key('t');assert(!green().equals(reference));
      key('t');key('ArrowRight');
    }
    key('g');assert.equal(screen(),'2-0');
    key('ArrowRight');key('ArrowLeft');assert.equal(screen(),'2-0');
    key('r');advance(1800);assert.equal(+canvas.dataset.typed,nodes.say.textContent.length-3);
    motion.matches=true;motion.change();key('3');key('ArrowRight');
    assert.equal(+canvas.dataset.typed,nodes.say.textContent.length-3);
    key('t');const frozen=pixels(0,0,1280,canvas.height);advance(400);
    assert(frozen.equals(pixels(0,0,1280,canvas.height)),'reduced motion keeps the test still');
    advance(800);motion.matches=false;motion.change();
    console.log('OK',mobile?'portrait':'landscape','2 × 7 dialogue, 4 traces, heat boundaries, reduced motion and controls');
  }
}
verify().catch(e=>{console.error(e);process.exitCode=1});
