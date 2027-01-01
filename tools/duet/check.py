"""Check compiled dialogue, predicates, export hashes and the clean distribution."""
from pathlib import Path
import re, sys, hashlib, zipfile, subprocess
from build import staging, stage_files, load,complete_script,generate,quote,ROOT,GOALS,resources
from test_engine import MODULES
from timing import packets

# The archived script is a compatibility fixture only, never a build input.
import json
from build_part1 import menu_parts

story,meta,pairs=load()
legacy = json.loads((ROOT / 'writing/part1-source.json').read_text(encoding='utf8'))
legacy_flags = [[option[2] for option in menu_parts(block['text'])]
                for chapter in legacy['chapters'] for block in chapter['blocks']
                if block['kind'] == 'menu']
assert legacy_flags == pairs, '歷史旗標變更，需先提供存檔遷移對照'
script=generate(story,meta,pairs)
assert (ROOT/'game/part1_reading.rpy').read_text(encoding='utf8')==complete_script(script), '劇本與來源不一致'
media_root=ROOT/'game/duet'
used = {path for event in meta['events'] for path in event['files']}
for sequence in meta['sequences']:
    used.update(path for path, _ in sequence['shots'] + sequence['sounds'] if path != 'black')
assert used == set(meta['assets']), ('unused', set(meta['assets']) - used, 'missing', used - set(meta['assets']))

def check_media(root):
    originals = {path.replace('@', 'reference/', 1): sha for path, sha in meta['assets'].items()}
    generated = {f'verse/{i}.{ext}' for i in range(60) for ext in ('webm', 'png')}
    generated.update(('15.webm', '28.webm', '29.webm'))
    staged = {dest[5:]: ROOT/src for dest,src in stage_files().items()}
    ost = {f'ost/{i:02}.ogg' for i in range(1,23)}
    for name in ost:
        assert (root/name).read_bytes().startswith(b'OggS'),name
        assert (root/name).read_bytes() == (media_root/name).read_bytes(), name
    expected = set(originals) | generated | set(staged) | ost
    for path,source in staged.items():
        assert source.stat().st_size and (root/path).read_bytes()==source.read_bytes(), path
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    assert len(expected) == 314 + len(staged) + 22, len(expected)
    assert actual == expected, (root, 'missing', sorted(expected - actual), 'extra', sorted(actual - expected))
    for path, sha in originals.items():
        assert hashlib.sha256((root / path).read_bytes()).hexdigest() == sha, path
    for path in generated:
        assert (root / path).stat().st_size > 0, path
    return actual

check_media(media_root)

def check_staging():
    index = staging()
    paths = index['paths']
    assert len(set(paths.values()))==len(paths)
    for src, dest in paths.items():
        assert (ROOT/src).read_bytes()==(ROOT/'game'/dest).read_bytes(), dest
    linked=set()
    occupied=set()
    for a,b,kind,src,_ in index['shots']:
        assert kind in ('room','actor','cg','prop')
        assert 0<=a<=b<len(story['events'])
        assert any(row[0] in ('p','v','d') for row in story['events'][a:b+1])
        assert not occupied.intersection(range(a,b+1)), src
        occupied.update(range(a,b+1))
        linked.add(src)
    faces=set()
    for a,b,actor,base,patch,rect,_ in index['faces']:
        assert 0<=a<=b<len(story['events']) and '/'+actor+'/' in base
        for event in range(a,b+1):
            assert (actor,event) not in faces
            faces.add((actor,event))
        linked.add(base)
        if patch:
            assert Path(base).parent==Path(patch).parent
            x,y,w,h=rect
            assert 0<=x<x+w<=1024 and 0<=y<y+h<=1536
            linked.add(patch)
    for event,channel,src,_ in index['sounds']:
        linked.add(src)
        assert channel in ('iwt_detail','duo_room_detail') and src.endswith('.ogg')
        if isinstance(event,int):
            assert script.count(f'$ duo_play_detail({event})')==1,event
        else:
            assert f'Function(duo_play_detail, "{event}"' in complete_script(script)
    assert linked==set(paths)
    for event in (1098,1111):
        assert f'call ni_align\n        $ duo_play_detail({event})' in script
    reader=complete_script(script)
    for key in ('glance','close','probe','pause'):
        assert f'return "{key}"' in reader
    for src,dest in paths.items():
        assert repr(dest) in reader, src
check_staging()
rows=story['events']
# Check full option IDs and conflicting conditions, including cross-part calls.
available = set()
for index, (kind, key, requirements, *_) in enumerate(rows):
    assert set(requirements) <= available, (index, requirements)
    assert len({tag[1:] for tag in requirements}) == len(requirements), (index, requirements)
    if kind == 'q':
        options = story['options'][key][1]
        assert 2 <= len(options) <= 3
        available.update(prefix + key for prefix in 'ABC'[:len(options)])
