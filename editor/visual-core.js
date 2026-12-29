/* Deterministic low-contrast procedural VFX. No external assets, audio or random global state. */
(function(root,factory){const x=factory();if(typeof module==='object'&&module.exports)module.exports=x;else root.IWTVisual=x;})(typeof globalThis!=='undefined'?globalThis:this,function(){
 'use strict';const EFFECTS=['off','rain','snow','grain','anomaly','paper_dust','window_light','trace_echo','nora_observe','nora_reciprocal','aurelia_outward','aurelia_inward'],TRANSITIONS=['dissolve','fade_black','wipe_left','mask'];const W=1280,H=720;
 const rand=n=>{let x=(n+0x9e3779b9)>>>0;x=Math.imul(x^(x>>>16),0x7feb352d)>>>0;x=Math.imul(x^(x>>>15),0x846ca68b)>>>0;return ((x^(x>>>16))>>>0)/4294967296;};
 const mod=(x,n)=>((x%n)+n)%n;
 function shake(amplitude,duration,elapsed,reduced=false){if(reduced||duration<=0||elapsed>=duration)return {x:0,y:0};const t=Math.max(0,elapsed/duration),fade=1-t;return {x:Math.sin(t*8*Math.PI)*amplitude*fade,y:Math.sin(t*6*Math.PI)*amplitude*.28*fade};}
 function particles(mode,intensity,elapsed=0,reduced=false,traces=[]){if(mode==='off'||intensity<=0)return [];const strength=Math.min(1,Math.max(0,intensity)),t=reduced?0:Math.max(0,elapsed)/1000,items=[];
  if(['paper_dust','window_light','trace_echo','nora_observe','nora_reciprocal','aurelia_outward','aurelia_inward'].includes(mode))return narrativeParticles(mode,strength,t,traces);
  const count=Math.round(({rain:90,snow:55,grain:220,anomaly:6}[mode]||0)*strength);
  for(let i=0;i<count;i++){const x0=rand(i*11+3)*W,y0=rand(i*11+5)*H,v=rand(i*11+7);
   if(mode==='rain'){const x=mod(x0+t*(24+v*28),W),y=mod(y0+t*(175+v*120),H);items.push({kind:'line',x,y,x2:x-6-v*8,y2:y+12+v*16,width:1,color:'#a7b9c3',alpha:.08+.14*strength});}
   else if(mode==='snow'){items.push({kind:'dot',x:mod(x0+Math.sin(t*.8+v*6)*18,W),y:mod(y0+t*(22+v*26),H),radius:1+v*2,color:'#dfe4e2',alpha:.12+.16*strength});}
   else if(mode==='grain'){const tick=Math.floor(t*8);items.push({kind:'rect',x:rand(i*19+tick*953+17)*W,y:rand(i*19+tick*953+31)*H,w:1+v*2,h:1+v*2,color:i%2?'#d8d5c8':'#6c6960',alpha:.07+.10*strength});}
   else if(mode==='anomaly'){const tick=Math.floor(t*2);items.push({kind:'rect',x:rand(i*31+tick*71+9)*W*.6,y:rand(i*31+tick*71+15)*H,w:60+v*280,h:1+v*3,color:'#9cb4ad',alpha:.06+.13*strength});}
  }return items;
 }
 // B60/B63: subdued, bounded procedural geometry. Only trace_echo reads acquired traces.
 const TRACE_ORDER=['vera','mila','laurent','gideon','aurelia'];
 function narrativeParticles(mode,strength,t,traces=[]){
  const out=[],phase=Math.floor(t*4)%16,shift=Math.min(phase,16-phase);
  const alpha=mode==='paper_dust' ? .06+.12*strength : mode==='window_light' ? .035+.085*strength : mode==='trace_echo' ? .08+.14*strength : .04+.08*strength;
  const line=(color,x,y,x2,y2,width=1)=>out.push({kind:'line',color,x,y,x2,y2,width,alpha});
  const dot=(color,x,y,radius=1)=>out.push({kind:'dot',color,x,y,radius,alpha});
  const box=(color,x,y,n)=>{line(color,x,y,x+n,y);line(color,x+n,y,x+n,y+n);line(color,x+n,y+n,x,y+n);line(color,x,y+n,x,y);};
  const poly=(color,points,width=1)=>{for(let i=1;i<points.length;i++)line(color,...points[i-1],...points[i],width);};
  if(mode==='paper_dust'){
   const tick=Math.floor(t*12)/12;
   for(let i=0;i<Math.round(32*strength);i++){const v=rand(i*11+7),x=Math.floor(110+mod(rand(i*11+3)*1280/1280*1060+tick*(3+v*5),1060)),y=Math.floor(74+mod(rand(i*11+5)*720/720*380-tick*(1+v*2),380));dot('#cfbfa3',x,y,Math.floor(1+v*2));}
  }else if(mode==='window_light'){
   for(let i=0;i<4;i++)line('#d7dfdf',1140+i*22+shift,76+i*13,930+i*24+shift,400+i*10,1+(i===1?1:0));
  }else if(mode==='nora_observe'){
   // White negative space: incomplete corner marks never fill the observed field.
   const c='#e6e4db',d=Math.floor(shift/2);
   poly(c,[[80+d,166],[80+d,136],[110+d,136]]);
   poly(c,[[1200-d,166],[1200-d,136],[1170-d,136]]);
   poly(c,[[80+d,366],[80+d,396],[110+d,396]]);
   poly(c,[[1200-d,366],[1200-d,396],[1170-d,396]]);
  }else if(mode==='nora_reciprocal'){
   // Balanced opposing open paths, without assigning another person's color.
   const c='#e6e4db',d=shift;
   poly(c,[[80,232],[132+d,232],[150+d,216]]);
   poly(c,[[212,276],[160-d,276],[142-d,292]]);
   poly(c,[[1068,232],[1120+d,232],[1138+d,216]]);
   poly(c,[[1200,276],[1148-d,276],[1130-d,292]]);
  }else if(mode==='aurelia_outward'){
   // Two open outward fans: connection, not possession.
   const c='#ff943e',d=shift;
   poly(c,[[1100,268],[1144+d,244],[1186+d,204]],2);
   poly(c,[[1100,272],[1144+d,282],[1186+d,318]],2);
   dot(c,1098,270,2);
  }else if(mode==='aurelia_inward'){
   // Inward nested enclosure: no orange or outgoing rays.
   const c='#c387ff',d=Math.floor(shift/2);
   box(c,1114+d,252+d,68-2*d);
   box(c,1128+d,266+d,40-2*d);
   dot(c,1148,286,2);
  }else if(mode==='trace_echo'){
   const active=new Set(traces);
   if(active.has('vera')){line('#50da98',80,128+shift,218,128+shift,2);line('#50da98',80,137+shift,166,137+shift);}
   if(active.has('mila')){box('#f04454',80+shift,228,24);box('#f04454',86+shift,234,12);dot('#f04454',92+shift,240,2);}
   if(active.has('laurent')){poly('#80bbff',[[1100,136+shift],[1111,111+shift],[1134,98+shift],[1160,101+shift],[1180,118+shift]],2);dot('#80bbff',1138,123+shift,2);}
   if(active.has('gideon'))poly('#ffe362',[[80,406+shift],[112,406+shift],[126,387+shift],[124,406+shift],[155,406+shift],[166,396+shift],[164,406+shift],[205,406+shift]],2);
   if(active.has('aurelia')){line('#c387ff',1112,290+shift,1184,290+shift,2);line('#ff943e',1148,254+shift,1148,326+shift,2);box('#c387ff',1138,280+shift,20);dot('#ff943e',1148,290+shift,2);}
  }
  return out;
 }
 function activeEffect(effect,traces=[]){return !!effect&&effect.intensity>0&&EFFECTS.includes(effect.mode)&&effect.mode!=='off'&&(effect.mode!=='trace_echo'||traces.some(t=>TRACE_ORDER.includes(t)));}
 function paint(ctx,mode,intensity,elapsed,reduced,traces=[]){ctx.save();for(const item of particles(mode,intensity,elapsed,reduced,traces)){ctx.globalAlpha=item.alpha;ctx.strokeStyle=item.color;ctx.fillStyle=item.color;if(item.kind==='line'){ctx.lineWidth=item.width;ctx.beginPath();ctx.moveTo(item.x,item.y);ctx.lineTo(item.x2,item.y2);ctx.stroke();}else if(item.kind==='dot'){ctx.beginPath();ctx.arc(item.x,item.y,item.radius,0,Math.PI*2);ctx.fill();}else ctx.fillRect(item.x,item.y,item.w,item.h);}ctx.restore();}
 function motionDefault(actor=''){return {actor,dx:0,dy:0,scale:1,opacity:1,duration:0,breath:false};}
 function actorRect(rect,slot,motion,elapsed=0,reduced=false){const m=motion||motionDefault(slot.character||'');const breathing=m.breath&&!reduced?1+.012*(.5-.5*Math.cos(elapsed/1000*Math.PI/2)):1,scale=m.scale*breathing;return {x:slot.x+m.dx+(rect.x-slot.x)*scale,y:slot.feet+m.dy+(rect.y-slot.feet)*scale,width:rect.width*scale,height:rect.height*scale,opacity:m.opacity};}
 function tintColor(hex,opacity){const rgb=[1,3,5].map(i=>Math.round(255+(parseInt(hex.slice(i,i+2),16)-255)*opacity));return '#'+rgb.map(v=>Math.max(0,Math.min(255,v)).toString(16).padStart(2,'0')).join('');}
 function maskOldAlpha(red,t,ramp=8,reverse=false){const progress=Math.max(0,Math.min(1,t)),value=(reverse?255-red:red)/255,offset=-1+(1+ramp/256)*progress;return Math.round(255*(1-Math.max(0,Math.min(1,(value+offset)*256/ramp))));}
 return {EFFECTS,TRANSITIONS,maskOldAlpha,shake,particles,paint,activeEffect,motionDefault,actorRect,tintColor};
});
