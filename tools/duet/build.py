"""Generate an isolated two-part Ren'Py project. Explicit --refresh-stage updates staged media and script."""
import hashlib, json, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from build_part1 import quote
from test_engine import stage, resources
from importlib.util import spec_from_file_location, module_from_spec

READ = ROOT/'writing/drafts/part2-16-30/IWT-A_Reading-01-30.html'
PIN = hashlib.sha256
MARKS = {675:('aurelia','attic_tea_response'),1282:('vera','safe_to_speak'),
         1693:('laurent','exchange_choice'),2102:('aurelia','review_vow_button'),
         2105:('aurelia','review_vow_w17')}
GOALS = [7,11,14,18]
STAINS = dict(orange='orange',sage='green',ochre='amber',brick='red',steel='blue')

# Released save keys, indexed by the original choice number, never by chapter.
SAVE_FLAGS = [
    ["flag_ch01_tea_bold","flag_ch01_hair_tease"],
    ["flag_ch01_toast_w17","flag_ch01_doubt_w17"],
    ["flag_ch02_bun_vera","flag_ch02_herb_vera"],
    ["flag_w17_align_correct","flag_w17_align_retry"],
    ["flag_ch03_promise_tea","flag_ch03_slow_pace"],
    ["flag_ch04_coffee_gideon","flag_ch04_thanks_gideon"],
    ["flag_ch04_tease_mira","flag_ch04_shield_vera"],
    ["flag_ch05_call_laurent","flag_ch05_keep_bookmark"],
    ["flag_ch06_button_vow","flag_ch06_w17_vow"],
]

def load():
    if not __debug__:raise RuntimeError('請啟用 Python 斷言')
    spec=spec_from_file_location('b03',ROOT/'art/b03/build.py')
    b=module_from_spec(spec)
    spec.loader.exec_module(b)
    meta=b.check()
    story=json.loads(re.search(r'id="story".*?>(.*)</script>',READ.read_text(encoding='utf8'))[1])
    assert meta['source_sha256']==SOURCE
    return story, meta, SAVE_FLAGS

def staging():
    return json.loads((HERE/'staging.json').read_text(encoding='utf8'))

def stage_files():
    # Keep existing catalog and reference entries in place. Only copy new media.
    result = {}
    for src, dest in staging()['paths'].items():
        assert not Path(src).is_absolute() and not Path(dest).is_absolute()
        assert dest.startswith(('duet/stage/', 'duet/reference/', 'art/', 'audio/'))
        assert '..' not in Path(dest).parts and (ROOT/src).resolve().is_relative_to(ROOT)
        if dest.startswith('duet/stage/'):
            assert dest not in result
            result[dest] = src
    return result

def stage_code():
    data = staging()
    path = data['paths']
    shots = [(a,b,kind,path[src]) for a,b,kind,src,_ in data['shots']]
    sounds = {i:(channel,path[src]) for i,channel,src,_ in data['sounds']}
    faces = [(a,b,actor,path[base],path.get(patch),tuple(rect))
             for a,b,actor,base,patch,rect,_ in data['faces']]
    assert len(sounds)==len(data['sounds'])
    lines=[]
    for name,rows in [('shots',shots),('faces',faces)]:
        lines.append('duo_stage_'+name+' = (')
        lines.extend('    '+repr(row)+',' for row in rows)
        lines.append(')')
    lines.append('duo_stage_sounds = {')
    lines.extend(f'    {key!r}: {value!r},' for key,value in sounds.items())
    lines.append('}')
    return '\n    '.join(lines)