assert len(available) == 45
assert len(rows) == 3718 and sum(bool(row[2]) for row in rows) == 483
assert len({flag for pair in pairs for flag in pair}) == 18
parts=re.split(r'(?m)^ +\$ duo_event = (\d+)\n',script)
blocks=dict(zip(map(int,parts[1::2]),parts[2::2]))
assert len(blocks)==len(parts)//2
speakers=dict(re.findall(r'^define (duo_actor_\d+) = Character\("([^"]+)"',script,re.M))
seen=set()
texts=0
for i,(kind,t,req,*_) in enumerate(rows):
    if i in GOALS:
        assert t[2:] in blocks[6]
        continue
    if i in (3,4,5):
        assert '> '+t in blocks[3]
        continue
    if i==3552:
        assert t.split('　')[1] in blocks[3549]
        assert t.split('　')[1] in (ROOT/'art/b03/cuts.py').read_text()
        continue
    if req:
        assert all(x[1:] in seen for x in req)
        assert "if "+' and '.join(f'{x!r} in duo_tags' for x in req)+f':\n        $ duo_event = {i}\n' in script
    if kind=='q':
        assert t not in seen
        seen.add(t)
        for j,option in enumerate(story['options'][t][1]):
            assert quote(option)+':\n            $ duo_tags += ('+repr('ABC'[j]+t)+',)' in blocks[i]
            if int(t)<=9: assert '$ '+pairs[int(t)-1][j]+' = True' in blocks[i]
    elif kind in ('v','p','poem','d'):
        actor,raw=re.search(r'^ +(duo_actor_\d+|duo_text|duo_doc|duo_poem) (".*")$',blocks[i],re.M).groups()
        if kind=='v':
            name,t=t.split('　',1)
            assert speakers[actor]==name
        assert quote(t)==raw,i
        texts+=1
assert len(seen)==22 and script.count('menu (screen=')==22
assert script.count('duo_poem "')==60
assert [int(n) for n in re.findall(r'\$ duo_event = (\d+)\n[^\n]*\n +\$ iwt_part1_stains \+=',script)]==[1144,1326,1423,1541,1663]
# Preserve the director-approved event mapping when the author edits a source.
for i, t in {34:'錯誤代碼 09',64:'但我卻如此欣喜。',94:'好奇。',95:'好奇好奇好奇。',337:'「怎麼樣，檔案科的小姐？」',338:'「要不要上樓陪我喝杯違禁紅茶，順便看看那個罐子裡裝了什麼？」',1136:'「所以有時候，我甚至會偷偷希望這扇 W-17 不要太早被我們找到呢。」',1819:'「勞史坦因學妹費心了。我那裡隨時煮著熱茶，一點也不冷。」',177:'她鬆開了手。',1936:'等她剪好，我還在跟那條魚過不去。',1941:'回去的車上，她拿手摸了好幾次露在外面的後頸。'}.items():
    assert quote(t) in blocks[i], (i, 'presentation anchor changed; re-review')
for i,f in {2:'sound/cue2.ogg',33:'sound/cue33.ogg',54:'sound/cue54.ogg',105:'sound/cue105.ogg',129:'sound/cue129.ogg',161:'sound/cue161.ogg',167:'reference/art/a11/game/art/cg/cg_ch01_aurelia_catch.png',220:'images/aurelia_loose.webp',1934:'images/nape.webp',1941:'images/vera_short.webp',1942:'images/gate.webp'}.items():
    assert repr(f) in blocks[i] and (media_root/f).is_file(), (i,f)
for f in ('images/barber.webp','images/greenhouse.webp'):
    assert (media_root/f).is_file(),f
reader=(ROOT/'tools/duet/reader.rpy').read_text(encoding='utf8')
for widget in ('duo_dos_frame','duo_dos_inner_frame','duo_dos_prompt','duo_art_return'):
    assert f'id "{widget}"' in reader, widget
print(texts,'individual speech/text/poem blocks + 3 merged prompt lines + 4 goals + single shot subtitle verified')
print(len(seen),'choices,',sum(len(x[1]) for x in story['options'].values()),'options,',sum(bool(x[2]) for x in rows),'conditional events checked')
if len(sys.argv)==1:sys.exit()
stage=Path(sys.argv[1])
archive=Path(sys.argv[2])
duet=stage/'game/duet'
files = {'game/duet/' + path for path in check_media(duet)}
for p in duet.rglob('*.webm'):
    seconds=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)]))
    expected=10 if p.parent.name=='verse' else {15:23,28:22,29:19}[int(p.stem)]
    assert abs(expected-seconds)<0.1,(p,seconds)
    if p.parent == duet:
        for kind, stream in packets(p).items():
            assert all(a[0] < b[0] for a,b in zip(stream,stream[1:])), (p,kind)
print('63 webm durations, 3 audio/video timelines verified, 191 originals match B03')
media=resources()|files
required=media|{'game/'+n+'.rpyc' for n in MODULES}|{'IWT.exe','IWT.sh','renpy/LICENSE.txt'}
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    names=set()
    for member in z.namelist():
        path=member.split('/',1)[-1]
        names.add(path)
        if path in media:assert z.read(member)==(stage/path).read_bytes()
        if path.startswith('game/') and not path.endswith('/'):
            assert path in required or path.startswith('game/cache/') or path=='game/script_version.txt',path
        assert not path.startswith(('tools/','art/','docs/','writing/','local/','tests/'))
    assert not required-names,required-names
print(len(media),'assets identical to staging, clean archive',hashlib.sha256(archive.read_bytes()).hexdigest())
