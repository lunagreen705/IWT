const fs=require('fs'),S=require('sharp'),{createCanvas,loadImage}=require('@napi-rs/canvas'),{rect,path,ring,polar}=require('./hostfx.cjs')
const dir='glass/',ids=['vera','mila','laurent','gideon','aurelia'],P=[
['#125846','#7eebbe','#289269','#164939','#45ba84'],
['#8a1a31','#ff9891','#b42142','#5c1128','#dc3947'],
['#17487f','#b4e3ff','#225693','#437fc7','#0d2e59','#65baf2'],
['#ffcc40','#fff2a0','#d88212','#794a20','#f5a817'],
['#bf4b1d','#ffe1a4','#ff8a34','#7f3520','#ffa957'],
['#592a86','#d7a5ff','#7443ba','#402460','#b467e2']]
const pi=Math.PI,L='#0f1922',mix=(a,b,t)=>a+(b-a)*t
function plate(idx){
let C=createCanvas(800,920),c=C.getContext('2d')
function jewel(x,y,r,colors,k=8){
for(let j=0;j<k;j++){let a=j*2*pi/k,p=polar(x,y,r,a),q=polar(x,y,r,a+2*pi/k),m=polar(x,y,r*.53,a+pi/k)
for(let [n,t] of [[[p,q,m],4],[[p,m,[x,y]],0],[[q,m,[x,y]],1]]){path(c,n,colors[(j+t)%colors.length],1,true);path(c,n.concat([n[0]]),L,.85)}
}
ring(c,x,y,r,L,2);ring(c,x,y,r*.22,colors[1],2)}
function tile(x,y,w,h,co,j){let a=[x,y],b=[x+w,y],d=[x+w,y+h],e=[x,y+h],m=[x+w*((j%3)*.13+.35),y+h*(.38+j%2*.22)]
let pts=[a,b,d,e];for(let k=0;k<4;k++){let u=pts[k],v=pts[(k+1)%4];path(c,[u,v,m],co[(j+k)%5],1,true);path(c,[u,v,m,u],L,1.1)}
path(c,[a,b,d,e,a],L,2.6)}
if(idx===0){for(let j=0;j<3;j++)for(let k=0;k<2;k++)for(let [z,h] of [[739,25],[764,33],[797,26]])tile(142+j*180+k*78,z,78,h,P[0],k+j*2+(z%3))}
if(idx===1){jewel(220,498,40,P[1]);c.strokeStyle='#ffe1bd';c.lineWidth=2;for(let s of [12,24])c.strokeRect(220-s,498-s,2*s,2*s)
for(let [k,x] of [142,220].entries()){tile(x+6,611,66,41,P[1],3+k);tile(x,652,78,39,P[1],k);tile(x,691,78,47,P[1],k+1);c.strokeStyle='#f98582';c.lineWidth=2;for(let s of [30,50])c.strokeRect(x+39-s/2,691-s/2,s,s)}}
if(idx===2){let x=400,y=316
c.fillStyle='#0b2440';c.beginPath();c.arc(x,y,148,0,pi*2);c.fill()
for(let j=0;j<64;j++){let a=j*pi/32;path(c,[polar(x,y,j%4?138:131,a),polar(x,y,146,a)],'#93bede',1.8)}
for(let j=0;j<8;j++){
let a=j*pi/4;jewel(...polar(x,y,90,a),33,P[2])
for(let d of [-1,1]){let b=a+pi/8;path(c,[polar(x,y,43,b),polar(x,y,81,b+d*.112),polar(x,y,132,b)],P[2][d<0?0:3],0,true)}}
jewel(x,y,37,P[2],12);ring(c,x,y,18,'#baebff',2)}
if(idx===3){
jewel(580,498,40,P[3],6);path(c,[[580,470],[558,512],[602,512],[580,470]],'#fff4c5',3)
for(let [k,x] of [502,580].entries()){tile(x+6,611,66,41,P[3],k);tile(x,652,78,86,P[3],k+2);path(c,[[x,711],[x+53,660],[x+37,701],[x+78,674]],L,3.5)}}
if(idx===4){
jewel(400,568,40,[...P[4].slice(0,3),...P[5].slice(0,3)],12)
for(let [u,d,k] of [[322,1,4],[478,-1,5]]){let co=P[k];tile(d>0?u:u-78,652,78,86,co,0)
path(c,[[u,732],[u+39*d,624],[u+78*d,732]],co[2],0,true)
path(c,[[u,732],[u+39*d,624],[u+33*d,710]],co[0],0,true)
let pts=Array.from({length:87},(_,i)=>[400-d*50*Math.sin(i*pi/32),651+i])
path(c,pts,L,6);path(c,pts,co[1],3)}}
return C}
;(async()=>{
let lead=await loadImage('glass/lead.png')

let C=createCanvas(1800,690),c=C.getContext('2d');rect(c,0,0,1800,690,'#071019')
for(let i=0;i<5;i++){
let a=plate(i),b=a.toBuffer('image/png'),id=ids[i];fs.writeFileSync(dir+id+'_pane.png',b)
let glow=await S(b).blur(19).png().toBuffer();fs.writeFileSync(dir+id+'_glow.png',glow)
for(let x of [0,1]){c.globalAlpha=.80;c.drawImage(await loadImage(glow),x?1200:i*220+25,x?30:205,x?530:220,x?610:253);c.globalAlpha=1;c.drawImage(a,x?1200:i*220+25,x?30:205,x?530:220,x?610:253)}
c.drawImage(lead,i*220+25,205,220,253)
}
c.drawImage(lead,1200,30,530,610)
await S(C.toBuffer('image/png')).resize(920).toFile('reference/glass_layers.png')
})()
