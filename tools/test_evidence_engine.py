"""Original two technical PNGs, missing-candidate policy, equal-canvas overlay and read-only state."""
import argparse,json,os,shutil,struct,subprocess,tempfile,zlib
from pathlib import Path
from build_rehearsal import ROOT,build
from test_directed_rehearsal import fixture,png
BASE='''testcase evidence_view:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    click id "ed_next"
    click id "ed_next"
    assert screen "choice" timeout 4.0
    click id "ed_evidence_open"
    assert screen "iwt_directed_evidence" timeout 4.0
    assert eval (iwt_logic_flags["insight"] == 0 and iwt_logic_traces == ("vera",))
'''
PAIR='''    assert eval iwt_directed_evidence_aligned(renpy.get_screen("iwt_directed_evidence").scope["paths"])
    click id "ed_evidence_overlay"
    assert eval renpy.get_screen_variable("overlay",screen="iwt_directed_evidence")
    click pos (445,617)
    assert eval (abs(renpy.get_screen_variable("mix",screen="iwt_directed_evidence")-.25)<.1)
    screenshot "overlay"
'''
MISSING='''    assert eval (renpy.get_screen("iwt_directed_evidence").scope["paths"][1] is None)
    assert eval (not iwt_directed_evidence_aligned(renpy.get_screen("iwt_directed_evidence").scope["paths"]))
    assert eval (renpy.get_widget("iwt_directed_evidence","ed_evidence_overlay") is None)
    screenshot "missing"
'''
MISMATCH='''    assert eval all(renpy.get_screen("iwt_directed_evidence").scope["paths"])
    assert eval (not iwt_directed_evidence_aligned(renpy.get_screen("iwt_directed_evidence").scope["paths"]))
    assert eval (renpy.get_widget("iwt_directed_evidence","ed_evidence_overlay") is None)
'''
END='''    click id "ed_evidence_close"
    assert screen "choice" timeout 4.0
    assert eval (iwt_logic_flags["insight"] == 0 and iwt_logic_traces == ("vera",))
    click "Wait one minute"
    assert eval (iwt_logic_flags["insight"] == 2 and iwt_logic_traces == ("vera","mila")) timeout 4.0
    click id "ed_next"
'''
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('sdk',type=Path);a=ap.parse_args();exe=a.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-evidence-native-') as tmp:
        root=Path(tmp);source=root/'source';story=root/'story.json';fixture(source,story)
        png(source/'game/art/old.png',True,(100,130,160));png(source/'art/new.png',True,(170,100,120))
        catalog=source/'docs/assets.csv';catalog.write_text(catalog.read_text(encoding='utf8')+'sheet_old,道具,已完成,引擎,game/art/old.png,10x12,測試,fixture\nsheet_new,道具,已完成,待接入,art/new.png,10x12,測試,fixture\n',encoding='utf8')
        js="""const fs=require('node:fs'),L=require(process.argv[1]);const p=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),r=L.newInteraction(p,'start','investigation');r.evidence=[{asset:'sheet_old',title:'Old record.',note:'Technical note.'},{asset:'sheet_new',title:'New record.',note:'Technical note.'}];p.interactions=[r];fs.writeFileSync(process.argv[2],JSON.stringify(p));"""
        subprocess.run(['node','-e',js,str(ROOT/'editor/story-core.js'),str(story)],check=True)
        env=dict(os.environ)
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for mode,preview,test in [('default',False,MISSING),('preview',True,PAIR),('approved',False,PAIR),('mismatch',False,MISMATCH)]:
            if mode=='approved':
                shutil.copyfile(source/'art/new.png',source/'game/art/new.png')
                catalog.write_text(catalog.read_text(encoding='utf8').replace('sheet_new,道具,已完成,待接入,art/new.png','sheet_new,道具,已完成,引擎,game/art/new.png'),encoding='utf8')
            if mode=='mismatch':
                w,h=11,12
                def chunk(name,data):return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
                raw=b''.join(b'\0'+bytes((170,100,120,255))*w for _ in range(h))
                (source/'game/art/new.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
            out=root/mode;report=build(source,story,out,preview);assert any(x['id']=='sheet_old' and not x['preview_only'] for x in report['asset_copies']);assert any(x['id']=='sheet_new' and x['preview_only'] for x in report['asset_copies'])==preview;assert any(x['id']=='sheet_new' for x in report['asset_copies'])==(mode!='default')
            (out/'game/test_evidence.rpy').write_text(BASE+test+END,encoding='utf8');env['RENPY_PATH_TO_SAVES']=str(root/(mode+'-saves'))
            for params in [('lint','--error-code'),('test','evidence_view','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
            assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK native evidence: default missing candidate, private and approved same-canvas overlay, mismatched-canvas rejection, no state mutation until original branch.')
if __name__=='__main__':main()
