"""Bounded alpha-plane cache regression, plus optional real-source atlas benchmark."""
import argparse,json,tempfile,time
from pathlib import Path
from build_rehearsal import ROOT,AlphaCache,alpha_bounds
from test_directed_rehearsal import png
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--real-source',type=Path);a=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='iwt-alpha-') as temp:
        path=Path(temp);one=path/'one.png';two=path/'two.png';png(one);png(two,color=(80,90,100));crop={'x':2,'y':1,'w':6,'h':10}
        cache=AlphaCache(max_bytes=120)
        assert cache.bounds(one)==alpha_bounds(one)
        assert cache.bounds(one,crop)==dict(w=6,h=10,left=1,top=1,right=5,bottom=9,anchorX=3,anchorY=9)
        assert cache.decodes==1 and cache.bytes==120
        cache.bounds(two);assert cache.decodes==2 and cache.bytes==120 and len(cache.data)==1
        cache.bounds(one);assert cache.decodes==3
        tiny=AlphaCache(max_bytes=1);assert tiny.bounds(one)==alpha_bounds(one);assert tiny.bytes==0 and not tiny.data
    if a.real_source:
        root=a.real_source;files=sorted((root/'art/design/approved').glob('*-base.png'));atlas=root/'game/art/scarf.png'
        if not files:raise ValueError('Missing approved base sprites')
        workload=[(f,None) for f in files]+([(atlas,dict(x=x,y=0,w=512,h=1024)) for x in (0,512,1024)] if atlas.is_file() else [])
        start=time.perf_counter();expected=[alpha_bounds(f,crop=c) for f,c in workload];uncached=time.perf_counter()-start
        start=time.perf_counter();cache=AlphaCache();actual=[cache.bounds(f,c) for f,c in workload];cached=time.perf_counter()-start
        assert actual==expected and cache.bytes<=cache.max_bytes and cache.decodes==len(set(f for f,c in workload))
        print(json.dumps({'kind':'actual-approved-alpha-benchmark','assets':len(files),'bounds':len(workload),'uncached_seconds':round(uncached,3),'cached_seconds':round(cached,3),'decode_count':cache.decodes,'cache_bytes':cache.bytes}))
    print('OK alpha plane: uncached parity, LRU bounds, atlas crop reuse.')
if __name__=='__main__':main()
