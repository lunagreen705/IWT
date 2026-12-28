"""Actual six approved-source sprites in private native stress scene; no distribution or canon."""
import argparse,csv,json,os,shutil,subprocess,tempfile,time
from pathlib import Path
from build_rehearsal import ROOT,build,confined
ACTORS=('nora','vera','mila','laurent','gideon','aurelia')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path);p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--output',type=Path);a=p.parse_args()
    source=a.source.resolve();sdk=a.sdk.resolve();exe=sdk/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    if not exe.is_file():raise ValueError('Missing Ren’Py SDK')
    if a.output and (a.output.exists() or any(a.output.resolve().is_relative_to(source/folder) for folder in ('game','art','writing'))):raise ValueError('New report path outside author assets required')
    with (source/'docs/assets.csv').open(encoding='utf-8-sig',newline='') as handle:catalog={r['id']:r for r in csv.DictReader(handle)}
    ids=['spr_'+actor+'_01' for actor in ACTORS]
    for id in ids:
        row=catalog.get(id)
        if not row or row['審核']!='已完成' or not confined(source,row['路徑']):raise ValueError('Missing approved base source '+id)
    def available(id):return bool(catalog.get(id) and catalog[id]['審核']=='已完成' and catalog[id]['使用']=='引擎' and confined(source,catalog[id]['路徑']))
    bg='bg_classroom' if available('bg_classroom') else ''
    glass=available('window_card')
    line={'speaker':'nora','text':'Synthetic technical scene. No canon.'}
    layout={'schema':1,'title':'Six-person stress test','background':bg,'dialogueGuide':True,'slots':[{'asset':id,'character':actor,'variant':'base','x':100+i*210,'feet':670,'height':440,'offsetX':0,'offsetY':0} for i,(id,actor) in enumerate(zip(ids,ACTORS))]}
    def cue(id,kind,data):return {'id':id,'scene':'benchmark','line':0,'anchor':line,'at':0,'type':kind,'data':data}
    cues=[cue('scene_comp','composition',{'composition':'all_six','opacity':1}),cue('rain_test','effect',{'mode':'rain','intensity':.45}),cue('light_test','lighting',{'target':'scene','actor':'','color':'#b4c8db','opacity':.15,'blur':2})]
    for actor in ACTORS:cues.append(cue('motion_'+actor,'motion',{'actor':actor,'dx':0,'dy':0,'scale':1,'opacity':1,'duration':0,'breath':True}))
    if glass:cues.append(cue('glass_test','glass',{'show':True,'x':920,'y':25,'scale':.55,'opacity':.8}))
    story={'kind':'iwt-story-logic','schema':1,'flags':[],'lineRules':[],'choiceRules':[],'direction':{'kind':'iwt-direction','schema':1,'script':{'schema':1,'title':'PRIVATE TECHNICAL BENCHMARK','entry':'benchmark','scenes':[{'id':'benchmark','title':'Technical scene','lines':[line],'choices':[],'next':''}]},'compositions':[{'id':'all_six','layout':layout}],'cues':cues}}
    with tempfile.TemporaryDirectory(prefix='iwt-real-profile-') as t:
        root=Path(t);draft=root/'story.json';draft.write_text(json.dumps(story,ensure_ascii=False),encoding='utf8');out=root/'rehearsal'
        start=time.perf_counter();metadata=build(source,draft,out,preview_assets=True);elapsed=time.perf_counter()-start
        actual={r['id']:r for r in metadata['asset_copies']};assert all(id in actual for id in ids)
        shutil.copyfile(ROOT/'tools/profile_rehearsal.rpy',out/'game/performance_probe.rpy')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        subprocess.run([str(exe),str(out)],cwd=root,env=env,check=True,timeout=120)
        result=json.loads((out/'native-profile.json').read_text(encoding='utf8'))
        assert result['active']['callbacks']>=2 and result['reduced']['callbacks']>=2 and result['performance']['callbacks']>=2
        report={'kind':'private-native-stress-profile','not_display_fps':True,'not_release':True,'build_seconds':round(elapsed,3),'six_base_sprites':[{'id':id,'sha256':actual[id]['source_sha256'],'preview_only':actual[id]['preview_only']} for id in ids],'background':bg or None,'original_glass':glass,'effects':'rain, six breathing actors, global color/blur, trace windows if present','copied_asset_count':len(metadata['asset_copies']),'native':result}
        if a.output:
            a.output.parent.mkdir(parents=True,exist_ok=True)
            with a.output.open('x',encoding='utf8') as handle:json.dump(report,handle,ensure_ascii=False,indent=2);handle.write('\n')
        print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
