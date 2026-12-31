"""Generate an isolated two-part Ren'Py project. Never write to the checkout."""
import hashlib, json, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from build_part1 import quote, menu_parts
from test_engine import stage, resources
from importlib.util import spec_from_file_location, module_from_spec

READ = ROOT/'writing/drafts/part2-16-30/IWT-A_Reading-01-30.html'
PIN = hashlib.sha256
MARKS = {675:('aurelia','attic_tea_response'),1282:('vera','safe_to_speak'),
         1693:('laurent','exchange_choice'),2102:('aurelia','review_vow_button'),
         2105:('aurelia','review_vow_w17')}
GOALS = [7,11,14,18]
STAINS = dict(orange='orange',sage='green',ochre='amber',brick='red',steel='blue')

def load():
    if not __debug__:raise RuntimeError('請啟用 Python 斷言')
    spec=spec_from_file_location('b03',ROOT/'art/b03/build.py')
    b=module_from_spec(spec)
    spec.loader.exec_module(b)
    meta=b.check()
    story=json.loads(re.search(r'id="story".*?>(.*)</script>',READ.read_text(encoding='utf8'))[1])
    assert meta['source_sha256']==SOURCE
    base=json.loads((ROOT/'writing/part1-source.json').read_text(encoding='utf8'))
    pairs=[[p[2] for p in menu_parts(t['text'])] for c in base['chapters']
           for t in c['blocks'] if t['kind']=='menu']
    assert len(pairs)==9
    return story, meta, pairs

def generate(story,meta,pairs):
    events=story['events']
    cues={c['event']:c for c in meta['events']}
    cuts={c['start']:c for c in meta['sequences']}
    pre=(ROOT/'game/part1_reading.rpy').read_text(encoding='utf8')
    pre,sep,_=pre.partition('    jump iwt_p1_prologue_terminal_04b')
    assert sep
    pre=re.sub(r'define iwt_part1_save_revision = ".*?"','define iwt_part1_save_revision = "DUO_HASH"',pre)
    names=sorted({r[1].split('　',1)[0] for r in events if r[0]=='v'})
    out=[f'define duo_actor_{i} = Character({quote(s)}, screen="duo_say")' for i,s in enumerate(names)]
    out+=['define duo_text = Character(None, screen="duo_say")',
          'define duo_doc = Character("系統", screen="duo_say")',
          'define duo_poem = Character(None, screen="duo_verse")',
          pre.replace('第一部試讀／Narrow Islands','雙部排演'), '    $ ni_order = ()',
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
        if i in (119,3714):
            emit('if not renpy.is_skipping():')
            emit('call screen duo_slide('+repr(files[-1] if i==119 else files[0])+', "")',1)
        if i in (1098,1111): emit('call ni_align')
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
    emit('return')
    return '\n'.join(out)+'\n'

def build(media,project):
    if project.exists() or project.resolve().is_relative_to(ROOT):
        raise ValueError('請指定倉庫外的新目錄')
    story,meta,pairs=load()
    script=generate(story,meta,pairs)
    for name in ('reader','interaction'):
        script+='\n'+(HERE/(name+'.rpy')).read_text(encoding='utf8')
    digest=PIN(script.encode()+Path(__file__).read_bytes()+json.dumps(meta).encode())
    for src in sorted((ROOT/'game').glob('*.rpy'))+[HERE/'media.py',ROOT/'art/b03/cuts.py',ROOT/'art/b03/poetry/render_b.py']:
        digest.update(src.read_bytes())
    key=digest.hexdigest()
    stage(project,resources())
    game=project/'game'
    (game/'part1_reading.rpy').write_text(script.replace('DUO_HASH',key),encoding='utf8')
    def replace(file,items):
        p=game/(file+'.rpy')
        s=p.read_text(encoding='utf8')
        for old,new in items:
            assert old in s,old
            s=s.replace(old,new)
        p.write_text(s,encoding='utf8')
    replace('script',[('IWT-Archive-08','IWT-DUO-'+key[:16]),('0.11-study','0.11-DUO30')])
    replace('menu',[('第一部｜NARROW ISLANDS  /  DOS 0.10','Ⅰ ISLANDS     /     Ⅱ RUINS'),
        ('第一部試讀    /    Narrow Islands','連續試讀    /    孤島・廢墟'),('第一部讀檔','兩部連讀存檔'),
        ('DOS 0.10｜私人驗收','30 章排演｜B03')])
    replace('part1_ui',[('controls(choosing=False):','controls(choosing=False, investigation=False):'),
        ('text ("A/B 或1/2 選擇｜M 靜音｜F5/F9"','text ("M 靜音｜F5/F9" if investigation else "選擇回應｜M 靜音｜F5/F9"'),
        ('text "▸ 如果','text "{size=13}▶{/size} 如果'),('第一部正式候選版','兩部排演版'),('第一部','連讀'),
        ('NARROW ISLANDS','ISLANDS + RUINS'),('use iwt_part1_stage_layer(cast, choice_top)','use duo_plate'),
        ('A、B、1、2 或方向鍵','字母、數字或方向鍵'),
        ('    viewport:\n        id "p1_choice_view"','    if len(items) == 3:\n        key "K_3" action items[2].action\n        key "K_c" action items[2].action\n    viewport:\n        id "p1_choice_view"'),
        ('("A  /  " if index == 0 else "B  /  ")','("ABC"[index] + "  /  ")'),
        ('304 if iwt_part1_sheet_pair() else 330','213 if len(items)==3 else 330')])
    paths={f.replace('@','reference/',1):sha for f,sha in meta['assets'].items()}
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
    print('DUO30',key,len(paths),'media')

SOURCE = '1f61820ce7733458508e112069818567d08ce79dca5f4585ff0cc1c071147ff6'
if __name__=='__main__': build(Path(sys.argv[1]),Path(sys.argv[2]))
