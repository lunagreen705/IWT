"""Build a candidate staging directory outside the repo. No game edits."""
import argparse,hashlib,json,re,shutil,sys,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DRAFT=ROOT/'writing/drafts'
def read(p):return p.read_text(encoding='utf8')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def material(p):
 f=(ROOT/p[1:]) if p.startswith('@') else (HERE/p)
 if not f.resolve().is_relative_to(ROOT):raise ValueError(p)
 return f
def check():
 story=read(DRAFT/'part2-16-30/IWT-A_Reading-01-30.html')
 d=json.loads(re.search(r'id="story".*?>(.*)</script>',story)[1])
 events=d['events']
 meta=json.loads(read(HERE/'cues.json'))
 cues=meta['events']
 assert len(events)==3718 and len(d['options'])==22
 assert hashlib.sha256(json.dumps(events,ensure_ascii=False).encode()).hexdigest()==meta['source_sha256']
 poems=json.loads(read(DRAFT/'chapter-poems/chapters.json'))
 lookup={int(v['event']):v for v in cues}
 assert len(lookup)==len(cues)
 assert all(i in lookup for i,v in enumerate(events) if v[0] in ('poem','s'))
 assert len({v['poem']['effect'] for v in cues if 'poem' in v})==21
 for i,v in lookup.items():
  row=events[i]
  assert row[:3]==[v['kind'],v['anchor'],v['requires']],i
  assert v['chapter']==max(k for k,(_,n) in enumerate(d['chap']) if n<=i)
  if 'poem' in v:
   p=v['poem'];b=poems[v['chapter']-1][p['slot']]
   assert b['id']==p['id'] and b['effect']==row[3]==p['effect'] and b['lines']==row[1].splitlines()
   assert b['after_silent_scene']==(i in (2131,3448,3554))
  for tag in v['requires']:assert tag[0] in 'ABC'[:len(d['options'][tag[1:]][1])]
  for path in v['files']:assert path in meta['assets'],path
 for k in range(1,31):
  group=[v for v in cues if v['chapter']==k]
  assert [v['poem']['slot'] for v in group if 'poem' in v]==['opening','closing']
  for ext in [('.webp','.png'),('.ogg',)]:assert any(p.endswith(ext) for v in group for p in v['files']),k
 for i,c in [(2104,'B9'),(2108,'A5'),(3402,'A28'),(3408,'B28'),(3620,'A29'),(3622,'B29')]:
  assert lookup[i]['requires']==[c]
 for i,p in [(3620,'ribs'),(3622,'flags'),(3481,'vera29'),(3482,'carton'),(3575,'window')]:
  assert 'images/'+p+'.webp' in lookup[i]['files']
 for seq in meta['sequences']:
  assert lookup[seq['end']+1]['poem']['slot']=='closing'
  assert seq['shots'][-1][0]=='black'
  for file,t in seq['shots']+seq['sounds']:
   assert file=='black' or file in meta['assets']
 for file,sha in meta['assets'].items():
  assert digest(material(file))==sha,file
 print('OK',len(cues),'cues / 30 chapters / 60 poems /',len(meta['assets']),'asset hashes')
 return meta
def main():
 a=argparse.ArgumentParser();a.add_argument('--out',type=Path);a.add_argument('--poems',action='store_true')
 args=a.parse_args();m=check()
 if args.out is None:return
 out=args.out.resolve()
 if out.exists() or out.is_relative_to(ROOT):sys.exit('請指定倉庫外尚不存在的資料夾')
 out.mkdir(parents=True)
 for file in m['assets']:
  dest=out/('reference/'+file[1:] if file.startswith('@') else file)
  dest.parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(material(file),dest)
 for row in m['events']:row['files']=[p.replace('@','reference/',1) for p in row['files']]
 m['assets']={p.replace('@','reference/',1):v for p,v in m['assets'].items()}
 (out/'cues.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf8')
 if args.poems:
  subprocess.run([sys.executable,str(HERE/'poetry/render_b.py')],cwd=out,check=True)
  for i in range(60):
   assert (out/f'films/{i:02d}.mp4').is_file() and (out/f'frames/{i:02d}.png').is_file()
if __name__=='__main__':main()
