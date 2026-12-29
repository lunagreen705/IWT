"""Verify the exact A05 choices, corrected alpha, parent bounds, and RGBA digests."""
from pathlib import Path
from PIL import Image, ImageChops
import hashlib,json
ROOT=Path(__file__).resolve().parent
def cast(path):
    return json.loads((path/'cast.js').read_text('utf-8').split('=',1)[1].strip().rstrip(';'))
def render(root,rows):
    out={}
    for f in rows:
        if 'file' in f: im=Image.open(root/f['file']).convert('RGBA')
        else:
            im=out[f['parent']].copy()
            x,y,w,h=f['rect']
            piece=Image.open(root/f['patch']).convert('RGBA')
            assert piece.size==(w,h) and 0<=x<=1024-w and 0<=y<=1536-h
            im.paste(piece,(x,y))
        assert im.size==((134,134) if f.get('onlyHead') else (1024,1536))
        assert hashlib.sha256(im.tobytes()).hexdigest()==f['rgba']
        out[f['key']]=im
    return out
def main():
    source=ROOT.parent/'a05';total=0;full=0
    old=cast(source);new=cast(ROOT)
    assert len(old)==len(new)==6
    for a,b in zip(old,new):
        assert a['id']==b['id']
        a_frames={f['key']:f for f in a['frames'] if f['key'].startswith(('A01','A02'))}
        assert set(a_frames)=={f['key'] for f in b['frames']}
        ori=render(source,a['frames']);fixed=render(ROOT,b['frames'])
        for f in b['frames']:
            k=f['key'];o=a_frames[k]
            assert f['originalRGBA']==o['rgba']
            assert f['rgba']!=o['rgba']
            assert ori[k].getchannel('A').tobytes()==fixed[k].getchannel('A').tobytes()
            if f.get('parent'):
                assert f['parent']==o['parent']
                # The grade extends by at most 12 px around the original source patch.
                x,y,w,h=o['rect'];l,t,p,q=f['rect']
                assert l>=max(0,x-12) and t>=max(0,y-12)
                assert l+p<=min(x+w+12,1024) and t+q<=min(y+h+12,1536)
            else: full+=1
            assert (f.get('maxView')=='half')==(a['id']=='aurelia' and k.startswith('A02'))
        total+=len(fixed)
        print(a['id'],len(fixed))
    assert total==70 and full==17
    print('OK',total,'corrected states, 17 bodies, 53 replacement patches; source alpha identical')
if __name__=='__main__':main()
