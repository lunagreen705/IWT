"""Opaque test grayscale mask only; actual Ren'Py ImageDissolve, fallback and reduced mode."""
import argparse,json,os,struct,subprocess,tempfile,zlib
from pathlib import Path
from build_rehearsal import ROOT,build,check_transition_mask
from test_directed_rehearsal import fixture
TEST='''testcase mask_direction:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    assert eval (iwt_directed_last_transition == EXPECTED) timeout 4.0
    run SetField(persistent,"iwt_directed_reduced",True)
    click id "ed_next"
    assert eval (iwt_directed_page == ("start",1) and iwt_directed_last_transition == "reduced") timeout 4.0
'''
def make_mask(path):
    def chunk(name,data):return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
    raw=(b'\0'+b'\xff'*640+b'\0'*640)*720
    path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1280,720,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path);a=p.parse_args();exe=a.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-mask-native-') as tmp:
        root=Path(tmp);source=root/'source';story=root/'story.json';fixture(source,story);mask=source/'game/art/test_mask.png';make_mask(mask);check_transition_mask(mask)
        try:check_transition_mask(source/'game/art/test_sprite.png');raise AssertionError('bad dimensions accepted')
        except ValueError:pass
        csv=source/'docs/assets.csv';csv.write_text(csv.read_text(encoding='utf8')+'test_mask,動效,已完成,引擎,game/art/test_mask.png,1280x720,測試,fixture\n',encoding='utf8')
        data=json.loads(story.read_text(encoding='utf8'));d=data['direction'];d['cues']=[c for c in d['cues'] if c['type']!='transition']
        for index in (0,1):d['cues'].append({'id':'mask_'+str(index),'scene':'start','line':index,'at':0,'anchor':dict(d['script']['scenes'][0]['lines'][index]),'type':'transition','data':{'mode':'mask','maskAsset':'test_mask','duration':300,'ramp':8,'reverse':False}})
        story.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
        env=dict(os.environ)
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for mode,expected in [('approved','mask'),('candidate','dissolve-fallback')]:
            if mode=='candidate':csv.write_text(csv.read_text(encoding='utf8').replace('test_mask,動效,已完成,引擎','test_mask,動效,已完成,待接入'),encoding='utf8')
            out=root/mode;report=build(source,story,out);assert any(x['id']=='test_mask' for x in report['asset_copies'])==(mode=='approved')
            (out/'game/test_mask.rpy').write_text(TEST.replace('EXPECTED',json.dumps(expected)),encoding='utf8');env['RENPY_PATH_TO_SAVES']=str(root/(mode+'-saves'))
            for params in [('lint','--error-code'),('test','mask_direction','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
            assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK native mask: exact grayscale PNG, original ImageDissolve, candidate exclusion/fallback and reduced-motion suppression.')
if __name__=='__main__':main()
