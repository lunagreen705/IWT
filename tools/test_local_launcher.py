"""Test the user-facing offline launcher, SDK precedence and dry-run safety."""
import json,os,subprocess,sys,tempfile
from pathlib import Path
from local_launcher import ROOT,SDK_NAME,discover_sdk,diagnostics,workflow_command,open_editor
from unittest.mock import patch
from test_directed_rehearsal import fixture
from studio import command

def main():
    # Real platform wrapper diagnostics; no browser, SDK, package or network needed.
    wrapper=ROOT/('IWT-Editor.cmd' if os.name=='nt' else 'IWT-Editor.sh')
    if os.name=='nt':
        argv=[os.environ.get('ComSpec','cmd.exe'),'/d','/c',str(wrapper),'--diagnostics']
    else:argv=['sh',str(wrapper),'--diagnostics']
    result=subprocess.run(argv,cwd=ROOT.parent,capture_output=True,encoding='utf8',check=True,timeout=20)
    info=json.loads(result.stdout);assert info['editor_available'] and info['node']['ready'] and not info['network_used'] and not info['installs_performed']
    assert not info['sdk']['version_verified'], 'diagnostics must not claim unverified SDK version'
    with patch('local_launcher.webbrowser.open',return_value=True) as opener:
        open_editor(ROOT);opener.assert_called_once_with((ROOT/'editor/workspace.html').as_uri())
    with tempfile.TemporaryDirectory(prefix='iwt-offline-launcher-') as t:
        root=Path(t).resolve();source=root/'source';story=root/'draft.json';fixture(source,story);original=story.read_bytes()
        exe='renpy.exe' if os.name=='nt' else 'renpy.sh'
        sibling=root/SDK_NAME;sibling.mkdir();(sibling/exe).touch()
        explicit=root/'chosen SDK';explicit.mkdir();(explicit/exe).touch()
        assert discover_sdk(source,environ={})==sibling.resolve()
        assert discover_sdk(source,environ={'IWT_RENPY_SDK':str(explicit)})==explicit.resolve()
        assert discover_sdk(source,explicit,{'IWT_RENPY_SDK':str(sibling)})==explicit.resolve()
        assert discover_sdk(source,root/'missing',{}) is None
        assert discover_sdk(source,environ={'IWT_RENPY_SDK':str(root/'missing')}) is None
        assert diagnostics(source,explicit)['sdk']['launcher_present']
        for kwargs in [
            {'output':source/'game/rehearsal'},
            {'output':root/'existing'},
            {'output':root/'preview','preview':True,'package_dir':root/'pack'},
            {'output':root/'audit','audit_only':True,'package_dir':root/'pack'},
            {'output':root/'new','package_dir':root/'new/pack'},
        ]:
            (root/'existing').mkdir(exist_ok=True)
            try:workflow_command(source,story,sdk=explicit,**kwargs)
            except ValueError:pass
            else:raise AssertionError('unsafe output accepted')
        argv=command('workflow_package',story=story,project=root/'new',sdk=explicit,destination=root/'pack',root=source)
        assert '--package-dir' in argv and str(root/'pack') in argv and '--source' in argv
        dry=root/'dry';cmd=[sys.executable,str(ROOT/'tools/local_launcher.py'),'--build',str(story),'--source',str(source),'--output',str(dry),'--audit-only']
        subprocess.run(cmd,check=True,timeout=60);report=json.loads((root/'dry-workflow.json').read_text(encoding='utf8'))
        assert report['steps']['audit']=='passed' and report['steps']['build']=='not-run' and not dry.exists() and not report['formal_release_approved']
        assert story.read_bytes()==original
        failed=subprocess.run(cmd,capture_output=True,timeout=60);assert failed.returncode!=0
        assert not dry.exists() and story.read_bytes()==original
    print('OK offline launcher: native wrapper diagnostics, explicit SDK priority, safety gates, actual audit-only and no overwrite.')
if __name__=='__main__':main()
