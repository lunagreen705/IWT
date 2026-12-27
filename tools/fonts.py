"""Reassemble the source font, or recreate the development subset with fontTools."""
from pathlib import Path
from hashlib import sha256
import io
import sys

ROOT = Path(__file__).resolve().parents[1]
NAME = "NotoSansMonoCJKtc-Regular.otf"
FULL = "b0447098f8d73b91235083f3d8ff5f7c79e9ad0f98020d8eb391514318ba5b9b"
FONTDIRS = [ROOT / 'game/fonts', *sorted((ROOT / 'renpy').glob('*/game/fonts'))]


def original():
    data = b''.join((ROOT / 'vendor/noto' / (NAME + '.part' + str(i))).read_bytes() for i in (0, 1))
    if sha256(data).hexdigest() != FULL:
        raise ValueError('完整字型驗證失敗')
    return data


def compact(data):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    font = TTFont(io.BytesIO(data), recalcTimestamp=False)
    opts = subset.Options()
    opts.name_IDs = ['*']
    opts.name_languages = ['*']
    opts.layout_features = ['*']
    chars = set(range(32, 0x250))
    for lo, hi in ((0x2000, 0x2700), (0x3000, 0x3200), (0x4e00, 0xa000), (0xff00, 0xfff0)):
        chars.update(range(lo, hi))
    for p in [*ROOT.rglob('*.md'), *ROOT.rglob('*.rpy')]:
        chars.update(map(ord, p.read_text(encoding='utf-8')))
    sub = subset.Subsetter(options=opts)
    sub.populate(unicodes=sorted(chars))
    sub.subset(font)
    names = {1: 'IWT Mono TC', 3:'IWTMonoTC-Regular-01', 4:'IWT Mono TC Regular', 6:'IWTMonoTC-Regular'}
    for rec in font['name'].names:
        if rec.nameID in names:
            rec.string = names[rec.nameID].encode(rec.getEncoding())
    cff = font['CFF '].cff
    top = cff.topDictIndex[0]
    cff.fontNames[0] = names[6]
    top.FamilyName = names[1]
    top.FullName = names[4]
    if hasattr(top, 'FDArray'):
        for i, fd in enumerate(top.FDArray):
            fd.FontName = names[6] + '-' + str(i)
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()


if __name__ == '__main__':
    full = original()
    if sys.argv[1:] == ['--restore']:
        # Restore only the known copies and never replace a locally modified font.
        allowed = {FULL, (ROOT / 'vendor/noto/subset.sha256').read_text().strip()}
        for folder in FONTDIRS:
            file = folder / NAME
            if file.exists() and sha256(file.read_bytes()).hexdigest() not in allowed:
                raise SystemExit('本機字型有變更，停止覆寫 ' + str(file))
        for folder in FONTDIRS:
            (folder / NAME).write_bytes(full)
        print('已還原原始字型。')
    elif sys.argv[1:] == ['--subset']:
        out = compact(full)
        for folder in FONTDIRS:
            (folder / NAME).write_bytes(out)
        (ROOT / 'vendor/noto/subset.sha256').write_text(sha256(out).hexdigest() + '\n')
        print('Development font:', len(out), 'bytes')
    else:
        print('Source SHA-256:', sha256(full).hexdigest())
        print('python3 tools/fonts.py --restore    還原五份原始字型')
        print('python3 tools/fonts.py --subset     重製開發字型，需 fontTools')
