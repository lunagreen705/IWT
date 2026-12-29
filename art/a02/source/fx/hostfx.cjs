const {createCanvas,loadImage}=require('@napi-rs/canvas'),fs=require('fs'),ds=require('../../cast.json'),S=require('sharp')
const colors=['#d7dfdf','#50da98','#f04454','#80bbff','#ffe362','#c387ff'],root='effects/'
const pi=Math.PI,polar=(x,y,r,a)=>[x+r*Math.cos(a),y+r*Math.sin(a)],clamp=x=>Math.max(0,Math.min(1,x))
function rect(c,x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
function path(c,p,color,width=1,fill=false){c.beginPath();p.forEach(([x,y])=>c.lineTo(x,y));if(fill){c.closePath();c.fillStyle=color;c.fill()}else{c.lineWidth=width;c.strokeStyle=color;c.stroke()}}
function ring(c,x,y,r,color,w=1,a=0,b=2*pi){c.beginPath();c.arc(x,y,r,a,b);c.lineWidth=w;c.strokeStyle=color;c.stroke()}
function draw(c,i,k){
let a=colors[i],w=1280,h=188,f=k/23,x=1205,y=144
if(i===0){rect(c,0,0,w,2,'#e1e1e1');rect(c,0,5,w,1,'#a0a0a0');if(k<17||k===23)rect(c,x-21,y,21,4,a)}
if(i===1){rect(c,0,180,w,4,'#39b87e');if(k<18||k>22)rect(c,x-45,y,45,4,a)}
if(i===2){for(let [d,r,b] of [[2,6,'#8e2033'],[12,2,'#c33848']]){
for(let u of [d,w-d-r])rect(c,u,d,r,h-2*d,b)
for(let v of [d,h-d-r])rect(c,d,v,w-2*d,r,b)
}for(let u of [11,1269])for(let v of [11,177])for(let [size,col] of [[10,'#9e2138'],[6,'#21090e'],[3,'#f0535a']])rect(c,u-size,v-size,2*size,2*size,col)
rect(c,x-17,y-15,17,17,a)}
if(i===3){for(let [u,v,s] of [[1277,3,-1],[2,186,1]]){
c.save();c.translate(u,v);c.scale(s,-s)
for(let r of [15,39,45,62,69])ring(c,0,0,r,r===45?'#91c5ec':'#528dda',r===62?2:1,0,pi/2)
for(let j=1;j<24;j++){let theta=pi*j/48;path(c,[polar(0,0,48,theta),polar(0,0,j%4?53:60,theta)],j%4?'#528dda':a,j%4?1:2)}
let t=k<0?0:Math.floor(k/12)/7*pi/2
path(c,[[0,0],polar(0,0,65,t)],'#d8edff',2)
path(c,[[0,0],polar(0,0,32,t/3+pi/3)],a,2)
ring(c,0,0,6,'#b2daff',4);c.restore()}
for(let r of [8,14])ring(c,x-9,y-5,r,a,2)
if(k>=0){ring(c,x-9,y-5,18,'#4a77ac',2);if(k<84)ring(c,x-9,y-5,18,'#c7e6ff',3,-pi/2,pi*2*(1-k/84)-pi/2)}
}
if(i===4){
let lines=[[[503,3],[644,3],[670,20],[666,3],[966,3],[992,17],[982,3],[1238,3],[1276,42],[1276,3]],[[2,147],[2,184],[205,184],[233,158],[220,184],[903,184],[952,154],[929,184],[1280,184]]]
for(let p of lines){if(k<15)path(c,p.map(([x,y])=>[x+3,y+(y<60?7:-7)+Math.sin(k*1.45)*2]),'#b48236',2)
path(c,p,a,k<15?3:4)}
let v=k<15?Math.round(3*Math.sin(k*1.7)):0
if(k<15)path(c,[[x-26,y-7+v],[x+2,y-17+v],[x-19,y+7+v],[x-26,y-7+v]],'#b78131',2)
path(c,[[x-24,y-10],[x,y-17],[x-14,y+5],[x-24,y-10]],a,3)
}
if(i===5){
for(let u=7;u<1280;u+=15)for(let v of [0,187])rect(c,u,v,1,(v===0?1:-1)*((u-7)%60?10:18),'#a175cf')
for(let v=3;v<188;v+=15)for(let u of [0,1279])rect(c,u,v,(u===0?1:-1)*(v%60===3?18:10),1,'#cb813c')
c.strokeStyle='#ab7adc';c.lineWidth=1;c.strokeRect(11.5,11.5,1257,165)
for(let u of [15,1265])for(let v of [15,173]){rect(c,u-15,v-1,30,2,'#ff943e');rect(c,u-1,v-15,2,30,'#ff943e');ring(c,u,v,8,'#ffe1a4',1)}
let m=x-12,b=y-7;for(let r of [9,15])ring(c,m,b,r,r==9?'#ff943e':a,1.5)
c.save();c.translate(m,b);c.rotate(-Math.PI/3*(1-clamp(f*1.5))**2);rect(c,-21,-1,42,2,'#ff943e');rect(c,-1,-21,2,42,a);c.restore()
}}
async function main(){
let meta={screen:[1280,720],origin:[0,532],frame:[1280,188],fps:12,layout:'row-major',tracks:[]}
for(let [i,d] of ds.entries()){
let num=i===2?1:i===3?28:24,cols=i===3?2:Math.min(num,3),rows=num/cols,C=createCanvas(1280*cols,188*rows),p=C.getContext('2d')
for(let k=0;k<num;k++){
let cell=createCanvas(1280,188),c=cell.getContext('2d');draw(c,i,i===3?k*3:k)
p.drawImage(cell,k%cols*1280,Math.floor(k/cols)*188)
if(k===num-1||i===3&&k===0){if(i===3){c.clearRect(0,0,1280,188);draw(c,i,-1)}fs.writeFileSync(root+d.id+'_still.png',cell.toBuffer('image/png'))}
}
fs.writeFileSync(root+d.id+'_fx.png',C.toBuffer('image/png'))
meta.tracks.push({id:d.id,file:d.id+'_fx.png',still:d.id+'_still.png',frames:num,cols,rows,fps:i===3?4:12,duration_seconds:i===3?7:i===2?0:2,loop:i<2,trigger:['idle','idle','hold','farewell_only','truth_stop_at_15','enter_once'][i]})}
fs.writeFileSync(root+'atlas.json',JSON.stringify(meta,null,2))}
if(require.main===module)main()
module.exports={draw,colors,ring,path,rect,polar}
