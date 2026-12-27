(async()=>{
 const $=id=>document.getElementById(id),canvas=$('game'),art={};
 const small=matchMedia('(max-aspect-ratio:11/10)'),reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const create=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
 const tabs=Array.from(document.querySelectorAll('[data-part]'));
 let draw,section=0,n=0,time=0,last=0,frame=0,lit=false,effect=true,quiet=reduced.matches,auto=!quiet,settled=false;
 const cue=()=>sections[section].lines[n];
 const isLast=()=>section===2&&n===6;
 const setOn=(button,on)=>button.setAttribute('aria-pressed',String(on));
 function buttons(){
   tabs.forEach((b,i)=>setOn(b,i===section));
   setOn($('plain'),!effect);setOn($('ink'),effect);setOn($('window'),lit);setOn($('auto'),auto);
   $('window').hidden=section!==2;
   $('prev').disabled=section===0&&n===0;
   $('forward').textContent=isLast()?'從頭讀':'下一句';
   $('auto').title=auto?'停止自動翻頁  A':'開始自動翻頁  A';
   $('stage').setAttribute('aria-label',(cue().name||'我')+'，'+cue().s);
 }
 function paint(){
   let result=draw(section,n,quiet?cue().ms:time,{effect,light:lit,quiet});
   settled=result.settled;
   canvas.dataset.cue=section+'-'+n;
   canvas.dataset.typed=String(result.count);
 }
 function seek(a,b,full=false){
   section=(a+sections.length)%sections.length;
   n=b;time=full?cue().ms-40:0;
   last=performance.now();
   $('say').textContent=(cue().name||'我')+'，'+cue().s;
   buttons();paint();
 }
 function next(){
   if(n+1<sections[section].lines.length)seek(section,n+1);
   else seek(section+1,0)
 }
 function action(op){
   if(op==='auto'){
     auto=!auto;
     if(auto&&isLast()&&settled)seek(0,0);
     else if(auto&&settled)time=Math.max(0,cue().ms-1050);
     last=performance.now();buttons();paint();return
   }
   if(op==='window'){
     if(section===2)lit=!lit;
     buttons();paint();return
   }
   auto=false;
   switch(op){
     case 'stage':if(!settled){time=cue().ms-40;break}next();return;
     case 'forward':next();return;
     case 'prev':if(n>0)seek(section,n-1,true);else if(section>0)seek(section-1,sections[section-1].lines.length-1,true);else seek(0,0,true);return;
     case 'again':seek(section,n);return;
     case 'home':seek(0,0);return;
     case 'ink':case 'plain':case 'toggle':
       effect=op==='toggle'?!effect:op==='ink';
       if(!cue().color){seek(section,sections[section].lines.findIndex(c=>c.color));return}
       if(settled)time=cue().ms-40;else time=0;
       break;
   }
   buttons();paint();last=performance.now()
 }
 function size(){
   canvas.height=small.matches?1440:720;
   draw=iwtRender(canvas,create,art,sections,small.matches);paint()
 }
 function pulse(now){
   if(now-last>31){
     const past=time;
     time+=Math.min(now-last,180);last=now;
     if(auto&&time>=cue().ms){
       if(isLast()){auto=false;buttons()}
       else next();
     }
     if((!quiet&&(!settled||lit&&section===2||Math.floor(past/170)!==Math.floor(time/170)))||(!settled&&quiet))paint();
   }
   frame=requestAnimationFrame(pulse)
 }
 try{
   await Promise.all([document.fonts.load('32px Terminal').catch(()=>{}),...Object.entries(images).map(([key,src])=>new Promise((ok,fail)=>{
     const img=new Image();img.onload=()=>{art[key]=img;ok()};img.onerror=fail;img.src=src;
   }))]);
   size();seek(0,quiet?1:0);$('info').hidden=true;
   for(const b of ['stage','plain','ink','prev','again','auto','forward','window'])$(b).onclick=()=>action(b);
   tabs.forEach((b,i)=>b.onclick=()=>{auto=false;seek(i,sections[i].lines.findIndex(l=>l.color))});
   addEventListener('keydown',e=>{
     if(e.repeat||e.metaKey||e.altKey||e.ctrlKey)return;
     const key=e.key.toLowerCase();
     if(key==='enter'&&document.activeElement.tagName==='BUTTON')return;
     if(['1','2','3'].includes(key)){tabs[+key-1].click();e.preventDefault();return}
     const op={arrowleft:'prev',backspace:'prev',arrowright:'forward',enter:'stage',' ':'stage',home:'home',g:'window',r:'again',a:'auto',c:'toggle'}[key];
     if(op){e.preventDefault();action(op)}
   });
   const listen=(q,cb)=>{if(q.addEventListener)q.addEventListener('change',cb);else q.addListener(cb)};
   listen(small,size);listen(reduced,()=>{quiet=reduced.matches;auto=false;seek(section,n,quiet)});
   document.addEventListener('visibilitychange',()=>{last=performance.now()});
   frame=requestAnimationFrame(pulse)
 }catch(e){$('info').textContent='請用瀏覽器開啟完整試演檔。';console.error(e)}
})()
