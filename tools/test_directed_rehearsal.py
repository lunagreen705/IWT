"""B21 isolated audiovisual project, native SDK tests, alpha and review boundaries."""
import argparse
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import wave
import zlib
from build_rehearsal import alpha_bounds, build

ROOT=Path(__file__).resolve().parents[1]


def png(path, opaque=False, color=(100,135,160)):
    path.parent.mkdir(parents=True,exist_ok=True)
    w,h=10,12
    def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    pixels=b''.join(b'\0'+b''.join(bytes((*color,255 if opaque or (3<=x<7 and 2<=y<10) else 0)) for x in range(w)) for y in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(pixels))+chunk(b'IEND',b''))


def fixture(source, story):
    (source/'docs').mkdir(parents=True);(source/'game').mkdir()
    shutil.copyfile(ROOT/'game/trace_art.rpy',source/'game/trace_art.rpy')
    png(source/'game/art/test_bg.png',True);png(source/'game/art/test_sprite.png');png(source/'game/art/test_blink.png',color=(170,100,120));png(source/'art/candidate.png')
    wav=source/'game/audio/silence.wav';wav.parent.mkdir()
    # Silent technical test media only, never a musical work or production sound.
    with wave.open(str(wav),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(8000);f.writeframes(b'\0'*16000)
    wav2=source/'game/audio/loop.wav';shutil.copyfile(wav,wav2)
    rows=['id,類別,審核,使用,路徑,規格,場景或事件,備註', 'bg_sample,背景,已完成,引擎,game/art/test_bg.png,10x12,測試,fixture', 'spr_sample,立繪,已完成,引擎,game/art/test_sprite.png,10x12 透明 PNG,測試,fixture','spr_blink,立繪,已完成,引擎,game/art/test_blink.png,10x12 透明 PNG,測試,fixture','spr_candidate,立繪,已完成,待接入,art/candidate.png,10x12 透明 PNG,測試,fixture','sfx_sample,音效,已完成,引擎,game/audio/silence.wav,PCM,測試,fixture','amb_sample,環境音,已完成,引擎,game/audio/loop.wav,PCM,測試,fixture']
    (source/'docs/assets.csv').write_text('\n'.join(rows)+'\n',encoding='utf8')
    with tempfile.TemporaryDirectory() as temp:subprocess.run(['node',str(ROOT/'tools/test_story_editor.cjs'),'--fixture',str(Path(temp)/'draft.rpy'),str(story)],check=True)
    p=json.loads(story.read_text(encoding='utf8'));d=p['direction'];d['compositions']=[{'id':'test_comp','layout':{'schema':1,'title':'測試','background':'bg_sample','dialogueGuide':True,'slots':[{'asset':a,'x':x,'feet':700,'height':440,'offsetX':0,'offsetY':0,**({'crop':{'x':2,'y':1,'w':6,'h':10},'character':'nora','variant':'expressions_test','portrait':{'asset':'spr_sample','crop':{'x':3,'y':2,'w':4,'h':4}},'blink':{'asset':'spr_blink','crop':{'x':2,'y':1,'w':6,'h':10},'interval':1000,'duration':180}} if a=='spr_sample' else {})} for a,x in [('spr_sample',450),('spr_candidate',900)]]}}]
    def cue(id,scene,index,at,kind,data):
        line=next(s for s in d['script']['scenes'] if s['id']==scene)['lines'][index]
        d['cues'].append({'id':id,'scene':scene,'line':index,'anchor':line,'at':at,'type':kind,'data':data})
    cue('cue_comp','start',0,0,'composition',{'composition':'test_comp','opacity':.8})
    cue('cue_loop','start',0,0,'audio',{'channel':'ambience','action':'play','asset':'amb_sample','loop':True,'volume':.3,'fadeIn':100,'fadeOut':80})
    cue('cue_vol','start',0,210,'audio',{'channel':'ambience','action':'volume','asset':'','loop':False,'volume':.6,'ramp':100})
    cue('cue_fade','start',0,0,'transition',{'duration':40,'mode':'fade_black'})
    cue('cue_rain','start',0,0,'effect',{'mode':'rain','intensity':.4})
    cue('cue_light_scene','start',0,0,'lighting',{'target':'scene','actor':'','color':'#223344','opacity':.12,'blur':2})
    cue('cue_light_actor','start',0,0,'lighting',{'target':'actor','actor':'nora','color':'#ffcc99','opacity':.3,'blur':0})
    cue('cue_motion','start',0,500,'motion',{'actor':'nora','dx':40,'dy':-15,'scale':1.1,'opacity':.9,'duration':120,'breath':True})
    cue('cue_shake','start',0,300,'shake',{'amplitude':8,'duration':150})
    cue('cue_camera','start',0,100,'camera',{'x':640,'y':360,'zoom':1.1,'duration':120})
    cue('cue_sfx0','start',0,150,'audio',{'channel':'sfx','action':'play','asset':'sfx_sample','loop':False,'volume':.5})
    cue('cue_wipe','start',1,0,'transition',{'duration':50,'mode':'wipe_left'})
    cue('cue_sfx1','start',1,5000,'audio',{'channel':'detail','action':'play','asset':'sfx_sample','loop':False,'volume':.5})
    cue('cue_snow','start',1,5000,'effect',{'mode':'snow','intensity':.4})
    cue('cue_camera_late','start',1,5000,'camera',{'x':640,'y':360,'zoom':1.2,'duration':200})
    cue('cue_fx_stop','end',0,0,'effect',{'mode':'off','intensity':0})
    cue('cue_stop','end',0,0,'audio',{'channel':'ambience','action':'stop','asset':'','loop':False,'volume':1,'fadeOut':100})
    story.write_text(json.dumps(p,ensure_ascii=False),encoding='utf8')

TEST='''define config.log = "directed-events.log"

testcase directed_route:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    assert eval (iwt_directed_page == ("start", 0) and iwt_directed_comp == "test_comp")
    assert eval (iwt_directed_loops["ambience"]["asset"] == "amb_sample")
    assert eval (iwt_directed_effect["mode"] == "rain" and renpy.showing("iwt_directed_fx"))
    keysym "K_F3"
    assert screen "iwt_directed_debug" timeout 4.0
    click id "ed_debug_close"
    assert not screen "iwt_directed_debug" timeout 4.0
    assert eval ("cue_sfx0" in iwt_directed_fired) timeout 4.0
    assert eval (iwt_directed_camera == (640, 360, 1.1))
    assert eval ("cue_shake" in iwt_directed_fired) timeout 4.0
    assert eval ("cue_motion" in iwt_directed_fired and iwt_directed_motions["nora"]["dx"] == 40) timeout 4.0
    assert eval (iwt_directed_loops["ambience"]["volume"] == .6 and "cue_vol" in iwt_directed_fired)
    assert eval (iwt_directed_scene_light["blur"] == 2 and iwt_directed_actor_lights["nora"]["color"] == "#ffcc99")
    assert eval (iwt_directed_portrait("nora") is not None and iwt_directed_compositions["test_comp"]["slots"][0][5] == (2,1,6,10))
    assert eval (iwt_directed_compositions["test_comp"]["slots"][0][9] == ("spr_blink",(2,1,6,10),1000,180))
    assert eval (iwt_directed_blink_frame(.9,0,"open","closed",1000,180)[0] == "closed")
    assert eval (iwt_directed_log.count(("cue_sfx0", "one-shot")) == 1)
    click id "ed_save"
    assert eval FileLoadable(1) timeout 4.0
    click id "ed_next"
    assert eval (iwt_directed_page == ("start", 1)) timeout 4.0
    click id "ed_next"
    assert screen "choice" timeout 4.0
    assert eval (("cue_sfx1", "silent-or-suppressed") in iwt_directed_log)
    assert eval (iwt_directed_camera == (640, 360, 1.2) and iwt_directed_effect["mode"] == "snow")
    click "Wait one minute"
    assert eval (iwt_logic_flags["insight"] == 2 and iwt_logic_traces == ("vera", "mila"))
    assert eval (not iwt_directed_loops and iwt_directed_effect["mode"] == "off" and not renpy.showing("iwt_directed_fx"))
    keysym "rollback"
    assert screen "choice" timeout 4.0
    assert eval (iwt_logic_flags["insight"] == 0 and iwt_logic_traces == ("vera",))
    click "Wait one minute"
    click id "ed_load"
    assert eval (iwt_directed_page == ("start", 0) and iwt_directed_restored) timeout 4.0
    assert eval (iwt_directed_loops["ambience"]["asset"] == "amb_sample")
    assert eval (iwt_directed_log.count(("cue_sfx0", "one-shot")) <= 1 and "cue_sfx0" in iwt_directed_fired)

testcase directed_reopen:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    assert eval FileLoadable(1) timeout 4.0
    click id "ed_load"
    assert eval (iwt_directed_page == ("start", 0) and iwt_directed_restored) timeout 4.0
    assert eval (iwt_directed_camera == (640, 360, 1.1) and "ambience" in iwt_directed_loops and iwt_directed_effect["mode"] == "rain")
    assert eval (iwt_directed_log.count(("cue_sfx0", "one-shot")) <= 1 and "cue_sfx0" in iwt_directed_fired)
'''


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('sdk',nargs='?',type=Path,help='Optional Ren’Py SDK to run native Lint and tests');args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='iwt-directed-test-') as temp:
        root=Path(temp);source=root/'source';story=root/'logic.json';fixture(source,story)
        m=alpha_bounds(source/'game/art/test_sprite.png');assert m==dict(w=10,h=12,left=3,top=2,right=7,bottom=10,anchorX=5,anchorY=10); assert alpha_bounds(source/'game/art/test_sprite.png',crop={'x':2,'y':1,'w':6,'h':10})==dict(w=6,h=10,left=1,top=1,right=5,bottom=9,anchorX=3,anchorY=9)
        out=root/'rehearsal';report=build(source,story,out);assert len(report['asset_copies'])==5 and all(not r['preview_only'] for r in report['asset_copies']);assert any('spr_candidate' in w for w in report['warnings']);assert not (out/'game/editor_media/spr_candidate.png').exists();assert (source/'art/candidate.png').exists()
        pre=root/'preview';report=build(source,story,pre,True);assert len(report['asset_copies'])==6 and any(r['preview_only'] for r in report['asset_copies']);assert (pre/'game/editor_media/spr_candidate.png').exists()
        assert 'IWT-Directed-v4-approved-' in (out/'game/start.rpy').read_text(encoding='utf8') and 'IWT-Directed-v4-preview-' in (pre/'game/start.rpy').read_text(encoding='utf8')
        assert (out/'game/rehearsal_ui.rpy').is_file() and (pre/'game/rehearsal_ui.rpy').is_file()
        try:build(source,story,out);raise AssertionError('Do not overwrite existing project')
        except FileExistsError:pass
        print('OK directed builder: alpha parity, review boundary, new isolated project, no overwrite.')
        if args.sdk:
            exe=args.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
            (out/'game/test_directed.rpy').write_text(TEST,encoding='utf8')
            env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
            if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
            for params in [('lint','--error-code'),('test','directed_route','--nopersist','--report-detailed'),('test','directed_reopen','--nopersist','--report-detailed')]:
                subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
                if params[0]=='test':
                    log=(out/'log.txt').read_text(encoding='utf8',errors='replace');assert '[rpytest] Status: PASSED' in log
                    if params[1]=='directed_route':
                        events_log=(out/'directed-events.log').read_text(encoding='utf8',errors='replace');assert events_log.count('IWT directed cue cue_sfx0 one-shot')==1, 'one-shot must not replay on loaded page'
            print('OK directed Ren’Py: page timing, persistent state, one-shot guard, native rollback/save/independent load.')

if __name__=='__main__':main()
