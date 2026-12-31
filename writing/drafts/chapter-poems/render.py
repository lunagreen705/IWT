from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageFilter
import numpy as np,math,json,subprocess,sys,random,os
from pathlib import Path
from functools import lru_cache
from math import sin,cos,pi,exp
W=960;H=W;FPS=24;D=10;N=D*FPS
def font(sz,b=False,sans=False):
 f='Sans' if sans else 'Serif'; t='Bold' if b else 'Regular'
 return ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto%sCJK-%s.ttc'%(f,t),sz,index=3)
font=lru_cache(None)(font)
codes={
'E':['埃斯特','無色・冷白','#EDF1F3','折射 映照 透光'],
'V':['維拉','鼠尾草綠','#829682','萌芽 蔓延 包覆'],
'M':['米拉','磚紅','#9D6059','牽引 侵蝕 斷裂'],
'L':['洛朗','冷鋼藍','#65829B','停滯 回溯 消逝'],
'G':['基甸','暗赭黃','#A88B4E','震顫 收縮 崩散'],
'O':['奧蕾莉亞','暖橙','#FF943E','暈染 聚攏 吞沒'],
'P':['奧蕾莉亞','深紫','#A175CF','纏繞 滲透 沉溺']}
root=Path(__file__).resolve().parent
chap=[['序章　04-B']]+[[f'{n:02d}　{t}'] for n,t in enumerate((root/'titles.txt').read_text(encoding='utf-8').splitlines(),1)]
poems=[s.split(' ',1) for s in (root/'poems.txt').read_text(encoding='utf-8').splitlines()]
def parse(i):
 k,s=poems[i];a,c,h,m=codes[k[0]];f=m.split()[int(k[1])-1]
 return k,s.split('/'),a,c,h,f,chap[i//2+1][0].split('　')[1],['章初','章尾'][i%2]
def ease(v):
 v=min(1,max(0,v));return v*v*(3-2*v)
def lerp(a,b,p):return a+(b-a)*p
def palette(k):
 hue={'E':'d2e0e8','V':'96c8a1','M':'f06b5f','L':'76b1ed','G':'deb152','O':'ff9842','P':'b28ce4'}[k[0]]
 rgb=np.array(list(bytes.fromhex(hue)))
 bg=np.array([8,10,15])
 cols=np.array([bg,bg*.74+rgb*.10,rgb*.61,rgb,rgb*.43+np.array([255,251,239])*.57,[255,254,244]])
 return np.stack([np.interp(np.arange(256),[0,34,105,167,222,255],v) for v in cols.T],1).astype('uint8').tobytes()
def fixed(i):
 k,ls,a,c,h,f,title,side=parse(i)
 y,x=np.indices((H,W),dtype='float32')
 r=np.sqrt((x-480)**2+(y-253)**2)
 rng=np.random.default_rng(360+i//30)
 pix=5+5*np.exp(-((x-480)/394)**2-((y-470)/370)**2)+18*np.exp(-(r/168)**2)+7*np.exp(-((r-92)/36)**2)+rng.normal(0,1.15,r.shape)
 base=Image.fromarray(np.clip(pix,0,255).astype('uint8'))
 d=ImageDraw.Draw(base)
 def txt(x,y,s,size,l=191,anchor='mm',sans=True):d.text((x,y),s,fill=l,font=font(size,False,sans),anchor=anchor)
 R=random.Random(220+i//30)
 for n in range(160):
  xx=R.uniform(35,925); yy=R.uniform(110,811);rr=R.choice([.35,.5,1])
  if yy<360 or abs(xx-480)>341:d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=R.randint(32,105))
 txt(66,61,'I   W O N D E R ,   T O O',18,190,'lm')
 txt(894,61,('Ⅰ   Islands   ／   孤 島' if i<30 else 'Ⅱ   Ruins   ／   廢 墟'),18,192,'rm')
 for h0 in [100,838]:
  d.line((67,h0,893,h0),50)
  for xx in [67,893]:d.polygon([(xx-3,h0),(xx,h0-3),(xx+3,h0),(xx,h0+3)],138)
 txt(67,890,'%02d   ／   %s語'%(i//2+1,side),22,211,'lm')
 txt(894,890,a+'    ·    '+c+'    ／    '+k+'  '+f,21,204,'rm')
 txt(480,400,title,22,154,'mm',False)
 d.line((479,111,479,131),85);d.ellipse((477,129,481,133),148)
 sz=min(46,735//max(map(len,ls)));sp=82 if len(ls)<4 else 78
 imgs=[]
 for j,l in enumerate(ls):
  w=int(font(sz).getlength(l))+14
  im=Image.new('L',(w,80));dd=ImageDraw.Draw(im)
  dd.text((w//2,39),l,font=font(sz),anchor='mm',fill=239)
  imgs.append((im,(W-w)//2,round(612+(j-(len(ls)-1)*.5)*sp)-40))
 return k,base,imgs,palette(k)
def emblem(k,t):
 scale=2;size=250; im=Image.new('L',(500,500));d=ImageDraw.Draw(im)
 def pt(x,y):return (250+2*x,250+2*y)
 def arc(x,y,r,a=0,b=360,v=134,w=1):d.arc((*pt(x-r,y-r),*pt(x+r,y+r)),a,b,fill=v,width=w*2)
 def line(arr,v=157,w=1):d.line([pt(x,y) for x,y in arr],fill=v,width=2*w,joint='curve')
 def dot(x,y,r=2,v=200):d.ellipse((*pt(x-r,y-r),*pt(x+r,y+r)),fill=v)
 def star(x,y,r):
  d.polygon([pt(x+cos(a*pi/4)*r*(.19 if a%2 else .8),y+sin(a*pi/4)*r*(.2 if a%2 else 1.3)) for a in range(8)],237)
 p=ease(t/2.8);u=t*.44;z=sin(u);b=t*9
 arc(0,0,96,-90+b*0.38, -90+b*0.38+295*p,72)
 arc(0,0,101,120-b,120-b+58*p,132)
 for a in range(0,360,15):
  x,y=cos(a*pi/180),sin(a*pi/180)
  line([(x*91,y*91),(x*(96 if a%90 else 103),y*(96 if a%90 else 103))],90)
 def orbit(r,a):return r*cos(a),r*sin(a)
 if k=='E1':
  line([(-50,38),(0,-56),(50,38),(-50,38)],182)
  line([(-107,-8+z*17),(-18,-19),(26,1)],202)
  for a in range(-2,3):line([(26,1),(97,23+a*(3+6*p))],164+a*21)
  star(-18,-19,8)
 elif k=='E2':
  for a in [-1,1]:
   x=a*(30+18*sin(u));arc(x,0,48,-90,270,163)
   line([(-76,a*10),(76,-a*10)],89)
  star(0,0,10);dot(0,55*z)
 elif k=='E3':
  for a in [-1,1]:line([(a*49,-60),(a*(4+13*p),-36),(a*(4+13*p),57),(a*49,73)],158)
  for v in range(-4,5):line([(0,-34),(v*(6+p*8),68)],105+v*9)
  star(0,-34,11)
 elif k[0]=='V':
  for j in range(3):
   h=ease((t-.24*j)/2.1);a=(-1,1,0)[j]
   path=[(a*(39+8*z)*q*q+5*sin(q*5+u)*q,76-(122+28*(j==2))*q) for q in np.linspace(0,h,36)]
   line(path,163);dot(*path[-1],2+h)
   for l in (11,21,30):
    x,y=path[l];sg=1 if (l+j)%2 else -1; rad=h*(14+sin(u+l)*3)
    for m in [-1,1]:line([(x+sg*rad*(q*1.4+m*.32*sin(q*pi)),y-rad*(q-m*.27*sin(q*pi))) for q in np.linspace(0,1,14)],128 if m>0 else 181)
  if k=='V2':arc(0,0,72,90,90+294*p,180);dot(*orbit(72,pi/2+294*p*pi/180))
  if k=='V3':
   for rad in (61,69,76):arc(0,0,rad,90-154*p,90+154*p,119)
 elif k[0]=='M':
  for a in [-1,1]:
   for j in range(5):
    x=a*(72-j*8);y=(j-2)*32;q=a*(37-34*p+5*z)
    if k=='M2':q=a*(-28+13*sin(u+j*.7))
    if k=='M3':q=a*(3+26*ease((t-1.4)*3)+j*3)
    line([(x,y),(q,-y*.28),(a*35,-y)],114+j*15);dot(x,y,1.8)
  star(0,0,7)
 elif k[0]=='L':
  r={'L1':min(t,2)*1.6,'L2':-u*2,'L3':u*1.3}[k]
  for j in range(4):
   a=r-.19*j;line([(0,0),orbit(74-j*5,a)],198-j*39);arc(0,0,74-j*5,a*180/pi-85,a*180/pi,178-j*30)
  line([(0,0),orbit(42,r*.23-2)],193);star(*orbit(74,r),7);dot(0,0,4)
  if k=='L3':
   for j in range(38):dot(*orbit(70+(j%6)*p*5,r-0.14*j),1,183-j*3)
 elif k[0]=='G':
  for a in range(12):
   q=a*pi/6;r=(52+15*(1-p) if k=='G2' else 46)+sin(t*13+a)*3*(k=='G1')+(p*(a%5)*9 if k=='G3' else 0)
   arc(0,0,r,30*a,30*a+20,163,2);line([orbit(r-4,q),orbit(r+10,q)],111);dot(*orbit(r+12,q))
  line([(-79,0),(-32,0),(-15,8),(0,-37+6*sin(t*5)),(15,30),(27,0),(79,0)],217)
 elif k[0]=='O':
  for j in range(8):
   r=13+j*8
   if k=='O1':r*=.8+.2*p+.06*sin(u-j)
   if k=='O2':r=14+(r-14)*(1-.48*p)
   if k=='O3':r+=7*sin(u+j)
   arc(0,0,r,j*30+b,j*30+b+245,205-j*15,2 if j==1 else 1)
   dot(*orbit(r,(j*30+b)*pi/180))
  star(0,0,10+z*3)
 elif k[0]=='P':
  for j in range(5):
   q=j*.22;path=[]
   for a in range(101):
    h=a*pi/50;x=66*sin(h+q);y=55*sin(2*h+q+u)
    if k=='P2':x=68*cos(h);y=49*sin(h)+j*7+sin(5*h+u)*10-12
    if k=='P3':x=70*cos(h)*(.75+sin(q)*.4);y=sin(h)*32+q*60-34+12*sin(u)
    path.append((x,y))
   line(path,88+23*j);dot(*path[int((t*9+j*13)%100)],2)
  star(0,(-60+112*p) if k=='P3' else 0,8)
 return im.resize((250,250),Image.Resampling.LANCZOS)
def render(i,config,t):
 k,base,imgs,pal=config;im=base.copy()
 def overlay(s,x,y,f=1):
  if f<=0:return
  if f<1:s=s.point([int(j*f) for j in range(256)])
  box=x,y,x+s.width,y+s.height
  im.paste(ImageChops.lighter(im.crop(box),s),box)
 overlay(emblem(k,t),355,129,ease(t/.56))
 for j,(s,x,y) in enumerate(imgs):
  q=ease((t-.26-.54*j)/1.32);r=1-q;sign=1 if j%2 else -1
  if q==0:continue
  if r>0:
   if k in ('E1','M3'):
    for a in range(4):
     off=round((a%2*2-1)*r*(25 if k=='E1' else 48))
     overlay(s.crop((0,a*20,s.width,a*20+20)),x+off,y+a*20,q)
    continue
   if k in ('E2','L2','L3','P1'):
    for a in (1,2,3):overlay(s,x+round(a*12*sign*r),y+round(5*a*r),.41*q*(1-q)*3)
   if k in ('E3','V2','M2','P2','O3'):
    w=s.width;xx=np.arange(w)
    dist=abs(xx-w/2)*2 if k in ('E3','O3') else (w-xx if k in ('M2','P2') else xx)
    v=np.clip((q*(w+120)-dist)/120,0,1)
    s=Image.fromarray((np.array(s)*v).astype('uint8'));q=q**.4
   if k in ('O1','P2','L3'):s=s.filter(ImageFilter.GaussianBlur(r*4))
   if k in ('V3','G2','O2','G3'):
    w=round(s.width*(1+r*({'G2':.18,'G3':-.24,'V3':-.10,'O2':.12}[k])))
    x+=(s.width-w)//2;s=s.resize((w,80))
   if k in ('V1','O2','P3','P1','M1','L2','E2'):y+=round(r*{'V1':35,'P3':-39,'P1':sign*20,'O2':sign*15,'M1':sign*14,'L2':-11,'E2':11}[k])
   if k in ('M1','P1','L2','G1'):x+=round(r*{'M1':sign*77,'P1':sin(t*3+j)*30,'L2':43,'G1':sin(t*25)*9}[k])
   if k=='L1':q=min(1,round(q*5)/5)
  overlay(s,x,y,q*(.90 if j==len(imgs)-1 else 1))
 fade=ease(min(t/.38,(D-t)/.66))
 if fade<1:im=im.point([round(j*fade) for j in range(256)])
 im.putpalette(pal)
 return im.convert('RGB')
def run(i):
 cfg=fixed(i)
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x960','-r',str(FPS),'-i','-','-pix_fmt','yuv420p','-c:v','libx264','-crf','17','-threads','1','-filter_threads','1','-preset','veryfast','films/%02d.mp4'%i]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for m in range(N):
  rgb=render(i,cfg,m/FPS)
  if m==100:rgb.save('frames/%02d.png'%i)
  proc.stdin.write(rgb.tobytes())
 proc.stdin.close();assert proc.wait()==0
 print(i,flush=True)
if __name__=='__main__':
 from multiprocessing import Pool
 for sub in ['films','frames']:Path(sub).mkdir(exist_ok=True)
 with Pool(5) as p:p.map(run,range(60),chunksize=1)
 for n,name in enumerate(['Islands','Ruins']):
  Path('films/chapters.txt').write_text(''.join("file '%02d.mp4'\n"%i for i in range(n*30,(n+1)*30)))
  subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','films/chapters.txt','-c','copy','-movflags','+faststart','IWT_0%d_%s_Poems.mp4'%(n+1,name)],check=True)