def generate(story,meta,pairs):
    sound_events={i for i,_,_,_ in staging()['sounds'] if isinstance(i,int)}
    events=story['events']
    cues={c['event']:c for c in meta['events']}
    cuts={c['start']:c for c in meta['sequences']}
    pre=(HERE/'legacy/part1_reading.txt').read_text(encoding='utf8')
    pre,sep,_=pre.partition('    jump iwt_p1_prologue_terminal_04b')
    assert sep
    pre=re.sub(r'define iwt_part1_save_revision = ".*?"','define iwt_part1_save_revision = "DUO_HASH"',pre)
    pre=pre.replace('renpy.music.stop(channel="music")','duo_score_stop(0.35)')
    names=sorted({r[1].split('　',1)[0] for r in events if r[0]=='v'})
    out=[f'define duo_actor_{i} = Character({quote(s)}, screen="duo_say", ctc=duo_dos_caret)' for i,s in enumerate(names)]
    out+=['define duo_text = Character(None, screen="duo_say", ctc=duo_dos_caret, callback=duo_dos_callback)',
          'define duo_doc = Character("系統", screen="duo_say")',
          'define duo_poem = Character(None, screen="duo_verse")',
          pre.replace('第一部試讀／Narrow Islands','序章　04-B'), '    $ ni_order = ()',
          '    $ duo_tags = ()','    $ ni_registered = False']
    def emit(line,extra=0):
        out.append('    '*(1+depth+extra)+line)
    def setvar(k,v):
        emit(f'$ {k} = {v!r}')
    verse=0
    end=-1
    ch=-1
    for i,(kind,text,req,*other) in enumerate(events):
        if i<=end:continue
        depth=0
        if i in GOALS:
            if i==7:
                goals=tuple(events[n][1][2:] for n in GOALS)
                emit('while len(ni_order) < 4:')
                emit(f'call screen ni_goals({goals!r})',1)
                emit('$ ni_order += (_return,)',1)
                emit('$ iwt_part1_audio("sound","sfx_keys",0.0)',1)
                emit(f'call screen ni_erase({goals!r}[ni_order[-1]])',1)
            emit(f'if ni_order[-1] == {GOALS.index(i)}:',1)
            continue
        if 7<i<22:depth=2
        if i and req and not events[i-1][2]:
            emit('$ duo_common = (duo_scape, duo_layer)')
        elif i and not req and events[i-1][2]:
            emit('$ duo_scape, duo_layer = duo_common')
        if req:
            emit('if '+' and '.join(f'{tag!r} in duo_tags' for tag in req)+':')
            depth+=1
        if kind=='c':
            ch+=1
            assert story['chap'][ch]==[text,i]
            out.append(f'label duo_chapter_{ch:02}:')
            setvar('duo_ch',ch)
            title='序章　04-B' if not ch else '第%d章 %s'%(ch,text.split('　',1)[1])
            setvar('iwt_part1_title',title)
            setvar('save_name',('Ⅰ 孤島　' if ch<=15 else 'Ⅱ 廢墟　')+title)
            setvar('duo_scene','')
            emit('$ duo_clear()')
        setvar('duo_event',i)
        if i in cuts:
            out.append(f'label duo_cut_{ch}:')
            seq=cuts[i]
            end=seq['end']
            emit('$ duo_clear()')
            emit('if persistent.iwt_reduced and not renpy.is_skipping():')
            for j,(img,_) in enumerate(seq['shots']):
                subtitle=events[3552][1].split('　',1)[1] if ch==29 and j==3 else ''
                emit(f'call screen duo_slide({img!r}, {subtitle!r})',1)
            emit('else:')
            emit(f'$ duo_cut({ch})',1)
            continue
        if kind=='h':
            emit('$ duo_clear()')
        if i in cues:
            c=cues[i]
            files=[f.replace('@','reference/',1) for f in c['files']]
            emit(f'$ duo_cue({i}, {files!r})')
            if 'trace' in c:
                emit(f'$ iwt_part1_stains += ({STAINS[c["trace"]]!r},)')
        if i in (55,170,182,312):
            # Reuse staged shoe, brass and cup details.
            emit(f'$ duo_accent({i})')
        if i==119:emit('$ duo_play_detail(119)')
        if i in (119,3714):
            emit('if not renpy.is_skipping():')
            caption = c['caption'] if i == 119 else ""
            emit('call screen duo_slide('+repr(files[-1] if i==119 else files[0])+', '+quote(caption)+')',1)
        if i in (1098,1111): emit('call ni_align')
        if i in sound_events and i!=119:
            assert kind in ('d','v','p'),i
            emit(f'$ duo_play_detail({i})')
        if kind=='h':
            setvar('duo_scene',text)
            fields=text.split('｜')
            who='01 埃斯特・魏斯'
            if text.startswith(('章首場','章末場','終幕')):
                who=fields[1] if len(fields)>1 else fields[0]
                if '埃斯特' in who:who='01 埃斯特・魏斯'
                if '無旁白' in text:who='無旁白鏡頭'
            setvar('iwt_part1_view',who)
        elif kind=='poem':
            emit('$ duo_clear()')
            emit('$ renpy.music.stop(channel="sound",fadeout=0.15)')
            setvar('duo_verse_id',verse)
            emit('duo_poem '+quote(text))
            verse+=1
        elif kind=='q':
            chapter,options=story['options'][text]
            assert chapter==ch
            emit('menu (screen="iwt_part1_choices"):')
            for j,opt in enumerate(options):
                tag='ABC'[j]+text
                emit(quote(opt)+':',1)
                emit(f'$ duo_tags += ({tag!r},)',2)
                if int(text)<=9:emit('$ '+pairs[int(text)-1][j]+' = True',2)
        elif kind in ('d','v','p'):
            speaker='duo_doc' if kind=='d' else 'duo_text'
            if kind=='v':
                name,text=text.split('　',1)
                speaker='duo_actor_'+str(names.index(name))
            if i==3:
                text='\n'.join('> '+events[j][1] for j in (3,4,5))
                end=5
            emit(speaker+' '+quote(text))
            if i in MARKS:emit(f'$ iwt_part1_reverse_marks += ({MARKS[i]!r},)')
            if i==338:setvar('iwt_part1_visited_echo',(('aurelia','first_tea_invite'),))
            if i in (337,1136,1819):setvar('duo_tint',None)
        else:assert kind in ('c','s')
    assert verse==60 and ch==30
    emit('$ renpy.music.stop(channel="sound")')
    emit('$ duo_score_stop(0.4)')
    emit('return')
    return '\n'.join(out)+'\n'

