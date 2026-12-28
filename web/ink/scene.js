function iwtClassroom(canvas,make,art,cues,mobile){
 const W=canvas.width,H=canvas.height,ctx=canvas.getContext('2d'),T=mobile?876:532;
 const factors=mobile?{classmate:[422,63,467,934],sister:[960,137,412,824]}:{classmate:[472,32,294,588],sister:[883,113,243,485]};
 const faces={classmate:[[74,39,355],[596,37,355],[1114,41,355]],sister:[[54,57,397],[583,58,397],[1109,59,397]]};
 const layers={},world=make(W,T),photo=world.getContext('2d');
 let seed=7813,roll=()=>{seed=seed*16807%2147483647;return seed/2147483647};
 const dust=Array.from({length:74},()=>[70+roll()*690,roll()*220-110,roll()*6.28,roll()*.95+.5]);
 function actor(k,idx,lit){
   const key=k+idx+Number(lit);
   if(layers[key])return layers[key];
   const [x,y,w,h]=factors[k],off=make(w,h),p=off.getContext('2d');
   p.imageSmoothingEnabled=true;p.imageSmoothingQuality='high';
   p.drawImage(art[k],idx*512,0,512,1024,0,0,w,h);
   if(lit){
    const gl=p.createRadialGradient(0,h*.33,1,0,h*.33,w*.59),near=k==='classmate';
    gl.addColorStop(0,near?'rgba(255,192,103,.36)':'rgba(255,209,134,.17)');gl.addColorStop(1,'rgba(255,182,78,0)');
    p.globalCompositeOperation='source-atop';p.fillStyle=gl;p.fillRect(0,0,w,h);
    const side=p.createLinearGradient(0,h*.68,w*.48,h*.33);const a=near?1:.64;
    for(const [z,c] of [[0,'#00000000'],[.21,'#00113a00'],[.242,'#69c6fb3d'],[.295,'#649cf52a'],[.317,'#79aee600'],[.37,'#ffe09500'],[.403,'#ffbd6558'],[.48,'#ffb05341'],[.516,'#fca45b00'],[.562,'#ed787100'],[.592,'#ee83702b'],[.648,'#de6e5800'],[1,'#00000000']])side.addColorStop(z,c);
    p.globalAlpha=a;p.fillStyle=side;p.fillRect(0,0,w,h);p.globalAlpha=1;
   }
   layers[key]=off;return off;
 }
 let key='';
 function scene(n,light){
   const cue=cues[n],id=cue.sister+'-'+cue.classmate+'-'+light;
   if(key===id)return;
   key=id;
   const [left,ww,hh]=mobile?[-52,1675,943]:[0,W,720];
   photo.globalAlpha=1;photo.imageSmoothingQuality='high';photo.fillStyle='#161619';photo.fillRect(0,0,W,T);
   if(light<1)photo.drawImage(art.rain,left,0,ww,hh);
   if(light>0){photo.globalAlpha=light;photo.drawImage(art.glass,left,0,ww,hh)}
   photo.globalAlpha=1;
   for(const k of ['classmate','sister']){
    const [x,y,w,h]=factors[k],image=actor(k,cue[k],light>.5);
    photo.save();photo.shadowColor='#0a080a55';photo.shadowBlur=5;photo.shadowOffsetY=2;photo.drawImage(image,Math.round(x-w/2),y,w,h);photo.restore()
   }
 }
 const rect=(x,y,w,h,color)=>{ctx.fillStyle=color;ctx.fillRect(x,y,w,h)};
 function text(str,x,yy,size,color,align='left'){
  ctx.font=size+'px Terminal, "PingFang TC", "Microsoft JhengHei", monospace';
  ctx.fillStyle=color;ctx.textAlign=align;ctx.textBaseline='alphabetic';ctx.fillText(str,x,yy)
 }
 function render(n,light,time,quiet=false){
  const cue=cues[n];
  scene(n,light);ctx.drawImage(world,0,0);
  if(light>0&&!quiet){
   ctx.save();if(mobile)ctx.scale(1.22,1.22);
   for(const [x,off,a,rad] of dust){
    const u=x+10*Math.sin(a+time*.22),v=x*.47+off+34+16*Math.cos(.14*time+a);
    const op=light*(.045+.32*(.5+.5*Math.cos(a+time*.67)))*Math.max(0,1-Math.abs(off)/121);
    ctx.fillStyle='rgba(255,225,167,'+op+')';ctx.beginPath();ctx.arc(u,v,rad,0,Math.PI*2);ctx.fill();
   }
   ctx.restore();
  }
  const big=mobile;
  rect(0,T,W,H-T,'#060707');rect(0,T,W,big?4:2,'#e1e1e1');rect(0,T+(big?10:5),W,big?2:1,'#a0a0a0');
  const [bx,by,bw]=big?[38,T+48,220]:[36,T+24,142],g=big?6:4;
  rect(bx,by,bw,bw,'#c2c2c2');rect(bx+1,by+1,bw-2,bw-2,'#080808');rect(bx+g,by+g,bw-g*2,bw-g*2,'#161616');
  const [xx,yy,len]=faces[cue.speaker][cue[cue.speaker]];
  const pk=cue.speaker+cue[cue.speaker]+'portrait';
  if(!layers[pk]){
   const f=make(bw-g*2,bw-g*2),p=f.getContext('2d');p.imageSmoothingQuality='high';
   p.drawImage(art[cue.speaker],xx,yy,len,len,0,0,f.width,f.height);
   // Keep local file:// portraits readable without reading pixels from a tainted canvas.
   p.globalCompositeOperation='saturation';
   p.fillStyle='#161616';p.fillRect(0,0,f.width,f.height);
   p.globalCompositeOperation='source-over';layers[pk]=f;
  }
  ctx.drawImage(layers[pk],bx+g,by+g);
  for(let y=by+g+2;y<by+bw-g;y+=big?5:3)rect(bx+g,y,bw-g*2,1,'#0000001a');
  const [nx,ny,nw,nh,ns]=big?[305,T+48,170,78,47]:[208,T+24,94,36,24];
  rect(nx,ny,nw,nh,'#e6e6e5');
  text(cue.name,nx+nw/2,ny+nh/2+Math.round(ns*.38),ns,'#080808','center');
  const gap=cue.code?(big?207:116):0;
  if(cue.code)text(cue.code,nx+nw+20,ny+nh/2+(big?14:8),big?40:22,'#bbb');
  rect(nx+nw+20+gap,ny+nh/2,(big?476:795)-gap,big?2:1,'#777');
  text(('0'+(n+1)).slice(-2)+' / 07',big?1230:1222,ny+nh/2+(big?16:8),big?43:23,'#e1e1e1','right');


 }
 return render;
}
