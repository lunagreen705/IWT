"""Create H.264 layout review films in an exported directory with FFmpeg."""
import json,subprocess,sys
from pathlib import Path
def cut(root,scene,font):
 c=scene['chapter'];args=[];v=[];a=[];duration=0
 for j,(name,t) in enumerate(scene['shots']):
  duration+=t
  args+=(['-loop','1','-framerate','24','-t',str(t),'-i',str(root/name)] if name!='black' else ['-f','lavfi','-i',f'color=black:s=1280x720:r=24:d={t}'])
  inp=f'[{j}:v]'
  if name=='images/turn.webp':
   v.append(inp+'split[body][detail]')
   v.append("[detail]crop=36:36:392:233:exact=1,format=rgba,rotate='PI*min(1,max(0,(t-0.18)/0.98))':c=none,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip(17.5-hypot(X-17.5,Y-17.5),0,1)'[button]")
   v.append('[body][button]overlay=392:233:format=rgb[done]')
   inp='[done]'
  label=''
  if c==29 and j==3:
   label=f",drawtext=fontfile='{font}':text='「學姊，妳看。」':fontsize=38:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=15:x=(w-tw)/2:y=h-105"
  v.append(inp+f'scale=1280:720,setsar=1,format=yuv420p,trim=end_frame={int(24*t)},setpts=N/(24*TB){label}[v{j}]')
 count=len(scene['shots'])
 for j,(n,t) in enumerate(scene['sounds']):
  gain={15:[1.4,.32,.29,.27,1.5,1,1.4,1.25],28:[1,.75,.8,.56,.46,.63],29:[.66,1]}[c][j]
  args+=['-i',str(root/n)]
  a.append(f'[{count+j}:a]volume={gain},adelay={round(t*1000)}:all=1[a{j}]')
 fil=';'.join(v+a+[''.join(f'[v{j}]' for j in range(count))+f'concat=n={count}:v=1:a=0[v]',''.join(f'[a{j}]' for j in range(len(a)))+f'amix=inputs={len(a)}:normalize=0,apad,atrim=end={duration}[a]'])
 subprocess.run(['ffmpeg','-loglevel','error','-y',*args,'-filter_complex_threads','2','-filter_complex',fil,'-map','[v]','-map','[a]','-r','24','-c:v','libx264','-preset','veryfast','-threads','3','-c:a','aac','-movflags','+faststart',str(root/f'{c}.mp4')],check=True)
if __name__=='__main__':
 r=Path(sys.argv[1])
 font=sys.argv[2] if len(sys.argv)>2 else '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc'
 assert Path(font).is_file(),font
 for seq in json.loads((r/'cues.json').read_text(encoding='utf-8'))['sequences']:
  cut(r,seq,font)
