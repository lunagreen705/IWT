/* Deterministic low-contrast procedural VFX. No external assets, audio or random global state. */
(function(root,factory){const x=factory();if(typeof module==='object'&&module.exports)module.exports=x;else root.IWTVisual=x;})(typeof globalThis!=='undefined'?globalThis:this,function(){
 'use strict';const EFFECTS=['off','rain','snow','grain','anomaly'],TRANSITIONS=['dissolve','fade_black','wipe_left','mask'];const W=1280,H=720;
 const rand=n=>{let x=(n+0x9e3779b9)>>>0;x=Math.imul(x^(x>>>16),0x7feb352d)>>>0;x=Math.imul(x^(x>>>15),0x846ca68b)>>>0;return ((x^(x>>>16))>>>0)/4294967296;};
 const mod=(x,n)=>((x%n)+n)%n;
 function shake(amplitude,duration,elapsed,reduced=false){if(reduced||duration<=0||elapsed>=duration)return {x:0,y:0};const t=Math.max(0,elapsed/duration),fade=1-t;return {x:Math.sin(t*8*Math.PI)*amplitude*fade,y:Math.sin(t*6*Math.PI)*amplitude*.28*fade};}
 function particles(mode,intensity,elapsed=0,reduced=false){if(mode==='off'||intensity<=0)return [];const strength=Math.min(1,Math.max(0,intensity)),t=reduced?0:Math.max(0,elapsed)/1000,items=[];
  const count=Math.round(({rain:90,snow:55,grain:220,anomaly:6}[mode]||0)*strength);
  for(let i=0;i<count;i++){const x0=rand(i*11+3)*W,y0=rand(i*11+5)*H,v=rand(i*11+7);
   if(mode==='rain'){const x=mod(x0+t*(24+v*28),W),y=mod(y0+t*(175+v*120),H);items.push({kind:'line',x,y,x2:x-6-v*8,y2:y+12+v*16,width:1,color:'#a7b9c3',alpha:.08+.14*strength});}
   else if(mode==='snow'){items.push({kind:'dot',x:mod(x0+Math.sin(t*.8+v*6)*18,W),y:mod(y0+t*(22+v*26),H),radius:1+v*2,color:'#dfe4e2',alpha:.12+.16*strength});}
   else if(mode==='grain'){const tick=Math.floor(t*8);items.push({kind:'rect',x:rand(i*19+tick*953+17)*W,y:rand(i*19+tick*953+31)*H,w:1+v*2,h:1+v*2,color:i%2?'#d8d5c8':'#6c6960',alpha:.07+.10*strength});}
   else if(mode==='anomaly'){const tick=Math.floor(t*2);items.push({kind:'rect',x:rand(i*31+tick*71+9)*W*.6,y:rand(i*31+tick*71+15)*H,w:60+v*280,h:1+v*3,color:'#9cb4ad',alpha:.06+.13*strength});}
  }return items;
 }
 function paint(ctx,mode,intensity,elapsed,reduced){ctx.save();for(const item of particles(mode,intensity,elapsed,reduced)){ctx.globalAlpha=item.alpha;ctx.strokeStyle=item.color;ctx.fillStyle=item.color;if(item.kind==='line'){ctx.lineWidth=item.width;ctx.beginPath();ctx.moveTo(item.x,item.y);ctx.lineTo(item.x2,item.y2);ctx.stroke();}else if(item.kind==='dot'){ctx.beginPath();ctx.arc(item.x,item.y,item.radius,0,Math.PI*2);ctx.fill();}else ctx.fillRect(item.x,item.y,item.w,item.h);}ctx.restore();}
 function motionDefault(actor=''){return {actor,dx:0,dy:0,scale:1,opacity:1,duration:0,breath:false};}
 function actorRect(rect,slot,motion,elapsed=0,reduced=false){const m=motion||motionDefault(slot.character||'');const breathing=m.breath&&!reduced?1+.012*(.5-.5*Math.cos(elapsed/1000*Math.PI/2)):1,scale=m.scale*breathing;return {x:slot.x+m.dx+(rect.x-slot.x)*scale,y:slot.feet+m.dy+(rect.y-slot.feet)*scale,width:rect.width*scale,height:rect.height*scale,opacity:m.opacity};}
 function tintColor(hex,opacity){const rgb=[1,3,5].map(i=>Math.round(255+(parseInt(hex.slice(i,i+2),16)-255)*opacity));return '#'+rgb.map(v=>Math.max(0,Math.min(255,v)).toString(16).padStart(2,'0')).join('');}
 function maskOldAlpha(red,t,ramp=8,reverse=false){const progress=Math.max(0,Math.min(1,t)),value=(reverse?255-red:red)/255,offset=-1+(1+ramp/256)*progress;return Math.round(255*(1-Math.max(0,Math.min(1,(value+offset)*256/ramp))));}
 return {EFFECTS,TRANSITIONS,maskOldAlpha,shake,particles,paint,motionDefault,actorRect,tintColor};
});
