"""Encode B03 at game resolution into a new cache. Run from repo root."""
from pathlib import Path
import json, subprocess, sys, multiprocessing
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'art/b03/poetry'))
import render_b as b

def poem(i):
    info=json.loads((b.root/'chapters.json').read_text())[i//2][('opening','closing')[i%2]]
    assert b.parse(i)[:2]==(info['effect'],info['lines'])
    cfg=b.fixed(i)
    path=Path(sys.argv[1])/'verse'/str(i)
    b.render(i,cfg,154/24).resize((720,720)).save(path.with_suffix('.png'))
    proc=subprocess.Popen(['ffmpeg','-v','error','-nostdin','-f','rawvideo','-pix_fmt','rgb24','-s','720x720','-r','12','-i','-','-an','-pix_fmt','yuv420p','-c:v','libvpx','-deadline','realtime','-cpu-used','6','-threads','1','-filter_threads','1','-b:v','1400k',str(path.with_suffix('.webm'))],stdin=subprocess.PIPE)
    for m in range(120):
        proc.stdin.write(b.render(i,cfg,m/12).resize((720,720)).tobytes())
    proc.stdin.close()
    if proc.wait():raise RuntimeError(i)
    print(i,flush=True)

if __name__=='__main__':
    folder=Path(sys.argv[1]).resolve()
    if folder.is_relative_to(ROOT):raise ValueError('請使用倉庫外的 B03 匯出目錄')
    (folder/'verse').mkdir()
    with multiprocessing.Pool(3) as pool:pool.map(poem,range(60),chunksize=1)
    for n in (15,28,29):
        subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(folder/f'{n}.mp4'),'-c:v','libvpx','-deadline','realtime','-cpu-used','5','-b:v','2400k','-threads','3','-c:a','libvorbis',str(folder/f'{n}.webm')],check=True)
