// Offline canvas and interaction checks for web/cast.html.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {Image,createCanvas,GlobalFonts}=require('@napi-rs/canvas');
process.chdir(path.resolve(__dirname,'../web'));
const html=fs.readFileSync('cast.html','utf8');
const source=[...html.matchAll(/<script src="([^"]+)">/g)].map(m=>fs.readFileSync(m[1],'utf8')).join('\n');
GlobalFonts.registerFromPath('../game/fonts/NotoSansMonoCJKtc-Regular.otf','Terminal');
const el=()=>({click(){this.onclick()},setAttribute(k,v){this[k]=v}});
const tabs=[...html.matchAll(/<button aria-label="0\d /g)].map(el);
const nodes=Object.fromEntries([...html.matchAll(/id="(\w+)"/g)].map(m=>[m[1],el()]));
const canvas=nodes.screen=createCanvas(1280,700);
const query=()=>({matches:false,addEventListener(_,fn){this.set=v=>fn({matches:this.matches=v})}});
const size=query(),motion=query(),document={getElementById:id=>nodes[id],querySelectorAll:()=>tabs,fonts:{load:async()=>{}}};
let now=0,job,key;
function advance(ms){
  const until=now+ms;
  while(job&&job.at<=until){now=job.at;const active=job;job=null;active.fn()}
  now=until;
}
const type=k=>key({key:k,preventDefault(){}});
const pixels=(x,y,w,h)=>Buffer.from(canvas.getContext('2d').getImageData(x,y,w,h).data);
const status=()=>nodes.say.textContent;
const trigger=()=>nodes.trigger.click();
async function test(){
  await vm.runInNewContext(source,{document,Image,console,matchMedia:q=>q.startsWith('(max')?size:motion,
    addEventListener:(event,fn)=>{if(event==='keydown')key=fn},performance:{now:()=>now},
    setTimeout:(fn,delay)=>job={fn,at:now+delay},clearTimeout:()=>{job=null}});
  assert.equal(tabs.length,6);
  assert(nodes.help.hidden);
  for(const portrait of [false,true]){
    size.set(portrait);const top=portrait?754:440;
    const edge=()=>pixels(30,top-8,canvas.width-60,30);
    const body=()=>pixels(90,top+92,canvas.width-175,110);
    const lower=()=>pixels(25,canvas.height-37,canvas.width-50,28);
    type('1');const blank=lower();trigger();const green=lower();
    assert(!green.equals(blank));assert.deepEqual([...pixels(40,canvas.height-27,1,1)],[57,184,126,255]);
    tabs[1].click();assert.match(status(),/V.STEIN/);trigger();assert.match(status(),/M.STEIN/);
    assert(green.equals(lower()));
    type('3');const red=edge(),text=body();advance(500);assert(red.equals(edge()));
    type('t');advance(300);assert(!red.equals(edge())&&text.equals(body()));
    advance(800);assert(red.equals(edge()));
    type('ArrowRight');assert(!status().includes('倒數'));trigger();assert.match(status(),/倒數7秒/);
    advance(1010);assert.match(status(),/倒數6秒/);advance(7000);assert(!status().includes('倒數'));
    trigger();type('5');assert(!status().includes('倒數'));
    const offset=edge();advance(150);assert(!offset.equals(edge()));trigger();
    const locked=edge();advance(900);assert(locked.equals(edge()));assert(!job);
    type('6');trigger();advance(1700);assert.match(status(),/我只想/);assert(!job);
    type('r');assert(!status().includes('我只想'));type('ArrowRight');assert.match(status(),/E.WEISS/);
    motion.set(true);
    for(const i of [0,1,2,3,4,5]){
      tabs[i].click();trigger();const image=canvas.toBuffer('image/png');
      advance(420);assert(image.equals(canvas.toBuffer('image/png')));
      if(i===3){advance(620);assert.match(status(),/倒數6秒/)}
      if(i===5)assert.match(status(),/我只想/);
    }
    motion.set(false);
    console.log('OK',portrait?'portrait':'landscape','six hosts, traces, heat, countdown, lock, overwrite and reduced motion');
  }
}
test().catch(e=>{console.error(e);process.exitCode=1});