def complete_script(script):
    for name in ('reader','interaction','score'):
        script+='\n'+(HERE/(name+'.rpy')).read_text(encoding='utf8')
    revision=(HERE/'save_revision.txt').read_text().strip()
    assert re.fullmatch('[a-f0-9]{64}',revision)
    return script.replace('DUO_HASH',revision).replace('# STAGING_TABLES',stage_code())

def build(media,project):
    if project.exists() or project.resolve().is_relative_to(ROOT):
        raise ValueError('請指定倉庫外的新目錄')
    story,meta,pairs=load()
    if complete_script(generate(story,meta,pairs))!=(ROOT/'game/part1_reading.rpy').read_text(encoding='utf8'):
        raise ValueError('正篇與來源不一致，請先更新劇本並審查存檔相容性')
    stage(project,resources())
    game=project/'game'
    paths={f.replace('@','reference/',1):sha for f,sha in meta['assets'].items()}
    for i in range(1,23): paths[f"ost/{i:02}.ogg"]=None
    for i in range(60):
        for suffix in ('png','webm'): paths[f'verse/{i}.{suffix}']=None
    for n in (15,28,29): paths[f'{n}.webm']=None
    for name,sha in paths.items():
        src=media/name
        assert src.resolve().is_relative_to(media.resolve()) and src.stat().st_size>0
        if sha: assert PIN(src.read_bytes()).hexdigest()==sha,name
        dest=game/'duet'/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,dest)
    for dest,source in stage_files().items():
        target=game/dest
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/source,target)
    print('DUO30',len(paths)+len(stage_files()),'media')

SOURCE = 'b082d6b5f5ea9f65e5574c2d95413478db8baba4e2885420af71eb19aecd2f3f'
def refresh_stage():
    story,meta,pairs=load()
    script=complete_script(generate(story,meta,pairs))
    for dest,src in stage_files().items():
        target=ROOT/'game'/dest
        assert target.resolve().is_relative_to((ROOT/'game/duet/stage').resolve())
        target.parent.mkdir(parents=True,exist_ok=True)
        if not target.is_file() or target.read_bytes()!=(ROOT/src).read_bytes():
            shutil.copyfile(ROOT/src,target)
    (ROOT/'game/part1_reading.rpy').write_text(script,encoding='utf8',newline='\n')

if __name__=='__main__':
    if sys.argv[1:]==['--refresh-stage']:
        refresh_stage()
    else:
        build(Path(sys.argv[1]),Path(sys.argv[2]))
