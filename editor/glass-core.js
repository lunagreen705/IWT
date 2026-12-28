/* Paint the recorded original Ren'Py IwtGlass operations; no authored shapes are changed. */
(function(root,factory){const api=typeof module==='object'&&module.exports?factory(require('./glass-geometry.js')):factory(root.IWTGlassGeometry);if(typeof module==='object'&&module.exports)module.exports=api;else root.IWTGlass=api;})(typeof globalThis!=='undefined'?globalThis:this,function(G){
 'use strict';
 const ACTORS=G.order;
 function operations(traces){const included=new Set(traces||[]);return ACTORS.flatMap(a=>included.has(a)?G.actors[a]:[]);}
 function paint(ctx,traces){
  for(const op of operations(traces)){
   const [kind,color]=op;ctx.fillStyle=color;ctx.strokeStyle=color;
   if(kind==='rect'){const [x,y,w,h]=op[2],width=op[3];if(width){ctx.lineWidth=width;ctx.strokeRect(x,y,w,h);}else ctx.fillRect(x,y,w,h);}
   else if(kind==='circle'){const [x,y]=op[2],r=op[3],width=op[4];ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);if(width){ctx.lineWidth=width;ctx.stroke();}else ctx.fill();}
   else if(kind==='polygon'){const points=op[2];ctx.beginPath();ctx.moveTo(...points[0]);for(const point of points.slice(1))ctx.lineTo(...point);ctx.closePath();ctx.fill();}
   else if(kind==='lines'){const closed=op[2],points=op[3];ctx.beginPath();ctx.moveTo(...points[0]);for(const point of points.slice(1))ctx.lineTo(...point);if(closed)ctx.closePath();ctx.lineWidth=op[4];ctx.stroke();}
  }
 }
 return {ACTORS,operations,paint,width:G.width,height:G.height};
});
