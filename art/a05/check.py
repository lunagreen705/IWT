"""Validate every RGBA reconstruction. Requires Pillow, no network."""
import hashlib
import json
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parent
cast = json.loads((root/'cast.js').read_text('utf-8').split('=', 1)[1].strip().rstrip(';'))
choices = [('123456789','12349'), ('1345679','1246'), ('1234679','139'),
           ('123689','123689'), ('12349',''), ('12789','1234689')]
assert [a['id'] for a in cast] == 'nora vera mila laurent gideon aurelia'.split()
total = 0
for actor, choice in zip(cast, choices):
    images = {}
    for f in actor['frames']:
        k = f['key']
        assert k not in images
        if 'portrait' in f:
            assert Image.open(root/f['portrait']).size == (134,134)
        if 'file' in f:
            im = Image.open(root/f['file']).convert('RGBA')
        else:
            im = images[f['parent']].copy()
            x,y,w,h = f['rect']
            patch = Image.open(root/f['patch']).convert('RGBA')
            assert patch.size == (w,h) and 0 <= x <= 1024-w and 0 <= y <= 1536-h
            im.paste(patch, (x,y))
        assert im.size == ((134,134) if f.get('onlyHead') else (1024,1536))
        assert hashlib.sha256(im.tobytes()).hexdigest() == f['rgba'], (actor['id'],k)
        images[k] = im
    expected = {'A01-pose'} | {f'A0{i}-0{n}' for i,ns in enumerate(choice,1) for n in ns}
    assert {k for k in images if k.startswith('A0')} == expected
    total += len(images)
    print(actor['id'],len(images))
assert total == 94
print('OK', total)
