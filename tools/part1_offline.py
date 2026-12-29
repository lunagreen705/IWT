"""IWT First Part: offline trusted-checkout lint, local play, A/B QA and private PC build."""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import queue
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import traceback
import zipfile

# A user's repository must not gain generated caches from this launcher.
sys.dont_write_bytecode = True
from local_launcher import discover_sdk
from test_engine import MODULES, resources, stage, check_package
from fonts import NAME, FULL

ROOT = Path(__file__).resolve().parents[1]
MODES = ('preflight', 'lint', 'play', 'qa', 'build')
REPORT_NAME = 'IWT-第一部驗收.json'
SUMMARY_NAME = 'IWT-第一部驗收.txt'
SAVE_NAME = 'IWT-Narrow-Islands-Private-QA'
STEP_NAMES = {
    'source': '核對作者原稿與生成稿', 'revision': '驗證作者修訂稿並產生隔離劇本', 'catalog': '核准資產、字型與程式白名單',
    'stage': '隔離複製與檔案雜湊', 'lint': 'Ren’Py Lint', 'play': '本機遊玩啟動與退出',
    'route_a': '全選 A 原生路線', 'route_b': '全選 B 原生路線',
    'ui_rc': '第一部候選版 UI 實機', 'dos_vfx': 'DOS 0.10 舊序章／文字演出實機', 'environment_vfx': '第一部場景程序特效實機', 'extended_vfx': '剩餘程序特效及反向影響實機', 'extended_vfx_reopen': '反向影響跨程序讀回', 'performance_w17': 'W-17 成對圖紙實機',
    'save_route': '第一部獨立存讀／回退', 'reopen_route': '第一部跨程序讀回',
    'package': '私人跨平台 PC ZIP', 'package_audit': '封包安全及資產雜湊',
    'binary_lint': '解壓版原生 Lint', 'binary_route_a': '解壓版全選 A 原生路線',
    'binary_route_b': '解壓版全選 B 原生路線', 'binary_save_route': '解壓版獨立存讀／回退',
    'binary_reopen_route': '解壓版跨程序讀回', 'binary_ui_rc': '解壓版 UI 實機',
    'binary_performance_w17': '解壓版 W-17 成對圖紙實機', 'binary_dos_vfx': '解壓版 DOS 0.10 文字演出實機', 'binary_environment_vfx': '解壓版場景程序特效實機', 'binary_extended_vfx': '解壓版剩餘程序特效及反向影響實機', 'binary_extended_vfx_reopen': '解壓版反向影響跨程序讀回', 'unchanged': '來源未變更',
}


def digest(path):
    with path.open('rb') as f:
        return hash_stream(f)


def hash_stream(stream):
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
        h.update(chunk)
    return h.hexdigest()


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def validate_output(path, root=ROOT):
    root, path = root.resolve(), Path(path).expanduser().resolve()
    if path.exists():
        raise ValueError('輸出資料夾已存在，請使用新名稱。')
    if path.is_relative_to(root) or root.is_relative_to(path):
        raise ValueError('輸出必須位於 IWT 倉庫之外，不能覆寫倉庫。')
    if not path.parent.is_dir():
        raise ValueError('輸出資料夾的上一層必須已存在。')
    return path


def stable_play_saves(output, script_hash, root=ROOT):
    """Same selected output parent + exact generated script = same isolated save folder."""
    if not re.fullmatch(r'[0-9a-f]{64}', script_hash):
        raise ValueError('無效劇本識別。')
    root = root.resolve()
    parent = Path(output).parent.resolve()
    directory = parent / 'IWT-Part1-Saves' / script_hash
    if directory.resolve().is_relative_to(root) or root.is_relative_to(directory.resolve()):
        raise ValueError('存檔位置不可進入或包含來源倉庫。')
    for folder in (directory.parent, directory):
        if folder.is_symlink() or (hasattr(folder, 'is_junction') and folder.is_junction()):
            raise ValueError('獨立存檔目錄不可是連結：' + str(folder))
        folder.mkdir(exist_ok=True)
        if not folder.is_dir():
            raise ValueError('獨立存檔位置不是目錄：' + str(folder))
    for entry in directory.rglob('*'):
        if entry.is_symlink() or (hasattr(entry, 'is_junction') and entry.is_junction()):
            raise ValueError('存檔目錄內含連結：' + str(entry))
    return directory


def no_links(root, rel):
    """Only real regular files beneath trusted checkout (including every parent)."""
    root = root.resolve()
    p = root
    if not isinstance(rel, str) or '\\' in rel or ':' in rel:
        raise ValueError('非本機相對路徑：' + str(rel))
    parts = PurePosixPath(rel).parts
    if not parts or any(part in ('..', '.', '/') for part in parts):
        raise ValueError('非本機相對路徑：' + rel)
    for part in parts:
        p = p / part
        if p.is_symlink() or (hasattr(p, 'is_junction') and p.is_junction()):
            raise ValueError('白名單不可為符號連結或接合點：' + rel)
    if not p.is_file() or not p.resolve().is_relative_to(root):
        raise ValueError('缺少白名單檔案：' + rel)
    return p


