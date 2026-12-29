"""Check exact legacy particle drawing geometry, tick timing and static cache."""
import ast,math,textwrap
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
code=(ROOT/'tools/directed_runtime.rpy').read_text(encoding='utf8')
block=code.split('init python:\n',1)[1].split('\nscreen ',1)[0]
tree=ast.parse(textwrap.dedent(block));wanted={'iwt_fx_rand','iwt_fx_seeds','iwt_fx_primitives','iwt_fx_tick','iwt_fx_delay','IwtDirectedFx'}
ns={'iwt_fx_math':math}
class Canvas:
    def __init__(self):self.ops=[]
    def line(self,*args):self.ops.append(('line',*args))
    def circle(self,*args):self.ops.append(('circle',*args))
    def rect(self,*args):self.ops.append(('rect',*args))
class Render:
    def __init__(self,*args):self.c=Canvas()
    def canvas(self):return self.c
class Renpy:
    class Displayable:
        def __init__(self,**kwargs):pass
    Render=Render
    delays=[]
    @classmethod
    def redraw(cls,obj,delay):cls.delays.append(delay)
ns.update(renpy=Renpy,iwt_directed_low_motion=lambda:False)
exec(compile(ast.Module(body=[node for node in tree.body if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name in wanted],type_ignores=[]),'fx','exec'),ns)
rand=ns['iwt_fx_rand']
def legacy(mode,count,t):
    rows=[]
    for i in range(count):
        x0,y0,v=rand(i*11+3)*1280,rand(i*11+5)*720,rand(i*11+7)
        if mode=='rain':
            x,y=(x0+t*(24+v*28))%1280,(y0+t*(175+v*120))%720
            rows.append(('line','#a7b9c3',(int(x),int(y)),(int(x-6-v*8),int(y+12+v*16)),1))
        elif mode=='snow':
            x,y=(x0+math.sin(t*.8+v*6)*18)%1280,(y0+t*(22+v*26))%720
            rows.append(('circle','#dfe4e2',(int(x),int(y)),max(1,int(1+v*2))))
        elif mode=='grain':
            tick=int(t*8);x=rand(i*19+tick*953+17)*1280;y=rand(i*19+tick*953+31)*720
            rows.append(('rect','#d8d5c8' if i%2 else '#6c6960',(int(x),int(y),max(1,int(1+v*2)),max(1,int(1+v*2)))))
        elif mode=='anomaly':
            tick=int(t*2);x=rand(i*31+tick*71+9)*1280*.6;y=rand(i*31+tick*71+15)*720
            rows.append(('rect','#9cb4ad',(int(x),int(y),int(60+v*280),max(1,int(1+v*3)))))
    return tuple(rows)
for mode,count in [('rain',90),('snow',55),('grain',220),('anomaly',6)]:
    for t in [0,.001,.12,.125,.499,.5,1,5.3,180.1]:
        assert ns['iwt_fx_primitives'](mode,ns['iwt_fx_seeds'](count),t)==legacy(mode,count,t)
    effect=ns['IwtDirectedFx'](mode,1);Renpy.delays.clear()
    a=effect.render(1280,720,0,0);old=effect.last_ops
    b=effect.render(1280,720,.01,.01)
    if mode in ('grain','anomaly'):
        assert effect.last_ops is old and a.c.ops==b.c.ops
        assert Renpy.delays[0]==(1/8 if mode=='grain' else 1/2)
    else:assert Renpy.delays[0]==1/24
    ns['iwt_directed_low_motion']=lambda:True
    Renpy.delays.clear();a=effect.render(1280,720,3.2,3.2);old=effect.last_ops
    assert tuple(a.c.ops)==legacy(mode,count,0)
    effect.render(1280,720,9,9);assert effect.last_ops is old and not Renpy.delays
    ns['iwt_directed_low_motion']=lambda:False
print('OK exact legacy FX geometry; 24Hz rain/snow, tick-aligned 8Hz grain/2Hz anomaly, static reduced motion and numeric cache.')
