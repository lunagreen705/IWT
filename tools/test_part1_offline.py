"""Offline launcher regression with a clearly fake SDK (no claim of native Ren'Py testing)."""
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import zipfile
import zlib
from part1_offline import ROOT, REPORT_NAME, validate_zip_names, validate_output, digest, stable_play_saves, validate_build_info
from test_engine import MODULES
from build_catalog import ATLAS
from fonts import NAME
from check_assets import FIELDS


def png():
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(b'\0\xff\xff\xff\xff')) + chunk(b'IEND', b''))


def write(root, rel, data):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data.encode('utf-8') if isinstance(data, str) else data)
    return path


def fixture(root):
    # Actual production launcher, asset/catalog and package policies; synthetic source/media, no original story.
    for rel in ['tools/part1_offline.py', 'tools/test_engine.py', 'tools/check_assets.py',
                'tools/build_catalog.py', 'tools/fonts.py', 'tools/local_launcher.py', 'IWT-First-Part.cmd', 'IWT-First-Part.sh']:
        write(root, rel, (ROOT / rel).read_bytes())
    write(root, 'tools/build_opening.py', 'from pathlib import Path\nROOT=Path(__file__).resolve().parents[1]\n')
    write(root, 'tools/check_runtime.py', 'def table(*x): raise AssertionError("unused fixture dependency")\n')
    write(root, 'tools/sheet_fixture.py', 'def sheet_png(*x): raise AssertionError("unused fixture dependency")\n')
    source = {'fixture_only': True}
    write(root, 'writing/part1-source.json', json.dumps(source))
    write(root, 'docs/part1-cues.tsv', 'fixture only\n')
    write(root, 'tools/build_part1.py', 'from pathlib import Path\nassert "fixture_only" in Path("writing/part1-source.json").read_text()\nassert Path("game/part1_reading.rpy").read_text()=="# fixture script\\n"\nprint("Fixture source matches")\n')
    write(root, 'tools/test_part1.py', 'print("Fixture static checks ONLY")\n')
    write(root, 'tools/part1_tests.rpy', '# fixture test file (not actual RenPy)\n')
    write(root, 'tools/part1_performance.py', '# synthetic helper fixture\n')
    write(root, 'tools/part1_performance_tests.rpy', '# synthetic native fixture\n')
    # A mock author importer controls this workflow test; the real author helper has independent tests.
    write(root, 'tools/part1_author.py', '''import json, pathlib, sys, hashlib
assert sys.argv[1]=='revision' and sys.argv[3]=='--output'
raw=json.loads(pathlib.Path(sys.argv[2]).read_text())
assert raw=={'fixture_revision':True}
out=pathlib.Path(sys.argv[4]); (out/'game').mkdir(parents=True)
(out/'game/part1_reading.rpy').write_text('# fixture revision only\\n')
(out/'writing').mkdir(); (out/'docs').mkdir()
(out/'writing/part1-source.json').write_text('{}'); (out/'docs/part1-cues.tsv').write_text('fixture')
files={x:hashlib.sha256((out/x).read_bytes()).hexdigest() for x in ('writing/part1-source.json','game/part1_reading.rpy','docs/part1-cues.tsv')}
(out/'revision-manifest.json').write_text(json.dumps({'kind':'IWT first-part author revision','schema':1,'formal_release_approved':False,'direction_and_menu_spine_unchanged':True,'files':files}))
''')
    for mod in MODULES:
        write(root, 'game/' + mod + '.rpy', '# fixture script\n')
    write(root, 'game/script.rpy', 'define config.name = "Fixture IWT"\ndefine config.version = "fixture-study"\ndefine config.save_directory = "IWT-Archive-08"\n')
    write(root, 'game/fonts/' + NAME, 'synthetic fixture font, not a real font')
    write(root, 'game/fonts/Noto-OFL.txt', 'synthetic test-only license marker')
    write(root, 'vendor/noto/subset.sha256', digest(root / 'game/fonts' / NAME) + '\n')
    rows = []
    for asset in sorted(ATLAS):
        rel = f'game/art/approved/{asset}.png'
        write(root, rel, png())
        rows.append([asset, '背景', '已完成', '引擎', rel, '1x1', 'fixture', ''])
    write(root, 'game/art/backdrops/candidate.png', png())
    rows.append(['bg_04b_room', '背景', '待審', '待接入', 'game/art/backdrops/candidate.png', '1x1', 'fixture', ''])
    with (root / 'docs/assets.csv').open('w', encoding='utf-8', newline='') as fp:
        writer = csv.writer(fp); writer.writerow(FIELDS); writer.writerows(rows)
    env = dict(os.environ, PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1')
    subprocess.run([sys.executable, str(root / 'tools/build_catalog.py')], cwd=root, env=env, check=True, capture_output=True)


FAKE_SDK = '''import os, pathlib, sys, zipfile, json, time
from pathlib import Path
fault=os.environ.get('IWT_FIXTURE_FAULT','')
args=sys.argv[1:]; cwd=Path.cwd(); project=Path(args[0]).resolve()
assert os.environ.get('RENPY_PATH_TO_SAVES'), 'missing isolated saves'
if len(args)>1 and args[1]=='distribute':
    project=Path(args[2]); out=Path(args[args.index('--destination')+1]); out.mkdir()
    assert '--no-update' in args
    assert 'IWT-Narrow-Islands-Private-QA-' in (project/'game/script.rpy').read_text()
    assert not list((project/'game').rglob('candidate.png'))
    assert not (project/'game/part1_tests.rpy').exists()
    assert not (project/'game/part1_performance_tests.rpy').exists()
    root='IWT-fixture/'
    with zipfile.ZipFile(out/'IWT-fixture-pc.zip','w') as z:
        for p in (project/'game').rglob('*'):
            if p.is_file():
                rel=p.relative_to(project).as_posix()
                if p.suffix=='.rpy': z.writestr(root+rel+'c',b'fixture compiled rpyc only')
                else: z.write(p,root+rel)
        z.write(Path(__file__),root+'IWT.sh')
        z.writestr(root+'IWT.exe',b'fake Windows launcher')
        z.write(Path(__file__),root+'lib/py3-linux-x86_64/IWT')
        z.writestr(root+'renpy/LICENSE.txt',b'fixture runtime license')
        metadata={'info':{},'time':time.time(),'name':'Fixture IWT','version':'fixture-study'}
        if fault=='bad-build-info': metadata['info']={'developer':'/private/author path'}
        if fault=='wrong-build-name': metadata['name']='not the staged project'
        z.writestr(root+'game/cache/build_info.json',json.dumps(metadata))
        if fault=='private-cache-json': z.writestr(root+'game/cache/private.JSON','{"private":"not for distribution"}')
        if fault=='extra-candidate': z.writestr(root+'game/art/backdrops/candidate.png',b'candidate')
        if fault=='unsafe': z.writestr(root+'../unsafe.txt',b'unsafe')
    if fault=='tamper':
        old=out/'IWT-fixture-pc.zip'; second=out/'second.zip'
        with zipfile.ZipFile(old) as base, zipfile.ZipFile(second,'w') as z:
            for info in base.infolist(): z.writestr(info,b'tampered' if info.filename.endswith('window_card.png') else base.read(info))
        old.unlink(); second.rename(old)
else:
    if (project/'game/script.rpy').exists():
        assert 'IWT-Narrow-Islands-Private-QA-' in (project/'game/script.rpy').read_text()
        assert not list((project/'game').rglob('candidate.png'))
        if os.environ.get('IWT_FIXTURE_REVISION'):
            assert (project/'game/part1_reading.rpy').read_text()=='# fixture revision only\\n'
    if len(args)>1 and args[1]=='test':
        assert (project/'game/part1_tests.rpy').exists()
        assert (project/'game/part1_performance_tests.rpy').exists()
        save=Path(os.environ['RENPY_PATH_TO_SAVES'])
        if args[2]=='iwt_part1_save_route':
            save.mkdir(parents=True,exist_ok=True); (save/'test-save').write_text('first process')
        if args[2]=='iwt_part1_reopen_route': assert (save/'test-save').read_text()=='first process'
        if args[2]=='iwt_part1_extended_vfx':
            save.mkdir(parents=True,exist_ok=True); (save/'test-vfx-save').write_text('first vfx process')
        if args[2]=='iwt_part1_extended_vfx_reopen':
            assert (save/'test-vfx-save').read_text()=='first vfx process'
        if fault=='missing-pass': print('fake SDK did not write pass marker')
        else: (project/'log.txt').write_text('[rpytest] Status: PASSED\\n')
        if fault=='mutate-source': Path(os.environ['IWT_FIXTURE_ROOT'], 'writing/part1-source.json').write_text('{"mutated":true}')
    elif len(args)==1:
        save=Path(os.environ['RENPY_PATH_TO_SAVES']);save.mkdir(parents=True,exist_ok=True); target=save/'fixture.save'; target.write_text((target.read_text() if target.exists() else '')+'play\\n')
    else: (project/'log.txt').write_text('fixture lint only')
'''


def command(root, *args):
    wrapper = root / ('IWT-First-Part.cmd' if os.name == 'nt' else 'IWT-First-Part.sh')
    argv = [str(wrapper), *map(str, args)]
    if os.name == 'nt':
        # cmd.exe /s /c strips the outer quotes, preserving the quoted paths within.
        return '"' + os.environ.get('ComSpec', 'cmd.exe') + '" /d /s /c "' + subprocess.list2cmdline(argv) + '"'
    return ['sh', *argv]


def launch(root, output, mode, *, sdk=None, revision=None, fault='', expect=0, revision_env=False):
    argv = [mode, '--output', output]
    if sdk: argv += ['--sdk', sdk]
    if revision: argv += ['--revision', revision]
    cmd = command(root, *argv)
    env = dict(os.environ, PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1', IWT_FIXTURE_FAULT=fault,
               IWT_FIXTURE_ROOT=str(root), IWT_FIXTURE_REVISION='1' if revision_env else '')
    env.pop('IWT_RENPY_SDK', None)
    result = subprocess.run(cmd, cwd=root.parent, env=env, capture_output=True, text=True, encoding='utf-8', timeout=40)
    assert result.returncode == expect, (cmd, result.stdout, result.stderr,
                                         (output / REPORT_NAME).read_text(encoding='utf-8') if (output / REPORT_NAME).exists() else '')
    return json.loads((output / REPORT_NAME).read_text(encoding='utf-8')) if (output / REPORT_NAME).is_file() else None


def fingerprint(root):
    return {p.relative_to(root).as_posix(): digest(p) for p in root.rglob('*') if p.is_file()}


def assert_reject_archive(path, names):
    with zipfile.ZipFile(path, 'w') as zf:
        for name in names:
            # ZipInfo's constructor normalizes os.sep on Windows; deliberately
            # preserve the malicious raw name when generating this fixture.
            entry = zipfile.ZipInfo(name)
            entry.filename = name
            zf.writestr(entry, b'x')
    with zipfile.ZipFile(path) as zf:
        assert [entry.orig_filename for entry in zf.infolist()] == names, 'fixture did not preserve raw ZIP names'
        try: validate_zip_names(zf)
        except ValueError: return
    raise AssertionError('accepted unsafe archive paths ' + repr(names))


def metadata_schema_regression(top):
    # Real schema validator; fixture names bind to the staged project's literal values.
    import time
    expected = {"name":"Fixture IWT","version":"fixture-study"}
    good = dict(expected, info={}, time=time.time())
    malicious = [
        json.dumps(dict(good, info={"host": "private name"})),
        json.dumps(dict(good, path="/private/author")),
        json.dumps(dict(good, name="wrong name")),
        json.dumps(dict(good, version="wrong version")),
        json.dumps(dict(good, time=True)),
        json.dumps(dict(good, time=float("nan"))),
        json.dumps(dict(good, time=-1)),
        json.dumps(dict(good, time=10**400)),
        json.dumps(good)[:-1] + ',"name":"Fixture IWT"}',
        " " * 4097,
    ]
    for i, payload in enumerate([json.dumps(good), *malicious]):
        archive = top / ("metadata-schema-%d.zip" % i)
        with zipfile.ZipFile(archive, "w") as zf:
            zf.writestr("root/game/cache/build_info.json", payload)
        with zipfile.ZipFile(archive) as zf:
            entry, = zf.infolist()
            try:
                validate_build_info(zf, entry, expected)
            except ValueError:
                if i == 0: raise
            else:
                assert i == 0, "unsafe vendor metadata accepted: case " + str(i)



def main():
    with tempfile.TemporaryDirectory(prefix='iwt-launcher-regression-') as td:
        top = Path(td).resolve(); root = top / 'IWT 倉庫'; fixture(root)
        metadata_schema_regression(top)
        init = fingerprint(root)
        valid = launch(root, top / 'pre', 'preflight')
        assert valid['status']=='passed' and not valid['formal_release_approved']
        assert valid['steps']['lint']['status']=='not-run' and valid['approved_assets']==len(ATLAS)+2
        assert fingerprint(root)==init
        source=root/'game/part1_reading.rpy'; original=source.read_bytes()
        source.write_text('# changed after generation\n',encoding='utf-8')
        stale=launch(root,top/'stale','preflight',expect=1)
        assert stale['steps']['source']['status']=='failed'
        source.write_bytes(original)
        # CLI wrapper must retain previous report and reject repo-child output, wrong extension and absent SDK.
        assert launch(root, top / 'pre', 'preflight', expect=1)['status']=='passed'
        assert launch(root, root / 'do-not-create', 'preflight', expect=1) is None
        assert not (root/'do-not-create').exists()
        no_sdk = launch(root, top/'no-sdk', 'lint', sdk=top/'does-not-exist', expect=1)
        assert no_sdk['status']=='failed' and no_sdk['steps']['stage']['status']=='not-run'
        bad = write(top, 'bad.json', '{"unsafe":true}')
        assert launch(root, top/'bad-revision','preflight', revision=bad, expect=1)['steps']['revision']['status']=='failed'
        good = write(top, 'good.json', '{"fixture_revision":true}')
        rev = launch(root, top/'good-revision','preflight', revision=good)
        assert rev['steps']['revision']['status']=='passed' and rev['revision']['private_only']
        assert fingerprint(root)==init
        # Catalog approval gate independently tested with real build_catalog.py.
        manifest = root/'docs/assets.csv'; content=manifest.read_text(encoding='utf-8')
        manifest.write_text(content.replace('bg_04b_room,背景,待審,待接入','bg_04b_room,背景,待審,引擎'),encoding='utf-8')
        report=launch(root,top/'unapproved','preflight',expect=1)
        assert report['steps']['catalog']['status']=='failed'
        manifest.write_text(content,encoding='utf-8')
        # ZIP path safety cases also execute on Windows (no fake .exe required).
        for n,names in enumerate([['root/../bad'],['root/A','root/a'],['root/A','root/A/child'],['root/a','second/b'],['root/con.txt'],['root/a\\b']]):
            assert_reject_archive(top/f'badzip{n}.zip',names)
        fake_link = top/'link.zip'
        with zipfile.ZipFile(fake_link,'w') as z:
            zi=zipfile.ZipInfo('root/link');zi.create_system=3;zi.external_attr=(stat.S_IFLNK|0o777)<<16;z.writestr(zi,'target')
        with zipfile.ZipFile(fake_link) as z:
            try:validate_zip_names(z)
            except ValueError:pass
            else:raise AssertionError('accepted zip symlink')
        if os.name != 'nt':
            sdk=top/'RenPy SDK fixture'; sdk.mkdir();(sdk/'launcher').mkdir()
            exe=write(sdk,'renpy.sh',f'#!{sys.executable}\n'+FAKE_SDK);exe.chmod(0o755)
            qa=launch(root,top/'qa','qa',sdk=sdk)
            assert qa['steps']['route_a']['status']==qa['steps']['route_b']['status']=='passed'
            play=launch(root,top/'play','play',sdk=sdk,revision=good,revision_env=True)
            assert play['steps']['play']['status']=='passed' and (Path(play['play_saves'])/'fixture.save').is_file()
            second=launch(root,top/'play2','play',sdk=sdk,revision=good,revision_env=True)
            assert second['play_saves']==play['play_saves']
            assert (Path(play['play_saves'])/'fixture.save').read_text()=='play\nplay\n'
            baseline=launch(root,top/'play-baseline','play',sdk=sdk)
            assert baseline['play_saves']!=play['play_saves']
            assert (Path(baseline['play_saves'])/'fixture.save').read_text()=='play\n'
            bad_link=Path(play['play_saves'])/'bad-link'; bad_link.symlink_to(root/'writing/part1-source.json')
            blocked=launch(root,top/'play-link','play',sdk=sdk,revision=good,revision_env=True,expect=1)
            assert blocked['steps']['play']['status']=='not-run'; bad_link.unlink()
            built=launch(root,top/'build','build',sdk=sdk)
            assert all(built['steps'][k]['status']=='passed' for k in ('lint','route_a','route_b','save_route','reopen_route','package','package_audit','binary_lint','binary_route_a','binary_route_b','binary_save_route','binary_reopen_route','ui_rc','dos_vfx','environment_vfx','extended_vfx','extended_vfx_reopen','performance_w17','binary_ui_rc','binary_dos_vfx','binary_environment_vfx','binary_extended_vfx','binary_extended_vfx_reopen','binary_performance_w17','unchanged'))
            archive=top/'build'/built['artifact']['file'];assert digest(archive)==built['artifact']['sha256']
            with zipfile.ZipFile(archive) as z:
                assert any(x.endswith('/game/cache/build_info.json') for x in z.namelist())
                assert not any('candidate' in x or 'part1_tests' in x or x.endswith('.rpy') for x in z.namelist())
            for fault in ('missing-pass','extra-candidate','unsafe','tamper','mutate-source','bad-build-info','wrong-build-name','private-cache-json'):
                report=launch(root,top/fault,'build',sdk=sdk,fault=fault,expect=1)
                assert report['status']=='failed' and not list((top/fault).glob('*.zip')) and not report.get('artifact')
                if fault=='mutate-source': write(root,'writing/part1-source.json',json.dumps({'fixture_only':True}))
            # Re-run snapshot: no permanent modifications or caches in the author checkout.
            # Writing through newline-normalized CSV is safe in the fake fixture; baseline refresh for that file only.
            assert set(fingerprint(root))==set(init)
            assert all(fingerprint(root)[p]==sha for p,sha in init.items() if p!='docs/assets.csv')
    print('OK first-part launcher: actual platform wrapper, static fixture, revision flow, no overwrite, approved catalog and unsafe ZIP gates.' + (' POSIX mock SDK lint/play/A+B/PC archive/hash/postextract tests also passed (NOT native Ren\'Py).' if os.name!='nt' else ' Native executable mock is POSIX-only; Windows preflight and ZIP gates passed.'))

if __name__=='__main__':main()
