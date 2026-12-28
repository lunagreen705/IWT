"""Export the original IwtGlass drawing operations, not new artwork."""
import argparse,ast,builtins,hashlib,itertools,json,math,textwrap
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'editor/glass-geometry.js'
ACTORS=('vera','mila','laurent','gideon','aurelia')
class Recorder:
    def __init__(self):self.ops=[]
    def polygon(self,color,points):self.ops.append(['polygon',color,points])
    def lines(self,color,closed,points,width):self.ops.append(['lines',color,closed,points,width])
    def line(self,color,start,end,width):self.ops.append(['lines',color,False,[start,end],width])
    def rect(self,color,rect,width=0):self.ops.append(['rect',color,rect,width])
    def circle(self,color,center,radius,width=0):self.ops.append(['circle',color,center,radius,width])
class Render:
    def __init__(self,w,h):assert(w,h)==(800,920);self.recorder=Recorder()
    def canvas(self):return self.recorder
class Displayable:pass
def geometry(source):
    raw=source.read_text(encoding='utf8')
    block=raw.split('init python:\n',1)[1].split('\nscreen ',1)[0]
    parsed=ast.parse(textwrap.dedent(block));body=[n for n in parsed.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('iwt_polar','IwtGlass')]
    assert [n.name for n in body]==['iwt_polar','IwtGlass']
    # The selected production geometry uses only math and canvas recording.
    # Do not execute other top-level project code or expose file/network APIs.
    safe={name:getattr(builtins,name) for name in ('__build_class__','super','range','round','int','max','len','enumerate')}
    env={'__builtins__':safe,'__name__':'iwt_geometry','renpy':SimpleNamespace(Displayable=Displayable,Render=Render),'iwt_math':math}
    exec(compile(ast.Module(body=body,type_ignores=[]),'IwtGlass source','exec'),env)
    cls=env['IwtGlass'];ops=lambda trace:cls(trace).render(800,920,0,0).recorder.ops
    groups={a:ops((a,)) for a in ACTORS}
    for n in range(6):
        for combo in itertools.combinations(ACTORS,n):
            assert ops(combo)==sum((groups[a] for a in combo),[])
            assert ops(tuple(reversed(combo)))==ops(combo)
    return {'source_sha256':hashlib.sha256(raw.encode('utf8')).hexdigest(),'width':800,'height':920,'order':ACTORS,'actors':groups}
def render(source):
    data=geometry(source)
    return '/* Generated from game/trace_art.rpy IwtGlass; do not hand edit. */\n(function(root){const geometry='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';if(typeof module==="object"&&module.exports)module.exports=geometry;else root.IWTGlassGeometry=geometry;})(typeof globalThis!=="undefined"?globalThis:this);\n'
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();raw=render(ROOT/'game/trace_art.rpy')
    if a.check:
        if TARGET.read_text(encoding='utf8')!=raw:raise SystemExit('FAIL generated glass geometry stale')
    else:TARGET.write_text(raw,encoding='utf8')
    print('OK glass: exact source drawing operations, all 32 trace combinations independent of acquisition order.')
if __name__=='__main__':main()