def inventory(root, rels):
    return {p: digest(no_links(root, p)) for p in sorted(set(rels))}


def verify_inventory(root, expected):
    for rel, wanted in expected.items():
        if digest(no_links(root, rel)) != wanted:
            raise ValueError('工作期間來源變更：' + rel + '；請重新執行。')


def project_inventory(assets):
    return set(assets) | {'game/' + mod + '.rpy' for mod in MODULES}


def source_inputs(revision=False):
    # Source and generator/config checks plus the tested release policy. Only trusted repo code is used.
    rels = {'writing/part1-source.json', 'docs/part1-cues.tsv', 'docs/assets.csv',
            'tools/build_part1.py', 'tools/test_part1.py', 'tools/part1_tests.rpy',
            'tools/part1_performance.py', 'tools/part1_performance_tests.rpy',
            'tools/build_catalog.py', 'tools/check_assets.py', 'tools/test_engine.py',
            'vendor/noto/subset.sha256', 'tools/part1_offline.py', 'tools/local_launcher.py', 'tools/fonts.py',
            'tools/build_opening.py', 'tools/check_runtime.py', 'tools/sheet_fixture.py'}
    # Installed cue mapping is optional, but all participating files are part of the source snapshot.
    for rel in ('writing/part1-bindings.json', 'tools/part1_bindings.py',
                'writing/dos-010-opening.json', 'tools/dos_010.py',
                'docs/dos-010-source-manifest.json', 'tools/verify_dos010_reference.py',
                'writing/part1-vfx-cues.json', 'tools/part1_vfx_cues.py', 'tools/test_part1_stage_fx.py',
                'tools/test_part1_vfx_cues.py', 'tools/directed_runtime.rpy',
                'writing/part1-vfx-completion.json', 'tools/part1_vfx_completion.py', 'tools/test_part1_vfx_completion.py'):
        if (ROOT / rel).exists():
            rels.add(rel)
    if revision:
        rels.add('tools/part1_author.py')
    return rels


def change_save_namespace(project):
    """Keep the shipped private QA package separate from normal player/prototype saves."""
    p = project / 'game/script.rpy'
    source = p.read_bytes().decode('utf-8')
    replaced, n = re.subn(r'^define config\.save_directory = "[A-Za-z0-9_-]+"\r?$',
                          'define config.save_directory = "' + SAVE_NAME + '-' + digest(project / 'game/part1_reading.rpy')[:12] + '"', source, flags=re.M)
    if n != 1:
        raise ValueError('找不到唯一存檔命名設定；停止，勿與正式版混用。')
    p.write_bytes(replaced.encode('utf-8'))


def stage_snapshot(project, asset_paths, source_hashes, revision_script=None):
    # Use the existing engine team's exact staging allowlist.
    stage(project, asset_paths)
    staged_names = {p.relative_to(project).as_posix() for p in (project / 'game').rglob('*') if p.is_file()}
    if staged_names != project_inventory(asset_paths):
        raise ValueError('隔離專案含非白名單或缺漏檔案。')
    verify_inventory(project, {p: source_hashes[p] for p in staged_names})
    if revision_script:
        shutil.copyfile(revision_script, project / 'game/part1_reading.rpy')
        if digest(project / 'game/part1_reading.rpy') != digest(revision_script):
            raise ValueError('修訂稿複製後內容變更。')
    change_save_namespace(project)
    return inventory(project, staged_names)


