// I Wonder, Too — point / stroke / field. All clocks are local to the current line.
// A color alone still works as the original highlight. A form may only accompany a colored cue.
function iwtRender(canvas,make,art,sections,mobile){
 const W=1280,H=canvas.height,C=canvas.getContext('2d'),P=Math.PI,TAU=P*2;
 const base=art && iwtClassroom(canvas,make,art,sections[2].lines,mobile);
 const cl=x=>Math.max(0,Math.min(1,x)),lift=x=>1-(1-cl(x))**3;
 const mix=(a,b,t)=>a+(b-a)*t, phase=(t,a,b)=>cl((t-a)/(b-a)),smooth=(x)=>cl(x)**2*(3-2*cl(x));
 const bright='#efefea',paper='#090c0e',mint='#a3e5c1',warm='#ffe383',amber='#ffca80';
 const drawWith=(opacity,f)=>{if(opacity<=0)return;C.save();C.globalAlpha*=Math.min(1,opacity);f();C.restore()};
 function strip(x,y,w,h,color){C.fillStyle=color;C.fillRect(x,y,w,h)}
 function circle(x,y,r,c){if(r<.1)return;C.beginPath();C.arc(x,y,r,0,TAU);C.fillStyle=c;C.fill()}
 function arc(x,y,r,a,b,w,c){if(r<.1||w<.01||Math.abs(b-a)<.001)return;C.beginPath();C.arc(x,y,r,a,b,b<a);C.strokeStyle=c;C.lineWidth=w;C.stroke()}
 function line(x,y,u,v,w,c,t=1){if(t<=0)return;C.beginPath();C.moveTo(x,y);C.lineTo(mix(x,u,cl(t)),mix(y,v,cl(t)));C.strokeStyle=c;C.lineWidth=w;C.stroke()}
 function poly(c,xy){C.fillStyle=c;C.beginPath();C.moveTo(...xy[0]);for(let a of xy.slice(1))C.lineTo(...a);C.closePath();C.fill()}
 function grainLayer(w,h){
   const g=make(w,h),d=g.getContext('2d'),b=d.createImageData(w,h),m=b.data;
   let seed=4539;
   for(let j=0;j<h;j++)for(let i=0;i<w;i++){
     const k=4*(i+w*j);
     seed=seed*16807%2147483647;
     m[k]=m[k+1]=m[k+2]=seed%2?244:0;m[k+3]=(seed%256)/30+(j%3===0&&!(seed%2)?22:0);
   }
   d.putImageData(b,0,0);return g
 }
 const grain=art && grainLayer(384,384);
 function finish(above){C.save();C.beginPath();C.rect(0,above,W,H-above);C.clip();C.globalAlpha=.72;
   for(let y=above;y<H;y+=grain.height)for(let x=0;x<W;x+=grain.width)C.drawImage(grain,x,y);
   C.restore()
 }
 function txt(s,x,y,z,c,align='left'){
   if(!art)return;
   C.font=z+'px Terminal, "Noto Sans Mono CJK TC", "PingFang TC", monospace';C.fillStyle=c;C.textAlign=align;C.textBaseline='alphabetic';C.fillText(s,x,y)
 }
 function caret(x,y,z,c,done,t,quiet){
   if(!art)return;
   if(done&&!quiet&&t%1.26>1.02)return;const h=done?Math.max(4,z*.108):z*.83;
   strip(Math.round(x+z*.08),Math.round(y+2-h),Math.round(z*.51),Math.round(h),c)
 }
 function write(s,n,x,y,z,dy,width,c,t,quiet,turn){
    let endX=x,endY=y;
    for(let j=0;j<n;j+=width){let r=s.slice(j,Math.min(n,j+width));endY=y+Math.floor(j/width)*dy;txt(r,x,endY,z,c);endX=x+r.length*z}
    if(turn && n===s.length)turn(endX,endY,z,t,quiet);
    else caret(endX,endY,z,c,n>=s.length,t,quiet)
 }
 function count(cue,t,fx){
   if(fx&&cue.form==='seek'){
      const b=[.00,.10,.39,.466,.668,.73,.855,.902,1.00,1.39];
      if(t<1.39)return b.filter(a=>t>=a).length;
      return Math.min(cue.s.length,10+Math.floor((t-1.39-(t>2.37?Math.min(.2,t-2.37):0))*14))
   }
   if(fx&&cue.form==='margin'&&t>.686)t-=Math.min(.29,t-.686);
   return Math.min(cue.s.length,1+Math.floor(t*14))
 }
 function monoHeader(i,num){
   const x=mobile?69:84,y=mobile?107:77,fs=mobile?40:23;
   strip(0,0,W,H,paper);
   txt('IWT   /   OPENING   01',x,y,fs,'#b7bcbf');
   txt('0'+(i+1)+' / 0'+num,W-x,y,fs,'#b7bcbf','right');
   strip(x,y+fs*.99,W-2*x,mobile?2:1,'#606467');
 }
 function echoDot(x,y,d,t,color){
    if(t<=0)return;
    const open=lift(t/.14),out=cl(t/.58);
    circle(x,y,d*open,color);
    drawWith((1-out)*.9,()=>arc(x,y,d*(1+lift(out)*2.4),0,TAU,1.3,color));
 }
 function hatch(x,y,r,step,col,angle,p){
   if(p<.001)return;
   C.save();C.translate(x,y);C.rotate(angle);
   C.beginPath();C.arc(0,0,r,0,TAU);C.clip();
   for(let a=-r;a<r;a+=step)line(-r,a,r,a,1.6,col,p);
   C.restore()
 }
 // Four contractions under the repeated word. The fourth pulse leaves the baseline.
 function searchField(u,x,y,m){
   if(u<=0)return;
   const l=lift(u/.69),grow=smooth((u-.12)/.9),arrive=lift((u-.38)/.78);
   C.save();C.translate(x,y);if(m)C.scale(-1.42,1.42);
   const tip=[542,m?364:-218],cx=345,cy=m?231:-26,r=163;
   const angle=Math.atan2(tip[1],tip[0]);
   C.save();C.translate(cx,cy);C.scale(1,m?-1:1);
   drawWith(grow,()=>{
     circle(0,0,r*grow,'#153a34');
     const t=lift((u-.4)/.72);
     poly('#245649',[[-267*t,111*t],[95*t,-182*t],[31*t,118*t]]);
     poly('#1a4239',[[-151*t,71*t],[161*t,52*t],[-77*t,190*t]]);
     circle(23,-19,115*t,'#0a1114');
     arc(0,0,r+7,1.52,1.52+5.14*t,1.35,'#669788');
     arc(23,-19,125,.06,.06+2.06*t,2,'#78b7a1');
     arc(23,-19,93,2.65,2.65+3.52*t,1.5,'#426c5d');
     hatch(88,60,68,6,'#6caa93',-.38,t);
     line(-83,-184,-10,218,1,'#658877',t);
     line(-75,-189,-3,212,1,'#416353',t);
     line(-231,76,179,76,1,'#89b19d',t);
     circle(-34,76,12*t,'#0b1716');
     circle(-34,76,5*t,'#bfe2c7');
     circle(162,76,5*t,mint);
     circle(184,76,2.7*t,mint);
   });
   C.restore();
   C.save();C.rotate(angle);
   const D=Math.hypot(...tip);
   line(0,0,D,0,2.65,mint,l);
   drawWith(arrive,()=>{
     line(D*.31,-10,D*.92,-10,1,'#d1e9dc',arrive);
     const knot=D*.758;
     const h=lift((u-.46)/.48);
     circle(knot,0,42*h,'#91d9b9');
     circle(knot-4,0,23*h,'#0e201c');
     circle(knot-5,0,7*h,mint);
     for(let j=0;j<3;j++)line(D*.42+11*j,-24,D*.42+11*j,17-6*j,2.7,mint,h);
     arc(knot,0,52,.27,.27+4.86*h,1.3,'#75c4a1');
   });
   echoDot(l*D,0,4.6,u,mint);C.restore();
   C.restore()
 }
 function seek(cue,n,t,zap){
   const m=mobile,s=m?88:54,x=m?125:137,y=m?383:337;
   const xs=m?[x,x+279,x+512,x+716]:[x,x+173,x+314,x+433];
   const beats=[.1,.466,.73,.902],ry=y+s*.59;
   txt('>',m?53:82,y,s*.81,'#a1a9a6');
   for(let i=0;i<4;i++){
      const a=xs[i]+s,age=t-beats[i];
      if(i)line(xs[i-1]+s,ry,a,ry,m?3:1.6,'#679983',smooth((t-beats[i-1])/(beats[i]-beats[i-1])));
      echoDot(a,ry,(m?5:3)+i*(m?1.85:1.28),age,mint);
   }
   const start=xs[3]+s;
   if(m){
     const drop=lift((t-.91)/.55);
     line(start,ry,1117,ry,2.7,mint,drop);
     line(1117,ry,1117,818,2.7,mint,lift((t-1.09)/.51));
     echoDot(1117,818,6,t-1.43,mint);
     searchField(t-1.42,1117,818,true);
   }else searchField(t-.9,start,ry,false);
   let edge=x;
   for(let i=0;i<4;i++){
     const k=Math.min(2,Math.max(0,n-2*i));
     if(!k)continue;
     txt(cue.s.substring(2*i,2*i+k),xs[i],y,s,mint);edge=xs[i]+k*s;
   }
   if(n>=9){txt('，',edge,y,s,mint);edge+=s}
   if(n<=9){caret(edge,y,s,mint,false,t,zap);return}
   const rem=cue.s.substring(9);
   const cut=rem.indexOf('，')+1;
   const z=m?54:32,ty=m?596:470,dy=m?94:64;
   const r1=rem.slice(0,Math.min(cut,n-9)),r2=rem.slice(cut,Math.max(cut,n-9));
   txt(r1,x,ty,z,mint);if(r2)txt(r2,x,ty+dy,z,mint);
   caret(x+(r2||r1).length*z,ty+(r2?dy:0),z,mint,n===cue.s.length,t,zap);
 }
 // The period opens into an oblique line. Lines of short pauses turn into a light upper plane.
 function rise(cue,n,t,zap){
   const m=mobile,fs=m?86:54,x=m?134:132,y=m?1035:438,c=cue.color;
   const age=t-.50,X=x+(cue.s.length-.5)*fs,Y=y-.38*fs;
   const endx=m?925:981,endy=m?515:291;
   const a=lift(age/.68),g=smooth((age-.24)/.72),k=lift((age-.59)/.8);
   const ax=X+(m?64:44),ay=Y;
   if(age>0){
     C.save();
     C.translate(endx,endy);if(m)C.scale(1.54,1.54);
     drawWith(g,()=>{
        circle(0,0,148*g,'#36271a');
        circle(0,0,126*g,'#73502a');
        circle(0,0,103*g,'#d59645');
        // intersection between a rising wedge and the empty black of the terminal
        poly('#151819',[[-302*g,143*g],[138*g,-103*g],[167*g,53*g],[-120*g,179*g]]);
        poly('#936d37',[[-195*g,146*g],[206*g,-32*g],[156*g,78*g]]);
        poly('#352716',[[-136*g,166*g],[27*g,65*g],[119*g,138*g]]);
        line(-121,-139,67,264,1.5,'#a77e46',k);
        line(-126,-132,61,267,1,'#775d40',k);
        arc(0,0,160,2.12,2.12+4.3*k,1.42,'#f2ce86');
        arc(0,0,188,-1.0,-1.0+2.59*k,1.5,'#9b7845');
        arc(0,0,91,-3.14,-3.14+2.58*k,2,'#2d261a');
        circle(0,0,62*k,'#0c0e0e');
        circle(0,0,20*k,warm);
        circle(0,0,9*k,'#120f0b');
        hatch(103,132,53,6,'#c69350',-.5,k);
        line(-319,93,173,93,1.1,'#bd9d65',k);
        for(let i=0;i<4;i++){
          const u=lift((age-.46-i*.09)/.55);
          line(-247+i*23,93,-247+i*23,34-i*21,2+i*.9,warm,u);
        }
        circle(26,93,8*k,warm);
        circle(67,93,3*k,warm);
        circle(-145,-92,10*k,'#eeac68');
     });
     C.restore();
     const p=lift(age/.23);
     line(X+.26*fs,Y,ax,ay,2,c,p);
     const b=lift((age-.12)/.55);
     line(ax,ay,endx,endy,m?3:2,c,b);
     line(endx,endy,1162,m?260:176,m?3:2,c,lift((age-.52)/.46));
     echoDot(mix(ax,endx,b),mix(ay,endy,b),m?12:6,age,c);
     echoDot(1162,m?260:176,m?8:4.6,age-.86,c);
     arc(X,Y,fs*.282,-.25,-.25+TAU*a,1.4,c);
   }
   txt('>',m?58:81,y,fs*.8,'#9a9c99');
   txt(cue.s.slice(0,n),x,y,fs,c);
   if(n<cue.s.length)caret(x+n*fs,y,fs,c,false,t,zap)
 }
 // The length of the unprinted part is anchored to the two actual glyphs 空白.
 function margin(cue,t,tx,ty,sz){
   const m=mobile,y=ty+(m?46:28),l=tx+sz*8,r=tx+sz*10,amber=cue.color;
   const a=lift((t-.36)/.39),b=lift((t-.973)/.4),f=lift((t-1.2)/.85);
   const tail=tx+sz*14,first=tx+sz*4;
   line(first,y,l,y,m?2.3:1.5,'#cc9457',a);
   echoDot(l,y,m?7.8:4.2,t-.67,amber);
   echoDot(r,y,m?7.8:4.2,t-.974,amber);
   line(r,y,tail,y,m?2.3:1.5,'#d5a565',b);
   if(f<=0)return;
   const c=m?890:1000,cy=m?1326:684;
   const span=m?1.8:1;
   let sx=c-135*span,sy=cy-13*span;
   if(m){
     const p=lift((t-1.2)/.55);
     C.beginPath();C.moveTo(tail,y);C.bezierCurveTo(tail+107*p,y,tail+28*p,y+(sy-y-24)*p,tail-85*p,y+(sy-y)*p);
     C.strokeStyle='#eab570';C.lineWidth=2.5;C.stroke();
     line(tail-85,sy,sx,sy,2.5,'#eab570',lift((t-1.63)/.46));
   }else line(tail,y,sx,sy,1.6,'#daac6e',lift((t-1.2)/.3));
   const u=m?t-1.82:t-1.35,v=smooth(u/.84),st=lift((u-.32)/.65);
   if(u<0)return;
   C.save();C.translate(c,cy);C.scale(span,span);
   const openSize=58*lift((u-.22)/.76);
   drawWith(v,()=>{
      poly('#4a301b',[[-207,51],[-7,-74],[156,53]]);
      poly('#a46b35',[[-124,48],[37,-82],[137,43]]);
      poly('#e9ae63',[[0,-31],[94,-66],[110,44],[54,44]]);
      poly('#5c3d23',[[61,5],[94,-66],[130,26]]);
      circle(0,0,openSize,'#060707');
      arc(0,0,70,-P,-P+P*st,1.3,'#ffcf87');
      arc(0,0,83,-3.43,-3.43+2.8*st,1,'#bc8d59');
      hatch(-117,-29,33,5,'#986c3f',-.62,st);
      line(51,42,133,-93,1.2,'#ffd490',st);
      line(57,42,139,-93,1,'#936d3e',st);
      circle(119,-70,5*st,'#ffc780');circle(158,-70,2.8*st,'#fece7b');
      circle(-101,24,6*st,'#120e09');
   });
   // End the horizontal rule before the blank and resume after it.
   const end=-Math.sqrt(58*58-13*13);
   line(-135,-13,end,-13,1.45,'#f9c980',lift(u/.38));
   echoDot(end,-13,3.5,u-.23,amber);
   line(-end,-13,208,-13,1.3,'#e6ae6e',st);
   echoDot(-end,-13,3.5,u-.47,amber);
   C.restore();
 }
 function frame(section,index,ms,opts={}){
   const {effect=true,light=false,quiet=false}=opts;
   const cues=sections[section].lines,cue=cues[index],t=ms*.001,fx=!!(effect&&cue.color&&cue.form);
   const n=count(cue,t,fx),isPage=section===2;
   const z=mobile?56:32,tc=cue.color||'#ffffff';
   C.save();
   if(isPage){
     base(index,Number(light),t,quiet);
     let x=mobile?364:246,y=mobile?1111:643;
     txt('>',mobile?305:208,y,z,'#aaa');
     if(fx)margin(cue,t,x,y,z);
     write(cue.s,n,x,y,z,mobile?88:48,mobile?15:29,tc,t,quiet,opts.turn);
   }else{
     monoHeader(index,cues.length);
     if(fx&&cue.form==='seek')seek(cue,n,t,quiet);
     else if(fx&&cue.form==='rise')rise(cue,n,t,quiet);
     else {
       const x=mobile?124:136,y=mobile?400:294,f=mobile?58:36;
       txt('>',mobile?57:85,y,f,'#9da09e');
       write(cue.s,n,x,y,f,mobile?95:66,mobile?18:27,tc,t,quiet)
     }
   }
   if(!isPage)finish(0);else if(fx)finish(mobile?1152:665);C.restore();
   return {full:n===cue.s.length,count:n,settled:t>=(fx?({rise:2.13,seek:3.86,margin:3.04})[cue.form]:cue.s.length/14+.15)};
 }
 // Atlas export uses the same paths as the player. Keep the text live in Ren’Py.
 if(!art)return function layer(cue,ms){
   C.clearRect(0,0,W,H);
   const t=ms*.001;
   if(cue.form==='seek')seek(cue,0,t,true);
   else if(cue.form==='rise')rise(cue,0,t,true);
   else if(cue.form==='margin')margin(cue,t,246,643,32);
   else throw Error('Unknown geometry '+cue.form);
 };
 return frame;
}

if (typeof module !== "undefined") module.exports=iwtRender;
