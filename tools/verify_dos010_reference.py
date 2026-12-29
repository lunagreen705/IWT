"""Verify the preserved DOS 0.10 web source ZIP without extracting or executing it.

This is reference verification only, never an asset adoption or approval tool.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'docs/dos-010-source-manifest.json'
MAX_ARCHIVE = 32 * 1024 * 1024
MAX_MEMBER = 8 * 1024 * 1024


def compact_hash(obj):
    return sha256(json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).hexdigest()


def checked_manifest(root):
    from dos_010 import load_opening
    m = json.loads((root / 'docs/dos-010-source-manifest.json').read_text(encoding='utf-8'))
    if m.get('schema') != 1 or m.get('kind') != 'iwt-dos010-reference':
        raise ValueError('invalid DOS source manifest')
    rows = m['members']
    index = {r['path']:r for r in rows}
    if len(index) != len(rows) or len(rows) != 67:
        raise ValueError('reference member count or duplicate mismatch')
    for name, row in index.items():
        path=PurePosixPath(name)
        if path.is_absolute() or '..' in path.parts or path.as_posix()!=name or '\\' in name or not 0 < row['bytes'] <= MAX_MEMBER:
            raise ValueError('invalid source member name or size')
        if len(row['sha256']) != 64 or any(c not in '0123456789abcdef' for c in row['sha256']):
            raise ValueError('invalid source digest')
    opening = load_opening(root)
    if opening is None or compact_hash(opening['pages']) != m['openingSha256'] or opening['source']['zipSha256'] != m['archiveSha256'] or opening['source']['sourceJsSha256'] != index['source.js']['sha256'] or opening['source']['legacyBlob'] != m['legacyBlob'] or opening['source']['legacyRef'] != m['legacyRef']:
        raise ValueError('the active DOS opening differs from the verified reference')
    # The two chapter hashes document the source at the instant of synchronization;
    # later approved author revisions must remain possible, not be blocked by history.
    return m, index


def verify(root, archive=None):
    m,index = checked_manifest(root)
    if archive is None:
        return 'DOS 0.10 tracked manifest and active 72-page opening verified (archive not supplied)'
    archive = Path(archive)
    if archive.stat().st_size > MAX_ARCHIVE or archive.stat().st_size != m['archiveBytes']:
        raise ValueError('source ZIP size mismatch')
    if sha256(archive.read_bytes()).hexdigest() != m['archiveSha256']:
        raise ValueError('source ZIP SHA-256 mismatch; select exact original version')
    with zipfile.ZipFile(archive) as z:
        members=[i for i in z.infolist() if not i.is_dir()]
        if len(members)!=len(index) or set(i.filename for i in members)!=set(index):
            raise ValueError('reference ZIP member set mismatch')
        for i in members:
            row=index[i.filename]
            if i.file_size != row['bytes'] or i.file_size > MAX_MEMBER or sha256(z.read(i)).hexdigest()!=row['sha256']:
                raise ValueError('member bytes/hash mismatch: '+i.filename)
        # JSON arrays only; no JavaScript eval or path extraction.
        source=z.read('source.js').decode('utf-8')
        import re
        opening_match=re.fullmatch(r'\s*const script010\s*=\s*(\[.*?\])\s*;\s*const parts\s*=\s*(\[.*\])\s*;?\s*',source,re.S)
        if not opening_match:
            raise ValueError('unexpected source.js layout')
        pages, chapters = (json.loads(t) for t in opening_match.groups())
        if compact_hash(pages)!=m['openingSha256'] or [compact_hash(c) for c in chapters]!=m['chapterSha256']:
            raise ValueError('web source manuscript mismatch')
    return f'DOS 0.10 source ZIP, {len(index)} members, 72 pages and 2 chapter digests verified'


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path,nargs='?')
    args=p.parse_args()
    print(verify(ROOT,args.archive))
