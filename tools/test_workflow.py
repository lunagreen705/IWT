"""Preflight safety, source checksums, strict ZIP and optional native one-click smoke."""
import argparse,hashlib,json,tempfile,sys,subprocess
from build_rehearsal import ROOT
from pathlib import Path
from zipfile import ZipFile
from rehearsal_workflow import audit,run_workflow,verify_private_zip
from test_directed_rehearsal import fixture
from studio import command
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path,nargs='?');a=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='iwt-workflow-') as tmp:
        root=Path(tmp);source=root/'source';story=root/'story.json';fixture(source,story);original=story.read_bytes()
        r=audit(source,story);assert r['rehearsal_ready'] and not r['formal_release_approved'] and r['route']['visited']==2;assert r['source_story_sha256']==hashlib.sha256(original).hexdigest()
        assert any(x['id']=='spr_candidate' and x['disposition']=='excluded-unapproved' for x in r['referenced'])
        assert any(x['id']=='spr_candidate' and x['disposition']=='private-preview' for x in audit(source,story,True)['referenced'])
        background=source/'game/art/test_bg.png';data=background.read_bytes();background.unlink();bad=audit(source,story);assert not bad['rehearsal_ready'] and any('缺少檔案' in e for e in bad['errors']);background.write_bytes(data)
        draft=json.loads(original);draft['direction']['compositions'][0]['layout']['background']='missing_id';story.write_text(json.dumps(draft));assert not audit(source,story)['rehearsal_ready'];story.write_bytes(original)
        dry=root/'dry';result=run_workflow(source,story,dry,audit_only=True);assert result['steps']['audit']=='passed' and not dry.exists() and (root/'dry-workflow.json').exists()
        try:run_workflow(source,story,dry,audit_only=True);raise AssertionError('report overwritten')
        except FileExistsError:pass
        try:run_workflow(source,story,root/'bad',preview=True,audit_only=True,package_dir=root/'out');raise AssertionError('candidate package accepted')
        except ValueError:pass
        metadata={'asset_copies':[{'media_path':'editor_media/a.png','preview_only':False,'source_sha256':hashlib.sha256(b'png-test').hexdigest()}]}
        good=root/'fixture.zip';required=['IWTRehearsal.exe','IWTRehearsal.sh']+['game/'+x+'.rpyc' for x in ('draft','directed_runtime','direction_data','start','shared_trace_art','rehearsal_ui')]
        def archive(path,extra=None,media=b'png-test'):
            with ZipFile(path,'w') as z:
                for name in required:z.writestr('IWT/'+name,b'test')
                z.writestr('IWT/game/editor_media/a.png',media)
                if extra:z.writestr('IWT/'+extra,b'private')
        archive(good);assert verify_private_zip(good,metadata)['bytes']>0
        for i,(extra,media) in enumerate([('game/extra.rpyc',b'png-test'),('editor/private.txt',b'png-test'),(None,b'changed')]):
            bad=root/f'bad-{i}.zip';archive(bad,extra,media)
            try:verify_private_zip(bad,metadata);raise AssertionError('unsafe package accepted')
            except ValueError:pass
        if a.sdk:
            project=root/'native';subprocess.run([sys.executable,str(ROOT/'tools/local_launcher.py'),'--build',str(story),'--output',str(project),'--source',str(source),'--sdk',str(a.sdk.resolve()),'--package-dir',str(root/'package')],check=True,timeout=600);result=json.loads((root/'native-workflow.json').read_text(encoding='utf8'))
            assert result['steps']=={'audit':'passed','build':'passed','lint':'passed','package':'passed'} and result['package']['bytes']>0 and not result['formal_release_approved']
        assert story.read_bytes()==original
    print('OK workflow: audit, approval/existence/hash checks, route proof, no overwrite, strict ZIP'+(', actual native build and lint/PC package.' if a.sdk else '.'))
if __name__=='__main__':main()
