"""Non-generative review grades for original A01/A02 CG. Use --source with extracted source folders.
The originals are not replaced. Output retains source dimensions; the preview board is just proof.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from scipy.ndimage import gaussian_filter
import argparse, hashlib, json
ROOT=Path(__file__).resolve().parent
# strength of local texture reduction, warm highlight saturation reduction, bright edge reduction.
SETTINGS={
    'cg_laurent':(.24,.10,.08),'cg_gideon':(.28,.14,.10),'cg_stein':(.23,.11,.10),
    'cg_attic_tea':(.26,.12,.09),'cg_lens':(.12,.07,.07),'cg_mila':(.26,.11,.10),
    'cg_window':(.10,0,.0),'cg_vera':(.24,.10,.07),'cg_capsule':(.12,.08,.05),
}
def grade(im,name):
    rgb=np.asarray(im.convert('RGB'),dtype=np.float32)/255
    lum=rgb@np.array([.299,.587,.114],dtype=np.float32)
    grain,sat,high=SETTINGS[name]
    # Reduce photographic microcontrast without flattening the larger illustrated light shapes.
    sm=np.stack([gaussian_filter(rgb[:,:,i],.85) for i in range(3)],-1)
    out=rgb+grain*(sm-rgb)
    # Only softly tame intense warm highlights, not the entire image or the character's hue palette.
    mask=np.clip((lum-.42)/.43,0,1)*np.clip((rgb[:,:,0]-rgb[:,:,2]-.10)/.32,0,1)
    out=out+(lum[:,:,None]-out)*(sat*mask[:,:,None])
    # Tame the bright local glow/rim; preserve silhouettes and the darkest areas.
    local=gaussian_filter(lum,3)
    ridge=np.maximum(lum-local,0)*np.clip((lum-.48)/.42,0,1)
    out-=high*ridge[:,:,None]
    if name=='cg_window': # achromatic by design; no added warmth or chroma.
        out=np.repeat((out@np.array([.299,.587,.114],dtype=np.float32))[:,:,None],3,axis=2)
    return Image.fromarray(np.rint(np.clip(out,0,1)*255).astype('uint8'),'RGB')
def main():
    p=argparse.ArgumentParser();p.add_argument('--source',required=True,type=Path);args=p.parse_args()
    dst=ROOT/'cg';dst.mkdir(exist_ok=True);rows=[]
    board=Image.new('RGB',(960,1050),'#e8dfcc');d=ImageDraw.Draw(board)
    d.text((10,5),'A06  /  CG proof: original (L) vs graded (R)',fill='#302820')
    for i,name in enumerate(SETTINGS):
        candidates=[args.source/'CG'/(name+'.png'),args.source/'first'/'CG'/(name+'.png')]
        path=next(p for p in candidates if p.exists())
        raw=Image.open(path);fixed=grade(raw,name)
        dest=dst/(name+'.webp');fixed.save(dest,quality=92,method=6)
        assert Image.open(dest).size==raw.size
        rows.append(dict(name=name,source=str(path.relative_to(args.source)),sourceSHA256=hashlib.sha256(path.read_bytes()).hexdigest(),file='cg/'+dest.name,size=list(raw.size),status='候選'))
        # Three pairs per row. Two 155px images in each pair.
        x=(i%3)*320;y=28+(i//3)*340
        # Use larger crops of whole image top, then central detail bottom; same crop, no regeneration.
        d.text((x+6,y),name,fill='#302820')
        for j,z in enumerate([raw,fixed]):
            z=z.convert('RGB'); z.thumbnail((155,105));board.paste(z,(x+4+j*158,y+24))
        for j,z in enumerate([raw,fixed]):
            w,h=z.size
            # Enlarged central crop to inspect texture; do not claim it is final CG composition.
            crop=z.crop((int(w*.2),int(h*.04),int(w*.8),int(h*.64))).convert('RGB');crop.thumbnail((155,190))
            board.paste(crop,(x+4+j*158,y+135))
        d.text((x+6,y+255),'Full + detail',fill='#755746')
    board=board.crop((0,0,960,970));board.save(ROOT/'cg-proof.jpg',quality=91,optimize=True)
    (ROOT/'cg.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
