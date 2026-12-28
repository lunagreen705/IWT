"""One offline audit -> fresh isolated build -> native Lint -> optional PRIVATE QA ZIP."""
import argparse,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path,PurePosixPath
from zipfile import ZipFile
from build_rehearsal import ROOT,build,confined
from studio import command

def digest(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def audit(source,story,preview=False):
    source=Path(source).resolve();story=Path(story).resolve();catalog=source/'docs/assets.csv'
    raw=subprocess.run(['node',str(ROOT/'tools/audit_story.cjs'),str(story),str(catalog)],check=True,capture_output=True,encoding='utf8',timeout=120)
    report=json.loads(raw.stdout)
    report.update({'kind':'IWT rehearsal workflow','policy':'private-qa-v1','source_story_sha256':digest(story),'source_catalog_sha256':digest(catalog),'preview_assets':preview,'formal_release_approved':False})
    for a in report['referenced']:
        path=confined(source,a['path'])
        a['present']=bool(path);a['sha256']=digest(path) if path else None
        if a['review']=='已完成' and a['use']=='引擎':
            a['disposition']='approved' if path and a['engineReady'] else 'missing-approved'
            if a['disposition']!='approved':report['errors'].append('核准引擎素材缺少檔案：'+a['id'])
        elif a['known']:
            a['disposition']='private-preview' if preview and path else 'excluded-unapproved'
            report['warnings'].append(a['id']+'｜'+a['disposition'])
        else:a['disposition']='unknown'
    report['rehearsal_ready']=not report['errors']
    report['warnings']=list(dict.fromkeys(report['warnings']));report['errors']=list(dict.fromkeys(report['errors']))
    return report

def verify_private_zip(archive,metadata,project=None):
    with ZipFile(archive) as z:
        if z.testzip() is not None:raise ValueError('私人 ZIP 損壞')
        names=[PurePosixPath(i.filename) for i in z.infolist() if not i.is_dir()]
        if any(p.is_absolute() or '..' in p.parts or len(p.parts)<2 for p in names) or len({p.parts[0] for p in names})!=1:raise ValueError('私人 ZIP 路徑不安全')
        files={str(PurePosixPath(*p.parts[1:])) for p in names}
        if len(files)!=len(names):raise ValueError('私人 ZIP 含重複路徑')
        required={'IWTRehearsal.exe','IWTRehearsal.sh'}|{'game/'+name+'.rpyc' for name in ('draft','directed_runtime','direction_data','start','shared_trace_art','rehearsal_ui')}
        media={'game/'+x['media_path'] for x in metadata['asset_copies']}
        if any(x['preview_only'] for x in metadata['asset_copies']):raise ValueError('候選不可打包')
        if not (required|media)<=files:raise ValueError('私人 ZIP 缺檔')
        if {x for x in files if x.startswith('game/editor_media/')}!=media:raise ValueError('私人 ZIP 夾帶未登記素材')
        if any(x.startswith(('art/','docs/','tools/','editor/','writing/','tests/','saves/')) or ('rehearsal-report' in x) for x in files):raise ValueError('私人 ZIP 夾帶開發資料')
        root=names[0].parts[0];hashes={x['media_path']:x['source_sha256'] for x in metadata['asset_copies']}
        for rel,expected in hashes.items():
            if hashlib.sha256(z.read(root+'/game/'+rel)).hexdigest()!=expected:raise ValueError('私人 ZIP 素材雜湊不符')
        font_names={'game/fonts/NotoSansMonoCJKtc-Regular.otf','game/fonts/Noto-OFL.txt'}
        present_fonts={x for x in files if x.startswith('game/fonts/')}
        if project is not None:
            expected_fonts={x for x in font_names if (Path(project)/x).is_file()}
            if present_fonts!=expected_fonts:raise ValueError('私人 ZIP 字型或授權檔不一致')
            for x in expected_fonts:
                if hashlib.sha256(z.read(root+'/'+x)).hexdigest()!=digest(Path(project)/x):raise ValueError('私人 ZIP 字型雜湊不符')
        elif not present_fonts<=font_names:raise ValueError('私人 ZIP 含未知字型')
        if any(x.startswith('game/') and x not in (required|media|font_names|{'game/script_version.txt'}) and not x.startswith('game/cache/') for x in files):raise ValueError('私人 ZIP 夾帶未登記遊戲檔')
    return {'name':archive.name,'bytes':archive.stat().st_size,'sha256':digest(archive)}

def report_write(path,report,initial=False):
    with Path(path).open('x' if initial else 'w',encoding='utf8') as h:json.dump(report,h,ensure_ascii=False,indent=2);h.write('\n')

def run_workflow(source,story,project,sdk=None,preview=False,audit_only=False,package_dir=None,report_path=None):
    source=Path(source).resolve();story=Path(story).resolve();project=Path(project).resolve()
    report_path=Path(report_path).resolve() if report_path else project.with_name(project.name+'-workflow.json')
    if any(report_path.is_relative_to((source/root).resolve()) for root in ('game','art','writing')) or report_path.is_relative_to(project):raise ValueError('報告必須另存於新路徑，不能放入原稿／正式素材或排演專案')
    if report_path.exists():raise FileExistsError('報告已存在，不覆寫')
    if package_dir and audit_only:raise ValueError('僅預檢不會打包')
    if package_dir and preview:raise ValueError('私下候選預覽不能打私人測試包')
    if not audit_only and (not sdk or project.exists()):raise ValueError('建置需 SDK 及尚不存在的新排演資料夾')
    if package_dir and (Path(package_dir).resolve().exists() or Path(package_dir).resolve().is_relative_to(project) or Path(package_dir).resolve().is_relative_to(source/'game') or Path(package_dir).resolve().is_relative_to(source/'art') or Path(package_dir).resolve().is_relative_to(source/'writing')):raise ValueError('私人包必須輸出到新且獨立的目錄')
    # Explicitly supplied SDK must be valid even before building.
    if not audit_only:
        sdk=Path(sdk).resolve();exe=sdk/('renpy.exe' if os.name=='nt' else 'renpy.sh')
        if not exe.is_file():raise ValueError('找不到 Ren’Py SDK 啟動檔')
    report=audit(source,story,preview);report['steps']={'audit':'passed' if report['rehearsal_ready'] else 'blocked','build':'not-run','lint':'not-run','package':'not-run'}
    report_path.parent.mkdir(parents=True,exist_ok=True);report_write(report_path,report,True)
    print('IWT preflight report:',report_path,flush=True)
    if not report['rehearsal_ready'] or audit_only:return report
    try:
        report['steps']['build']='running';report_write(report_path,report)
        metadata=build(source,story,project,preview)
        if metadata['story_sha256']!=report['source_story_sha256'] or digest(source/'docs/assets.csv')!=report['source_catalog_sha256']:raise ValueError('預檢後原稿或素材清單已改變，請重新建置')
        copied={x['id']:x for x in metadata['asset_copies']}
        for item in report['referenced']:
            if item['disposition']=='approved' and item['id'] not in copied:raise ValueError('核准素材未能建置：'+item['id'])
            if item['id'] in copied and item['sha256']!=copied[item['id']]['source_sha256']:raise ValueError('預檢後素材已改變：'+item['id'])
        report['steps']['build']='passed';report['build_asset_count']=len(metadata['asset_copies']);report['build_warnings']=metadata['warnings']
        report['steps']['lint']='running';report_write(report_path,report)
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(project.parent/(project.name+'-qa-saves')))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        subprocess.run(command('lint',project=project,sdk=sdk),cwd=project.parent,env=env,timeout=180,check=True)
        report['steps']['lint']='passed';report_write(report_path,report)
        if package_dir:
            report['steps']['package']='running';report_write(report_path,report)
            output=Path(package_dir).resolve();subprocess.run(command('package',project=project,sdk=sdk,destination=output,root=source),cwd=project.parent,env=env,timeout=300,check=True)
            archives=list(output.glob('*-pc.zip'))
            if len(archives)!=1:raise ValueError('沒有唯一私人 PC ZIP')
            report['package']=verify_private_zip(archives[0],metadata,project);report['steps']['package']='passed'
        report_write(report_path,report);return report
    except Exception as e:
        for key,value in list(report['steps'].items()):
            if value=='running':report['steps'][key]='failed'
        report['failure']=str(e);report_write(report_path,report);raise

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('story',type=Path);p.add_argument('project',type=Path);p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--sdk',type=Path);p.add_argument('--preview-assets',action='store_true');p.add_argument('--audit-only',action='store_true');p.add_argument('--package-dir',type=Path);p.add_argument('--report',type=Path);a=p.parse_args()
    report=run_workflow(a.source,a.story,a.project,a.sdk,a.preview_assets,a.audit_only,a.package_dir,a.report)
    print(json.dumps({'ready':report['rehearsal_ready'],'errors':report['errors'],'warnings':report['warnings'],'steps':report['steps'],'formal_release_approved':False},ensure_ascii=False,indent=2))
    if not report['rehearsal_ready']:sys.exit(1)
if __name__=='__main__':main()
