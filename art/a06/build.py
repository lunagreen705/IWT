"""Reproducible A06 correction of approved selections in A05. Pillow, numpy, scipy."""
from pathlib import Path
from PIL import Image, ImageChops
from style import grade
import hashlib, json, concurrent.futures
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'a05'
def read_cast(root):
    return json.loads((root/'cast.js').read_text('utf-8').split('=',1)[1].strip().rstrip(';'))
def sig(im):
    return hashlib.sha256(im.tobytes()).hexdigest()
def open_rgba(path): return Image.open(path).convert('RGBA')
def work(actor):
    id=actor['id']; prev={}; done={}; frames=[]
    for f in actor['frames']:
        k=f['key']
        if not k.startswith(('A01','A02')): continue
        nf={x:v for x,v in f.items() if x not in ('rgba','file','patch','rect','parent')}
        nf['originalRGBA']=f['rgba']
        nf['status']='候選'
        if 'file' in f:
            im=open_rgba(SOURCE/f['file'])
            out=grade(im,id)
            path=Path('sprites')/id/(k.lower()+'.png')
            (ROOT/path).parent.mkdir(parents=True,exist_ok=True)
            out.save(ROOT/path,compress_level=6)
            nf['file']=str(path)
            if 'foot' not in f:
                l,t,r,b=im.getchannel('A').getbbox()
                nf['foot']=[(l+r)//2,b-1]
        else:
            parent=f['parent']; im=prev[parent].copy()
            x,y,w,h=f['rect']; im.paste(open_rgba(SOURCE/f['patch']),(x,y))
            # Local grade with enough support to match the full frame. Limit changes to the
            # grade's finite neighborhood, leaving the corrected parent perfectly stable.
            l,t,r,b=max(0,x-12),max(0,y-12),min(1024,x+w+12),min(1536,y+h+12)
            ll,tt,rr,bb=max(0,l-12),max(0,t-12),min(1024,r+12),min(1536,b+12)
            changed=grade(im.crop((ll,tt,rr,bb)),id).crop((l-ll,t-tt,r-ll,b-tt))
            out=done[parent].copy();out.paste(changed,(l,t))
            loc=ImageChops.difference(done[parent],out).getbbox(alpha_only=False)
            assert loc, (id,k)
            x,y,r,b=loc;path=Path('sprites')/id/(k.lower()+'.png')
            out.crop(loc).save(ROOT/path,compress_level=6)
            nf.update(parent=parent,patch=str(path),rect=[x,y,r-x,b-y])
        assert sig(im)==f['rgba'],(id,k,'source')
        assert im.getchannel('A').tobytes()==out.getchannel('A').tobytes(),(id,k,'alpha')
        nf['rgba']=sig(out)
        if id=='aurelia' and k.startswith('A02'): nf['maxView']='half'
        prev[k]=im;done[k]=out;frames.append(nf)
    print(id,len(frames),flush=True)
    return dict(id=id,name=actor['name'],cm=actor['cm'],frames=frames)
if __name__=='__main__':
    with concurrent.futures.ProcessPoolExecutor(max_workers=3) as pool:
        result=list(pool.map(work,read_cast(SOURCE)))
    (ROOT/'cast.js').write_text('window.A06 = '+json.dumps(result,ensure_ascii=False,indent=1)+';\n','utf-8')
