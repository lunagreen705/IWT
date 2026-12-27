(async function () {
  const $=id=>document.getElementById(id), canvas=$('game'),art={};
  const portrait=matchMedia('(max-aspect-ratio:11/10)');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const make=(w,h)=>{const el=document.createElement('canvas');el.width=w;el.height=h;return el};
  let player,lastHost=2,host=2,page=5,memory=2,trace=true,glass=false;
  let clock=0,heat=-1,prev=0,status,raf=0;
  const index=()=>host===1?memory:page;
  const lines=()=>host===1?steinCues.lines:player.lines;
  const cue=()=>host===1?{name:'我',s:lines()[index()]}:lines()[index()];
  const mark=(id,value)=>$(id).setAttribute('aria-pressed',String(value));
  function buttons() {
    for(let i=1;i<=3;i++)mark('host'+i,i===host);
    const memoryMode=host===1, last=index()===lines().length-1;
    $('glass').textContent=memoryMode?'回主場':glass?'看教室':'看窗紋';
    $('test').textContent=memoryMode?(trace?'隱去綠線':'留下綠線'):host===2?'看留痕':reduced.matches?'試看邊光':'試觸紅框';
    $('glass').title=memoryMode?'返回上一個主場  G':'切換窗紋／教室  G';
    $('test').title=host===2?'切到 01 試看留痕':memoryMode?'對照染色前後  T':'手動試看框緣，不是劇情事件  T';
    $('forward').textContent=last?'從頭讀':'下一句';
    $('back').disabled=index()===0;
    $('say').textContent=cue().name+'，'+cue().s;
    $('stage').setAttribute('aria-label',cue().name+'，'+cue().s+'　點擊顯示整句或繼續');
  }
  function paint() {
    status=player.draw(host,index(),reduced.matches?6000:clock,{glass,trace,quiet:reduced.matches,heat});
    canvas.dataset.cue=host+'-'+index();
    canvas.dataset.typed=String(status.count);
    if(!raf && (heat>=0 || (!reduced.matches && (!status.settled || host!==3))))raf=requestAnimationFrame(tick);
  }
  function tick(now) {
    raf=0;
    const dt=Math.max(0,now-prev);
    const interval=heat>=0||!status.settled?30:90;
    if(dt<interval){raf=requestAnimationFrame(tick);return}
    prev=now;clock+=Math.min(dt,180);
    if(heat>=0){heat+=Math.min(dt,180);if(heat>=950)heat=-1}
    paint();
  }
  function refresh() {
    prev=performance.now();
    buttons();paint();
  }
  function move(n) {
    if(host===1)memory=n;else page=n;
    clock=0;heat=-1;
  }
  function action(id) {
    if(id.startsWith('host')) {
      const next=Number(id.slice(-1));
      if((host===1)!==(next===1))clock=0;
      host=next;heat=-1;
      if(host!==1)lastHost=host;
    } else if(id==='stage' && !status.settled)clock=6000;
    else if(id==='forward'||id==='stage')move((index()+1)%lines().length);
    else if(id==='back')move(Math.max(0,index()-1));
    else if(id==='again')move(index());
    else if(id==='home')move(0);
    else if(id==='glass'&&host===1)return action('host'+lastHost);
    else if(id==='glass')glass=!glass;
    else if(id==='test'&&host===2){trace=true;return action('host1')}
    else if(id==='test'&&host===1)trace=!trace;
    else if(id==='test'&&host===3)heat=0;
    refresh();
  }
  function resize() {
    canvas.height=portrait.matches?1440:720;
    player=steinStage(canvas,make,art,portrait.matches);
    refresh();
  }
  try {
    const ready=document.fonts?document.fonts.load('32px Terminal').catch(()=>{}):Promise.resolve();
    await Promise.all([ready,...Object.entries(images).map(([k,src])=>new Promise((ok,fail)=>{
      const img=new Image();img.onload=()=>{art[k]=img;ok()};img.onerror=fail;img.src=src;
    }))]);
    resize();$('info').hidden=true;
    for(const id of ['host1','host2','host3','glass','test','stage','back','again','forward']) {
      $(id).onclick=()=>action(id);
    }
    const keys={'1':'host1','2':'host2','3':'host3',g:'glass',t:'test',r:'again',home:'home',
      arrowleft:'back',arrowright:'forward',enter:'stage',' ':'stage'};
    addEventListener('keydown',e=>{
      if(e.repeat||e.metaKey||e.altKey||e.ctrlKey)return;
      const key=e.key.toLowerCase();
      if(key==='enter'&&document.activeElement.tagName==='BUTTON')return;
      if(Object.hasOwn(keys,key)){e.preventDefault();action(keys[key])}
    });
    function listen(query,fn) {
      if(query.addEventListener)query.addEventListener('change',fn);
      else query.addListener(fn);
    }
    listen(portrait,resize);
    listen(reduced,()=>{heat=-1;clock=6000;refresh()});
    document.addEventListener('visibilitychange',()=>{prev=performance.now()});
  } catch(e) {
    $('info').textContent='無法載入試演。請確認已下載完整檔案並以瀏覽器開啟。';
    console.error(e);
  }
})();
