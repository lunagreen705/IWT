"""Offline launcher command routing and private-package safety checks (no UI or SDK needed)."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
from studio import command

with tempfile.TemporaryDirectory() as d:
    root=Path(d);sdk=root/'sdk';sdk.mkdir();exe=sdk/('renpy.exe' if os.name=='nt' else 'renpy.sh');exe.touch()
    story=root/'story.json';story.write_text('{}');project=root/'rehearsal';(project/'game/editor_media').mkdir(parents=True);media=project/'game/editor_media/test.png';media.write_bytes(b'fixture')
    for name in ['draft.rpy','directed_runtime.rpy','direction_data.rpy','start.rpy','shared_trace_art.rpy','rehearsal_ui.rpy']:(project/'game'/name).touch()
    report={'kind':'IWT isolated rehearsal','package_policy':'private-qa-v1','preview_assets':False,'asset_copies':[{'id':'test','media_path':'editor_media/test.png','preview_only':False,'source_sha256':hashlib.sha256(b'fixture').hexdigest()}]};manifest=project/'rehearsal-report.json';manifest.write_text(json.dumps(report))
    assert command('chapter_review')[-1].endswith('tools/chapter_review_gui.py') or command('chapter_review')[-1].endswith('tools\\chapter_review_gui.py')
    assert command('play',project=project,sdk=sdk)==[str(exe.resolve()),str(project.resolve())]
    assert command('lint',project=project,sdk=sdk)[-2:]==['lint','--error-code']
    assert 'distribute' in command('package',project=project,sdk=sdk,destination=root/'package')
    def reject():
        try:command('package',project=project,sdk=sdk,destination=root/'package');raise AssertionError('Unsafe package accepted')
        except ValueError:pass
    report['preview_assets']=True;manifest.write_text(json.dumps(report));reject();report['preview_assets']=False;manifest.write_text(json.dumps(report));media.write_bytes(b'changed');reject();media.write_bytes(b'fixture');(project/'game/editor_media/unknown.png').touch();reject();(project/'game/editor_media/unknown.png').unlink();(project/'game/extra.rpy').touch();reject();(project/'game/extra.rpy').unlink();report.pop('package_policy');manifest.write_text(json.dumps(report));reject()
    assert 'rehearsal_workflow.py' in command('workflow',story=story,project=root/'fresh',sdk=sdk)[1]
    assert 'test_directed_rehearsal.py' in command('test_direction',sdk=sdk)[1]
print('OK Studio: native play/lint/test command, approved media hash and package policy, reject candidates/extra scripts/unknown assets.')

