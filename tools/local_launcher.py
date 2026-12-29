"""Offline entrypoint for the IWT editor and verified private rehearsal workflow."""
import argparse,importlib.util,json,os,re,shutil,subprocess,sys,webbrowser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SDK_NAME='renpy-8.6.2-sdk'

def present_sdk(path):
    if not path:return None
    root=Path(path).expanduser().resolve()
    exe=root/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    return root if exe.is_file() else None

def discover_sdk(source=ROOT,explicit=None,environ=None):
    """Only explicit, environment, and documented local locations. No scanning/downloading."""
    source=Path(source).resolve();environ=os.environ if environ is None else environ
    if explicit:return present_sdk(explicit)
    if environ.get('IWT_RENPY_SDK'):return present_sdk(environ['IWT_RENPY_SDK'])
    for candidate in (source/SDK_NAME,source/'renpy-sdk',source.parent/SDK_NAME,source.parent/'renpy-sdk'):
        found=present_sdk(candidate)
        if found:return found
    return None

def node_info():
    node=shutil.which('node');node_version=None;node_ok=False
    if node:
        try:
            r=subprocess.run([node,'--version'],capture_output=True,text=True,timeout=5,check=True)
            node_version=r.stdout.strip();m=re.fullmatch(r'v(\d+)\.\d+\.\d+.*',node_version);node_ok=bool(m and int(m[1])>=18)
        except (OSError,subprocess.SubprocessError):pass
    return {'path':node,'version':node_version,'ready':node_ok}

def diagnostics(source=ROOT,sdk=None):
    source=Path(source).resolve();node=node_info();chosen=discover_sdk(source,sdk)
    editor=(source/'editor/workspace.html').is_file()
    python_ok=sys.version_info>=(3,11)
    return {'kind':'iwt-offline-diagnostics','network_used':False,'installs_performed':False,'editor_available':editor,
            'python':{'version':'.'.join(map(str,sys.version_info[:3])),'build_ready':python_ok},
            'node':node,
            'tkinter_available':importlib.util.find_spec('tkinter') is not None,
            'sdk':{'path':str(chosen) if chosen else None,'launcher_present':bool(chosen),'recommended_version':'8.6.2','version_verified':False},
            'build_ready':editor and python_ok and node['ready'] and bool(chosen),
            'notes':['瀏覽器工作台不需 Node、Python 或 SDK。','SDK 診斷只確認啟動檔；實際版本及可用性由作者和 Lint 核對。','不下載、不安裝、不啟動正式遊戲。']}

def workflow_command(source,story,output,sdk=None,preview=False,audit_only=False,package_dir=None):
    source=Path(source).resolve();story=Path(story).expanduser().resolve();output=Path(output).expanduser().resolve()
    if not story.is_file():raise ValueError('請指定既有劇情邏輯 JSON')
    if output.exists() or output.is_relative_to(source) or source.is_relative_to(output):raise ValueError('輸出必須為倉庫外尚不存在的新目錄')
    if not output.parent.is_dir():raise ValueError('輸出上層目錄必須已存在')
    if package_dir:
        package_dir=Path(package_dir).expanduser().resolve()
        if preview or audit_only:raise ValueError('候選試看或僅預檢不可打包')
        if package_dir.exists() or package_dir.is_relative_to(source) or source.is_relative_to(package_dir) or package_dir.is_relative_to(output) or output.is_relative_to(package_dir):raise ValueError('私人包必須另存到倉庫外獨立新目錄')
        if not package_dir.parent.is_dir():raise ValueError('私人包上層目錄必須已存在')
    if sys.version_info<(3,11):raise ValueError('離線建置需要 Python 3.11 或以上')
    if not node_info()['ready']:raise ValueError('離線建置需要 Node.js 18 或以上')
    chosen=discover_sdk(source,sdk)
    if not audit_only and not chosen:raise ValueError('尚未找到 Ren’Py SDK，請用 --sdk 或 IWT_RENPY_SDK 指定')
    argv=[sys.executable,str(ROOT/'tools/rehearsal_workflow.py'),str(story),str(output),'--source',str(source)]
    if chosen:argv+=['--sdk',str(chosen)]
    if preview:argv+=['--preview-assets']
    if audit_only:argv+=['--audit-only']
    if package_dir:argv+=['--package-dir',str(package_dir)]
    return argv

def open_editor(source=ROOT):
    page=Path(source).resolve()/'editor/workspace.html'
    if not page.is_file():raise ValueError('找不到 editor/workspace.html，請解壓完整倉庫')
    if not webbrowser.open(page.as_uri()):print('請以瀏覽器開啟：'+str(page))

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group();mode.add_argument('--diagnostics',action='store_true');mode.add_argument('--editor',action='store_true');mode.add_argument('--studio',action='store_true');mode.add_argument('--build',type=Path,metavar='STORY_JSON')
    p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--output',type=Path);p.add_argument('--sdk',type=Path);p.add_argument('--preview-assets',action='store_true');p.add_argument('--audit-only',action='store_true');p.add_argument('--package-dir',type=Path);a=p.parse_args(argv)
    if a.diagnostics:
        result=diagnostics(a.source,a.sdk);print(json.dumps(result,ensure_ascii=False,indent=2));return 0 if result['editor_available'] else 1
    if a.build:
        if not a.output:p.error('--build 需要 --output 新排演目錄')
        try:cmd=workflow_command(a.source,a.build,a.output,a.sdk,a.preview_assets,a.audit_only,a.package_dir)
        except ValueError as e:p.error(str(e))
        return subprocess.run(cmd,cwd=ROOT).returncode
    if a.output or a.preview_assets or a.audit_only or a.package_dir:p.error('建置選項只能搭配 --build')
    if a.studio:
        if a.source.resolve()!=ROOT:p.error('Studio 必須從目前完整倉庫啟動')
        if not importlib.util.find_spec('tkinter'):
            print('此 Python 缺 Tkinter，改開離線瀏覽器工作台。');open_editor();return 0
        env=dict(os.environ)
        if a.sdk:
            found=discover_sdk(ROOT,a.sdk)
            if not found:p.error('SDK 啟動檔不存在')
            env['IWT_RENPY_SDK']=str(found)
        return subprocess.run([sys.executable,str(ROOT/'tools/studio.py')],cwd=ROOT,env=env).returncode
    open_editor(a.source);return 0

if __name__=='__main__':raise SystemExit(main())