def validate_zip_names(zf):
    """Reject ambiguous or unsafe archive paths before extraction/audit."""
    tree, files, directories = set(), {}, set()
    prefixes = set()
    for entry in zf.infolist():
        raw = entry.filename
        name = raw.rstrip('/')
        if raw != entry.orig_filename or not name or '\\' in raw or ':' in raw or '\0' in raw or raw.startswith('/'):
            raise ValueError('封包路徑不安全：' + raw)
        parts = name.split('/')
        if any(x in ('', '.', '..') or x.endswith((' ', '.')) for x in parts):
            raise ValueError('封包路徑不安全：' + raw)
        # Reject Windows device names in portable packages.
        if any(re.fullmatch(r'(?i)(?:con|prn|aux|nul|com[1-9]|lpt[1-9])', part.split('.')[0]) for part in parts):
            raise ValueError('封包含保留名稱：' + raw)
        mode = (entry.external_attr >> 16) & 0o170000
        if mode not in (0, stat.S_IFREG, stat.S_IFDIR) or entry.flag_bits & 1:
            raise ValueError('封包含特殊檔案、符號連結或加密項目：' + raw)
        key = name.casefold()
        if key in tree:
            raise ValueError('封包路徑重複：' + raw)
        tree.add(key)
        prefixes.add(parts[0])
        if entry.is_dir():
            directories.add(key)
        else:
            if len(parts) < 2:
                raise ValueError('封包未置於單一層目錄：' + raw)
            files['/'.join(parts[1:])] = entry
        if mode == stat.S_IFDIR and not entry.is_dir():
            raise ValueError('封包目錄型別不一致：' + raw)
    if len(prefixes) != 1 or not files:
        raise ValueError('封包未置於單一根目錄。')
    filekeys = {x.filename.casefold() for x in files.values()}
    for key in tree:
        ancestors = key.split('/')[:-1]
        if any('/'.join(ancestors[:i]) in filekeys for i in range(1, len(ancestors)+1)):
            raise ValueError('封包檔案與目錄衝突。')
    return files


BUILD_INFO_PATH = 'game/cache/build_info.json'


def expected_build_info(root=ROOT):
    """Trusted project's two explicit literals, not imported arbitrary build metadata."""
    script = no_links(root, 'game/script.rpy').read_text(encoding='utf-8')
    values = {}
    for key in ('name', 'version'):
        rows = re.findall(r'^define config\.' + key + r'\s*=\s*(.+)$', script, flags=re.M)
        if len(rows) != 1:
            raise ValueError('缺少唯一的 build_info 來源 literal：' + key)
        try:
            value = ast.literal_eval(rows[0])
        except (ValueError, SyntaxError) as exc:
            raise ValueError('build_info 來源必須是明示字串：' + key) from exc
        if not isinstance(value, str) or not value or len(value) > 200 or any(ord(c) < 32 for c in value):
            raise ValueError('build_info 來源名稱或版號無效：' + key)
        values[key] = value
    return values


def validate_build_info(zf, entry, expected=None):
    """Ren'Py writes this exact four-field metadata file after file classification.
    No application-defined build.info, unknown keys, paths or arbitrary payloads.
    """
    if entry.file_size > 4096:
        raise ValueError('Ren’Py build_info 超過 4 KiB。')
    def unique(items):
        data = {}
        for key, value in items:
            if key in data:
                raise ValueError('Ren’Py build_info 包含重複欄位。')
            data[key] = value
        return data
    def no_constant(value):
        raise ValueError('Ren’Py build_info 數值無效：' + value)
    try:
        data = json.loads(zf.read(entry).decode('utf-8'), object_pairs_hook=unique, parse_constant=no_constant)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError('Ren’Py build_info 無效。') from exc
    expected = expected_build_info() if expected is None else expected
    if (not isinstance(data, dict) or set(data) != {'info', 'time', 'name', 'version'}
            or not isinstance(data['info'], dict) or data['info']
            or data['name'] != expected['name'] or data['version'] != expected['version']
            or type(data['time']) not in (int, float)
            or not 946684800 <= data['time'] <= datetime.now(timezone.utc).timestamp() + 86400):
        raise ValueError('Ren’Py build_info 僅允許空 info、受信任名稱／版號及合理建置時間。')


def audit_package(archive, expected_assets):
    with zipfile.ZipFile(archive) as zf:
        files = validate_zip_names(zf)
        # No private artifacts, test scripts, backups, saves or candidate media may be present.
        for rel in files:
            parts = rel.casefold().split('/')
            if parts[0] in {'tests', 'saves', '.git', '.aws', '.codex', 'local', 'writing', 'docs', 'tools', 'vendor', 'art', 'web'} or (parts[0] == 'game' and any(x in {'tests', 'saves', 'backdrops', '.git', '.aws', '.codex', 'local', 'writing', 'docs', 'tools', 'vendor'} for x in parts[1:])):
                raise ValueError('封包夾帶內部資料：' + rel)
            if rel == BUILD_INFO_PATH:
                validate_build_info(zf, files[rel])
            elif parts[0] == 'game' and (parts[-1].endswith(('.rpy', '.save', '.json', '.psd')) or 'fixture' in parts[-1]):
                raise ValueError('封包夾帶開發或存檔資料：' + rel)
        # Existing canonical package allowlist checks both launchers, every .rpyc, font and assets.
        check_package(archive, set(expected_assets))
        for rel, wanted in expected_assets.items():
            with zf.open(files[rel]) as stream:
                if hash_stream(stream) != wanted:
                    raise ValueError('封包中的核准素材或字型內容不一致：' + rel)
    return {'file': archive.name, 'sha256': digest(archive), 'bytes': archive.stat().st_size,
            'approved_asset_files': len(expected_assets), 'policy': 'private-qa-only'}


