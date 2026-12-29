"""Stdlib preflight: source import hashes, corresponding inventory, and no engine promotion."""
from pathlib import Path
import csv
import hashlib
import json
ROOT=Path(__file__).resolve().parents[1]
def verify_source_import(root):
    records=json.loads((root/'art/source-import.json').read_text(encoding='utf-8'))
    paths={r['path'] for r in records}
    if len(records)!=148 or len(paths)!=148:
        raise ValueError("A01/A02/Sprites source manifest count")
    with (root/'docs/assets.csv').open(encoding='utf-8-sig',newline='') as f:
        inventory={r['路徑']:r for r in csv.DictReader(f)}
    media={'.psd','.png','.webp','.jpg','.jpeg','.ogg','.wav','.svg'}
    for row in records:
        p=root/row['path']
        if not p.resolve().is_relative_to(root) or not row['path'].startswith(('art/a01/','art/a02/','art/sprites/')):
            raise ValueError("source manifest path outside archive")
        b=p.read_bytes()
        if len(b)!=row['bytes'] or hashlib.sha256(b).hexdigest()!=row['sha256']:
            raise ValueError("source drift: "+row['path'])
        if p.suffix.lower() in media:
            if row['path'] not in inventory or inventory[row['path']]['使用']=='引擎':
                raise ValueError("source not inventoried or incorrectly promoted: "+row['path'])
    print("OK original A01/A02/Sprites 148 source files")
if __name__=='__main__':verify_source_import(ROOT)