def safe_extract(archive, folder):
    folder.mkdir()
    with zipfile.ZipFile(archive) as zf:
        validate_zip_names(zf)
        for entry in zf.infolist():
            p = folder.joinpath(*PurePosixPath(entry.filename).parts)
            if entry.is_dir():
                p.mkdir(parents=True, exist_ok=True)
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(entry) as src, p.open('xb') as dst:
                    shutil.copyfileobj(src, dst)
                if os.name != 'nt' and (entry.external_attr >> 16) & 0o111:
                    p.chmod(0o755)
    desktop, = folder.iterdir()
    binary = desktop / ('IWT.exe' if os.name == 'nt' else 'IWT.sh')
    if os.name != 'nt':
        # Same compatibility fallback as test_engine.unpack().
        binary.chmod(0o755)
        (desktop / 'lib/py3-linux-x86_64/IWT').chmod(0o755)
    return desktop, binary


class Workflow:
    def __init__(self, mode, output, sdk=None, revision=None):
        self.mode = mode
        self.out = validate_output(output)
        self.sdk = discover_sdk(ROOT, sdk)
        self.revision = Path(revision).expanduser().resolve() if revision else None
        if self.revision and (not self.revision.is_file() or self.revision.suffix.lower() not in {'.json', '.html'}):
            raise ValueError('修訂稿必須是作者工作台匯出的 JSON 或 HTML。')
        self.out.mkdir()
        self.report = {'kind': 'iwt-part1-offline-v1', 'start_utc': stamp(), 'mode': mode,
                       'formal_release_approved': False, 'status': 'running', 'platform': sys.platform,
                       'sdk': {'launcher_present': bool(self.sdk), 'version_verified': False,
                               'recommended_version': '8.6.2'},
                       'scope': '第一部序章＋13章；現行劇本與已核准素材，保留原型與舊04-B',
                       'steps': {key: {'status': 'not-run'} for key in STEP_NAMES},
                       'notes': ['不下載、不上傳、不需要 AI；SDK 必須事先由作者安裝。',
                                 '全部選A/B兩條原生路線，不等同逐一真人試讀或全512條原生路線；只回測本機作業系統。',
                                 '正式畫面／聲音待作者與A組審核；資料缺件沿原遊戲策略顯示暗底或靜音。',
                                 '私人驗收包與正式發行或玩家存檔分開。']}
        self.save_report()

    def save_report(self):
        self.report['updated_utc'] = stamp()
        p = self.out / REPORT_NAME
        temp = self.out / (REPORT_NAME + '.tmp')
        temp.write_text(json.dumps(self.report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        os.replace(temp, p)
        labels = {'passed': '通過', 'failed': '失敗', 'not-run': '未執行', 'running': '進行中'}
        text = ['IWT／第一部離線驗收（私人）', f"結果：{labels.get(self.report['status'], self.report['status'])}", f'本機平台：{sys.platform}',
                '正式發行核定：否', f"模式：{self.mode}", '', self.report['scope'], '']
        for key, value in self.report['steps'].items():
            text.append(f"{STEP_NAMES[key]}：{labels[value['status']]}" + (f" — {value['detail']}" if value.get('detail') else ''))
        if self.report.get('error'):
            text += ['', '錯誤：' + self.report['error']]
        if self.report.get('play_saves'):
            text += ['', '本機獨立存檔位置：' + self.report['play_saves']]
        if self.report.get('artifact'):
            text += ['', '私人測試包：' + self.report['artifact']['file'], 'SHA-256：' + self.report['artifact']['sha256']]
        text += ['', *self.report['notes'], '']
        t = self.out / (SUMMARY_NAME + '.tmp')
        t.write_text('\n'.join(text), encoding='utf-8-sig')
        os.replace(t, self.out / SUMMARY_NAME)

    def step(self, key, function):
        self.report['steps'][key] = {'status': 'running'}
        self.save_report()
        print('▶ ' + STEP_NAMES[key], flush=True)
        try:
            result = function()
        except BaseException as exc:
            self.report['steps'][key] = {'status': 'failed', 'detail': str(exc)}
            self.save_report()
            raise
        self.report['steps'][key] = {'status': 'passed'}
        self.save_report()
        print('✓ ' + STEP_NAMES[key], flush=True)
        return result

    def process(self, key, argv, cwd, env, timeout=600, test=False, engine_project=None):
        log = self.out / (key + '.log')
        with log.open('w', encoding='utf-8') as fp:
            fp.write('COMMAND (local): ' + subprocess.list2cmdline([str(x) for x in argv]) + '\n')
            fp.flush()
            result = subprocess.run([str(x) for x in argv], cwd=cwd, env=env, stdout=fp, stderr=subprocess.STDOUT,
                                    timeout=timeout, check=False)
        engine_log = Path(engine_project) / 'log.txt' if engine_project else None
        if engine_log and engine_log.is_file():
            native = engine_log.read_text(encoding='utf-8', errors='replace')
            (self.out / (key + '-renpy.log')).write_text(native, encoding='utf-8')
        else:
            native = ''
        if result.returncode:
            raise RuntimeError(f'{STEP_NAMES.get(key, key)} 結束碼 {result.returncode}；查閱 {log.name}。')
        # Windows GUI wrapper can return 0 even when no test was actually recorded.
        if test and '[rpytest] Status: PASSED' not in native:
            raise RuntimeError(f'{key} 缺少 Ren’Py 實際測試通過標記；查閱 {log.name}。')

    def source_check(self):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1')
        self.process('generated-source', [sys.executable, ROOT / 'tools/build_part1.py', '--check'], ROOT, env)
        self.process('static-routes', [sys.executable, ROOT / 'tools/test_part1.py'], ROOT, env)
        if (ROOT / 'tools/verify_dos010_reference.py').is_file():
            self.process('dos010-source', [sys.executable, ROOT / 'tools/verify_dos010_reference.py'], ROOT, env)
        for name in ('test_part1_vfx_cues.py', 'test_part1_stage_fx.py', 'test_part1_vfx_completion.py'):
            if (ROOT / 'tools' / name).is_file():
                self.process(Path(name).stem, [sys.executable, ROOT / 'tools' / name], ROOT, env)

    def files(self):
        assets = resources()  # Current catalog matches and all engine rows approved.
        font_hash = digest(ROOT / 'game/fonts' / NAME)
        if font_hash not in {FULL, (ROOT / 'vendor/noto/subset.sha256').read_text().strip()}:
            raise ValueError('字型與核准原字型／開發子集雜湊不符。')
        records = inventory(ROOT, project_inventory(assets) | source_inputs(bool(self.revision)))
        self.report['source_fingerprints'] = records
        self.report['approved_assets'] = len(assets)
        self.save_report()
        return assets, records

    def prepare_revision(self, work):
        original_hash = digest(self.revision)
        revision_dir = work / 'author-revision'
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1')
        self.process('revision', [sys.executable, ROOT / 'tools/part1_author.py', 'revision', self.revision,
                                  '--output', revision_dir], ROOT, env)
        generated = no_links(revision_dir, 'game/part1_reading.rpy')
        manifest = json.loads(no_links(revision_dir, 'revision-manifest.json').read_text(encoding='utf-8'))
        required = {'writing/part1-source.json', 'game/part1_reading.rpy', 'docs/part1-cues.tsv'}
        if (not isinstance(manifest, dict) or manifest.get('kind') != 'IWT first-part author revision'
                or manifest.get('schema') != 1 or manifest.get('formal_release_approved') is not False
                or manifest.get('direction_and_menu_spine_unchanged') is not True
                or set(manifest.get('files', {})) != required or digest(self.revision) != original_hash):
            raise ValueError('修訂原稿工作期間變更，或未產生有效驗收清單。')
        verify_inventory(revision_dir, manifest['files'])
        self.report['revision'] = {'input_sha256': original_hash, 'generated_sha256': digest(generated),
                                   'manifest_sha256': digest(revision_dir / 'revision-manifest.json'),
                                   'private_only': True}
        self.save_report()
        return generated

    @staticmethod
    def env(saves, headless=False):
        e = dict(os.environ, RENPY_PATH_TO_SAVES=str(saves), PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1', RENPY_TEST_VC_REVISION='')
        # Keep QA isolated regardless of user environment. For actual play, do not force offscreen.
        if headless and os.name != 'nt' and not (e.get('DISPLAY') or e.get('WAYLAND_DISPLAY')):
            e.setdefault('SDL_VIDEO_DRIVER', 'offscreen')
            e.setdefault('SDL_AUDIO_DRIVER', 'dummy')
        return e

    def native(self, key, binary, args, cwd, project, env, test=False, timeout=600):
        # Never count stale native test report from preceding run.
        if (project / 'log.txt').is_file():
            (project / 'log.txt').unlink()
        self.step(key, lambda: self.process(key, [binary, *args], cwd, env, timeout=timeout,
                                           test=test, engine_project=project))
        # Keep actual QA screenshots outside the shipped game, with exact hashes.
        if key in ('ui_rc', 'dos_vfx', 'environment_vfx', 'extended_vfx', 'extended_vfx_reopen', 'performance_w17', 'binary_ui_rc', 'binary_dos_vfx', 'binary_environment_vfx', 'binary_extended_vfx', 'binary_extended_vfx_reopen', 'binary_performance_w17'):
            prefix = 'part1_rc_' if key.endswith('ui_rc') else 'part1_dos_' if key.endswith('dos_vfx') else 'part1_env_' if key.endswith('environment_vfx') else 'part1_extended_' if 'extended_vfx' in key else 'part1_w17_'
            pattern = 'part1_extended_reopen.png' if key.endswith('extended_vfx_reopen') else prefix + '*.png'
            files = sorted((project / 'tests/screenshots').glob(pattern))
            if files:
                dest = self.out / 'screenshots' / key
                dest.mkdir(parents=True, exist_ok=True)
                shots = {}
                for path in files:
                    if path.is_symlink() or not path.is_file() or path.stat().st_size > 16 * 1024 * 1024:
                        raise ValueError('Invalid QA screenshot file')
                    target = dest / path.name
                    shutil.copyfile(path, target)
                    shots[str(target.relative_to(self.out).as_posix())] = digest(target)
                self.report.setdefault('qa_screenshots', {}).update(shots)
                self.save_report()

    def run(self):
        # User chooses only the SDK folder; never accepts arbitrary .rpy or executable code from an import.
        artifact = None
        try:
            pre = inventory(ROOT, source_inputs(bool(self.revision)) | {'game/part1_reading.rpy'})
            self.step('source', self.source_check)
            assets, records = self.step('catalog', self.files)
            verify_inventory(ROOT, pre)
            # Use a temp, with no test scripts or candidate assets, and isolated saves.
            # Permanent play mode preserves only isolated save data and the report, not a modified repo.
            with tempfile.TemporaryDirectory(prefix='iwt-part1-') as td:
                work = Path(td)
                revision_script = self.step('revision', lambda: self.prepare_revision(work)) if self.revision else None
                if self.mode == 'preflight':
                    self.step('unchanged', lambda: verify_inventory(ROOT, records))
                    self.report['status'] = 'passed'
                    return self.report
                if not self.sdk:
                    raise ValueError('找不到 Ren’Py SDK；請先下載解壓官方 SDK 8.6.2，再選它的資料夾。')
                project = work / 'IWT'
                staged = self.step('stage', lambda: stage_snapshot(project, assets, records, revision_script))
                self.report['staged_fingerprints'] = staged
                self.save_report()
                exe = self.sdk / ('renpy.exe' if os.name == 'nt' else 'renpy.sh')
                qaenv = self.env(work / 'qa-saves', headless=True)
                self.native('lint', exe, [project, 'lint', '--error-code'], work, project, qaenv)
                if self.mode == 'play':
                    play_saves = stable_play_saves(self.out, staged['game/part1_reading.rpy'])
                    self.report['play_saves'] = str(play_saves)
                    self.save_report()
                    print('獨立存檔：' + str(play_saves), flush=True)
                    self.native('play', exe, [project], work, project, self.env(play_saves), timeout=None)
                elif self.mode in ('qa', 'build'):
                    zip_path = None
                    if self.mode == 'build':
                        # Lint may compile .rpyc; ensure the original staged bytes haven't changed.
                        verify_inventory(project, staged)
                        packages = work / 'packages'
                        self.native('package', exe, [self.sdk / 'launcher', 'distribute', project, '--package', 'pc', '--no-update', '--destination', packages], work, project, qaenv, timeout=1800)
                        archives = list(packages.glob('*-pc.zip'))
                        if len(archives) != 1:
                            raise RuntimeError('預期只有一份 PC ZIP；確認 SDK 具有離線 PC 打包工具。')
                        zip_path = archives[0]
                        artifact = self.step('package_audit', lambda: audit_package(zip_path, {p: staged[p] for p in assets}))
                    # Dedicated test file added AFTER package, never enters delivered artifact.
                    shutil.copyfile(ROOT / 'tools/part1_tests.rpy', project / 'game/part1_tests.rpy')
                    shutil.copyfile(ROOT / 'tools/part1_performance_tests.rpy', project / 'game/part1_performance_tests.rpy')
                    for case in ('ui_rc', 'dos_vfx', 'environment_vfx', 'extended_vfx', 'extended_vfx_reopen', 'performance_w17'):
                        self.native(case, exe, [project, 'test', 'iwt_part1_' + case, '--nopersist', '--report-detailed'], work,
                                    project, self.env(work / (case.removesuffix('_reopen') + '-saves'), headless=True), test=True)
                    for letter in ['a', 'b']:
                        self.native('route_' + letter, exe,
                                    [project, 'test', 'iwt_part1_' + letter, '--nopersist', '--report-detailed'], work,
                                    project, self.env(work / ('route-' + letter + '-saves'), headless=True), test=True)
                    for case in ('save_route', 'reopen_route'):
                        self.native(case, exe, [project, 'test', 'iwt_part1_' + case, '--nopersist', '--report-detailed'], work,
                                    project, self.env(work / 'part1-resume-saves', headless=True), test=True)
                    if zip_path:
                        # Verify the actual delivered ZIP from a second clean extraction, not just SDK source.
                        desktop, binary = safe_extract(zip_path, work / 'unpacked')
                        self.native('binary_lint', binary, ['.', 'lint', '--error-code'], desktop, desktop, qaenv)
                        shutil.copyfile(ROOT / 'tools/part1_tests.rpy', desktop / 'game/part1_tests.rpy')
                        shutil.copyfile(ROOT / 'tools/part1_performance_tests.rpy', desktop / 'game/part1_performance_tests.rpy')
                        for case in ('ui_rc', 'dos_vfx', 'environment_vfx', 'extended_vfx', 'extended_vfx_reopen', 'performance_w17'):
                            self.native('binary_' + case, binary, ['.', 'test', 'iwt_part1_' + case, '--nopersist', '--report-detailed'], desktop,
                                        desktop, self.env(work / ('binary-' + case.removesuffix('_reopen') + '-saves'), headless=True), test=True)
                        for letter in ['a', 'b']:
                            self.native('binary_route_' + letter, binary,
                                        ['.', 'test', 'iwt_part1_' + letter, '--nopersist', '--report-detailed'], desktop,
                                        desktop, self.env(work / ('binary-route-' + letter + '-saves'), headless=True), test=True)
                        for case in ('save_route', 'reopen_route'):
                            self.native('binary_' + case, binary, ['.', 'test', 'iwt_part1_' + case, '--nopersist', '--report-detailed'], desktop,
                                        desktop, self.env(work / 'binary-part1-resume-saves', headless=True), test=True)
                    self.step('unchanged', lambda: verify_inventory(ROOT, records))
                    if zip_path:
                        verify_inventory(project, staged)
                        final = self.out / zip_path.name
                        pending = self.out / (zip_path.name + '.tmp')
                        try:
                            with zip_path.open('rb') as src, pending.open('xb') as dst:
                                shutil.copyfileobj(src, dst)
                            if digest(pending) != artifact['sha256']:
                                raise RuntimeError('私人包複製後 SHA-256 不符。')
                            if final.exists():
                                raise RuntimeError('目的 ZIP 已存在，停止避免覆寫。')
                            os.replace(pending, final)
                        finally:
                            if pending.exists(): pending.unlink()
                        self.report['artifact'] = artifact
                if self.mode in ('lint', 'play'):
                    self.step('unchanged', lambda: verify_inventory(ROOT, records))
            self.report['status'] = 'passed'
            return self.report
        except (Exception, KeyboardInterrupt) as exc:
            self.report['status'] = 'failed'
            self.report['error'] = str(exc) or type(exc).__name__
            (self.out / 'failure.log').write_text(traceback.format_exc(), encoding='utf-8')
            return self.report
        finally:
            self.report['end_utc'] = stamp()
            self.save_report()
            print('報告：' + str(self.out / SUMMARY_NAME), flush=True)


def gui():
    try:
        import tkinter as tk
        from tkinter import ttk, filedialog, messagebox
    except ImportError:
        raise SystemExit('Tkinter 不可用；可使用 --help 查看離線指令。')
    win = tk.Tk()
    win.title('IWT｜第一部 離線試玩與私人驗收')
    win.geometry('790x540')
    win.minsize(650, 450)
    frame = ttk.Frame(win, padding=16)
    frame.pack(fill='both', expand=True)
    ttk.Label(frame, text='第一部 / NARROW ISLANDS', font=('TkDefaultFont', 17, 'bold')).pack(anchor='w')
    ttk.Label(frame, text='使用已安裝的 Ren’Py SDK，無須網路、GitHub 或 AI。原倉庫唯讀。').pack(anchor='w', pady=6)
    box = ttk.Frame(frame)
    box.pack(fill='x', pady=6)
    box.columnconfigure(1, weight=1)
    sdk = tk.StringVar(value=str(discover_sdk() or ''))
    parent = tk.StringVar(value=str(ROOT.parent))
    revision = tk.StringVar(value='')
    def choose(var):
        directory = filedialog.askdirectory(mustexist=True)
        if directory:
            var.set(directory)
    for i, (label, var) in enumerate([('Ren’Py SDK', sdk), ('報告／包儲存位置', parent)]):
        ttk.Label(box, text=label).grid(row=i, column=0, padx=2, pady=4, sticky='w')
        ttk.Entry(box, textvariable=var).grid(row=i, column=1, padx=6, sticky='ew')
        ttk.Button(box, text='選擇', command=lambda v=var: choose(v)).grid(row=i, column=2)
    def choose_revision():
        selected = filedialog.askopenfilename(filetypes=[('作者工作台匯出', '*.json *.html'), ('JSON', '*.json'), ('HTML', '*.html')])
        if selected: revision.set(selected)
    ttk.Label(box, text='修訂稿（選填）').grid(row=2, column=0, padx=2, pady=4, sticky='w')
    ttk.Entry(box, textvariable=revision).grid(row=2, column=1, padx=6, sticky='ew')
    ttk.Button(box, text='選擇', command=choose_revision).grid(row=2, column=2)
    ttk.Label(box, text='留空即試玩倉庫現行稿；同一儲存位置＋同一生成劇本可續讀。').grid(row=3, column=1, sticky='w')
    toolbar = ttk.Frame(frame)
    toolbar.pack(fill='x', pady=7)
    logs = tk.Text(frame, wrap='word', state='disabled')
    logs.pack(fill='both', expand=True)
    q = queue.Queue()
    state = {'busy': False, 'out': None}
    buttons = []
    def append(line):
        logs.configure(state='normal'); logs.insert('end', line); logs.see('end'); logs.configure(state='disabled')
    def start(mode):
        if state['busy']:
            return
        try:
            base = Path(parent.get()).expanduser().resolve()
            output = validate_output(base / ('IWT-Part1-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f')))
            chosen = sdk.get().strip()
            if mode != 'preflight' and not discover_sdk(ROOT, chosen or None):
                raise ValueError('請先選擇已解壓縮的 Ren’Py 8.6.2 SDK。')
        except (ValueError, OSError) as exc:
            messagebox.showerror('無法啟動', str(exc)); return
        if mode == 'build' and not messagebox.askyesno('私人驗收包', '建置私人 PC ZIP，包含兩條原生路線和解壓包回測；不發布。繼續？'):
            return
        cmd = [sys.executable, str(Path(__file__).resolve()), mode, '--output', str(output)]
        if chosen:
            cmd.extend(['--sdk', chosen])
        if revision.get().strip():
            cmd.extend(['--revision', revision.get().strip()])
        state.update(busy=True, out=output)
        for b in buttons:
            b.state(['disabled'])
        append('\n▶ ' + mode + '\n')
        def worker():
            try:
                with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                      encoding='utf-8', errors='replace', env=dict(os.environ, PYTHONUTF8='1')) as p:
                    for line in p.stdout:
                        q.put(('log', line))
                    q.put(('log', f'結束碼：{p.wait()}\n'))
            except OSError as exc:
                q.put(('log', str(exc) + '\n'))
            finally:
                q.put(('done', None))
        threading.Thread(target=worker, daemon=True).start()
    for mode, title in [('play', '第一部試玩'), ('preflight', '環境預檢'), ('lint', 'Lint'), ('qa', 'A/B 路線驗收'), ('build', '私人 PC ZIP')]:
        b = ttk.Button(toolbar, text=title, command=lambda m=mode: start(m)); b.pack(side='left', padx=3); buttons.append(b)
    def open_report():
        p = state['out']
        if p and (p / SUMMARY_NAME).is_file():
            if os.name == 'nt': os.startfile(str(p))
            else:
                launcher = 'open' if sys.platform == 'darwin' else 'xdg-open'
                if shutil.which(launcher): subprocess.Popen([launcher, str(p)])
                else: messagebox.showinfo('報告位置', str(p))
        else: messagebox.showinfo('報告位置', '尚未執行檢查。')
    ttk.Button(frame, text='開啟最近的報告資料夾', command=open_report).pack(anchor='e', pady=5)
    def pulse():
        while not q.empty():
            kind, value = q.get_nowait()
            if kind == 'log': append(value)
            else:
                state['busy'] = False
                for b in buttons: b.state(['!disabled'])
        win.after(100, pulse)
    def close():
        if state['busy']:
            messagebox.showinfo('工作進行中', '請先結束遊戲或等驗收完成。'); return
        win.destroy()
    win.protocol('WM_DELETE_WINDOW', close)
    pulse(); win.mainloop()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=MODES, nargs='?')
    p.add_argument('--sdk', type=Path, help='已解壓的 Ren’Py SDK 資料夾')
    p.add_argument('--output', type=Path, help='倉庫外尚不存在、上一層存在的輸出資料夾')
    p.add_argument('--revision', type=Path, help='作者工作台匯出的 JSON/HTML（選填，不覆寫原稿）')
    args = p.parse_args(argv)
    if not args.mode:
        if args.sdk or args.output or args.revision: p.error('指定參數時請同時選擇模式。')
        gui(); return 0
    if not args.output: p.error('請指定 --output 新資料夾。')
    try:
        result = Workflow(args.mode, args.output, args.sdk, args.revision).run()
    except (ValueError, OSError) as exc:
        print('FAIL: ' + str(exc), file=sys.stderr); return 1
    return 0 if result['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
