"""Stdlib integration tests for actual inspect/apply CLI and safety boundaries."""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import hashlib
import io
import json
import os
import struct
import subprocess
import sys
import wave
import zipfile
import zlib

from asset_intake import CONSENT, FIELDS, json_bytes, sha, media_info, ogg_crc
from build_catalog import ATLAS, render

ROOT=Path(__file__).resolve().parents[1]
TOOL=ROOT/'tools/asset_intake.py'


def png(color=40,width=2,height=2):
    def chunk(kind,data):
        return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data))
    pixels=(b'\0'+bytes([color,10,20,255])*width)*height
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>II5B',width,height,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(pixels))+chunk(b'IEND',b'')


def wav():
    data=io.BytesIO()
    with wave.open(data,'wb') as w:
        w.setnchannels(1);w.setsampwidth(3);w.setframerate(48000);w.writeframes(b'\0\0\0'*120)
    return data.getvalue()


def ogg_metadata_fixture():
    # Structure fixture only: payload is NOT a complete Vorbis stream; real playback is separate.
    def page(flags,sequence,granule,payload):
        header=b'OggS\0'+bytes([flags])+struct.pack('<QIII',granule,7,sequence,0)+bytes([1,len(payload)])
        data=bytearray(header+payload)
        struct.pack_into('<I',data,22,ogg_crc(data))
        return bytes(data)
    ident=b'\x01vorbis'+b'\0'*4+struct.pack('<BIiiiBB',2,48000,0,0,0,0xb8,1)
    return page(2,0,0,ident)+page(4,1,48000,b'fixture')


def mp4_metadata_fixture():
    # Structure fixture only: mdat payload is NOT a coded movie.
    def box(kind,data):
        return struct.pack('>I4s',8+len(data),kind)+data
    mvhd=bytearray(100);struct.pack_into('>II',mvhd,12,1000,1250)
    tkhd=bytearray(84);struct.pack_into('>II',tkhd,76,320<<16,240<<16)
    hdlr=bytearray(24);hdlr[8:12]=b'vide'
    moov=box(b'moov',box(b'mvhd',mvhd)+box(b'trak',box(b'tkhd',tkhd)+box(b'mdia',box(b'hdlr',hdlr))))
    return box(b'ftyp',b'isom'+b'\0'*12)+moov+box(b'mdat',b'fixture')


def media_structure_cases():
    ogg=ogg_metadata_fixture();meta=media_info(ogg,'.ogg')
    assert meta['channels']==2 and meta['duration_seconds']==1.0
    mp4=mp4_metadata_fixture();meta=media_info(mp4,'.mp4')
    assert (meta['width'],meta['height'],meta['duration_seconds'])==(320,240,1.25)
    cases=[(ogg[:-1]+b'x','.ogg'),(ogg[:-1],'.ogg'),(mp4[:-1],'.mp4'),
           (mp4.replace(b'vide',b'soun'),'.mp4')]
    for data,ext in cases:
        try:media_info(data,ext)
        except ValueError:pass
        else:raise AssertionError('malformed media metadata accepted: '+ext)

def fixture(root):
    (root/'docs').mkdir(parents=True)
    (root/'art/original').mkdir(parents=True)
    (root/'game/art').mkdir(parents=True)
    (root/'art/original/old.png').write_bytes(png(17))
    (root/'game/art/base.png').write_bytes(png(18))
    with (root/'docs/assets.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS,lineterminator='\n');w.writeheader()
        for key,use,path in [('old','參考','art/original/old.png'),('base','引擎','game/art/base.png')]:
            w.writerow(dict(zip(FIELDS,[key,'圖像','已完成',use,path,'2x2 PNG','測試','保留'])))
        for key in sorted(ATLAS):
            path=f'game/art/{key}.png'
            (root/path).write_bytes(png(100+len(key)))
            w.writerow(dict(zip(FIELDS,[key,'圖像','已完成','引擎',path,'2x2 PNG','測試','保留'])))
    # Production generator writes canonical LF bytes on every OS.
    (root/'game/catalog.rpy').write_bytes(render(root).encode('utf8'))


def command(root,*args,ok=True):
    result=subprocess.run([sys.executable,str(TOOL),*map(str,args),'--source',str(root)],capture_output=True,text=True,encoding='utf8')
    assert (result.returncode==0)==ok,(result.returncode,result.stdout,result.stderr)
    return json.loads(result.stdout) if ok else result.stdout


def plan(review,report,path,selected=None,**changes):
    p={'kind':'iwt-candidate-intake-plan','schema':1,'batch':report['batch'],
       'manifest_sha256':sha((review/'manifest.json').read_bytes()),
       'selected':selected if selected is not None else [r['id'] for r in report['files'] if r['status']=='可審稿'],
       'consent':CONSENT,'engine_approved':False,'release_approved':False}
    p.update(changes)
    path.write_bytes(json_bytes(p))


def main():
    media_structure_cases()
    with TemporaryDirectory(prefix='iwt-intake-test-') as t:
        base=Path(t);root=base/'repo';fixture(root)
        old_csv=(root/'docs/assets.csv').read_bytes();catalog=(root/'game/catalog.rpy').read_bytes()
        pack=base/'test.zip'
        with zipfile.ZipFile(pack,'w') as z:
            for name,data in [('first/01_場景.png',png(43)),('other/duplicate.png',png(43)),
                              ('old.png',png(17)),('sounds/sfx.wav',wav()),
                              ('invalid.png',b'not a png'),('run.py',b'raise RuntimeError("do not execute")'),
                              ('a.svg',b'<svg><script>alert(1)</script></svg>')]:
                z.writestr(name,data)
        rev=base/'review';report=command(root,'inspect',pack,'--batch','a09','--output',rev)
        states={r['source']:r['status'] for r in report['files']}
        assert states=={'a.svg':'忽略','first/01_場景.png':'可審稿','invalid.png':'拒絕','old.png':'重複',
                        'other/duplicate.png':'重複','run.py':'忽略','sounds/sfx.wav':'可審稿'}
        assert not (root/'art/intake').exists() and (root/'docs/assets.csv').read_bytes()==old_csv
        assert (rev/'review.html').is_file() and len(list((rev/'media').iterdir()))==2
        approved=[r for r in report['files'] if r['status']=='可審稿']
        assert approved[0]['width']==2 and approved[1]['channels']==1 and approved[1]['sample_rate']==48000
        # Refuse absent approval, forged formal approval, invalid selected ID, tampered preview, stale manifest, stale asset list.
        pl=base/'plan.json'
        for changes in [{'consent':''},{'engine_approved':True},{'release_approved':True},{'manifest_sha256':'0'*64},{'selected':['forged']},{'selected':[]}]:
            plan(rev,report,pl,**changes)
            command(root,'apply','--review',rev,'--plan',pl,ok=False)
            assert (root/'docs/assets.csv').read_bytes()==old_csv and not (root/'art/intake/a09').exists()
        plan(rev,report,pl)
        altered=rev/approved[0]['preview'];original=altered.read_bytes();altered.write_bytes(png(44))
        command(root,'apply','--review',rev,'--plan',pl,ok=False)
        altered.write_bytes(original)
        (root/'docs/assets.csv').write_bytes(old_csv.replace('保留'.encode(),'仍保留'.encode()))
        command(root,'apply','--review',rev,'--plan',pl,ok=False)
        (root/'docs/assets.csv').write_bytes(old_csv)
        result=command(root,'apply','--review',rev,'--plan',pl)
        assert len(result['files'])==2 and result['engine_approved'] is False and result['release_approved'] is False
        assert (root/'game/catalog.rpy').read_bytes()==catalog and (root/'game/art/base.png').read_bytes()==png(18)
        assert (root/'docs/assets.csv').read_bytes().startswith(old_csv)
        rows=list(csv.DictReader((root/'docs/assets.csv').open(encoding='utf8')))
        candidates=[r for r in rows if r['id'].startswith('intake_')]
        assert len(candidates)==2 and all(r['審核']=='待審' and r['使用']=='參考' for r in candidates)
        for item in result['files']:
            assert hashlib.sha256((root/item['path']).read_bytes()).hexdigest()==item['sha256']
        before=(root/'docs/assets.csv').read_bytes()
        command(root,'apply','--review',rev,'--plan',pl,ok=False)
        assert (root/'docs/assets.csv').read_bytes()==before
        # Unsafe ZIP paths reject entire transaction before any review remains.
        for entries in [[('../outside.png',png())],[('C:/file.png',png())],[('Foo.png',png()),('foo.PNG',png(44))],[('NUL.png',png())]]:
            unsafe=base/'unsafe.zip'
            with zipfile.ZipFile(unsafe,'w') as z:
                for name,content in entries:z.writestr(name,content)
            out=base/'unsafe-review'
            command(root,'inspect',unsafe,'--batch','bad','--output',out,ok=False)
            assert not out.exists() and not (base/'outside.png').exists()
        unsafe=base/'symlink.zip'
        with zipfile.ZipFile(unsafe,'w') as z:
            info=zipfile.ZipInfo('fake.png');info.create_system=3;info.external_attr=0o120777<<16
            z.writestr(info,'../outside.png')
        command(root,'inspect',unsafe,'--batch','bad','--output',base/'sym-review',ok=False)
        assert not (base/'sym-review').exists()
        folder=base/'folder';folder.mkdir();(folder/'new.png').write_bytes(png(92))
        command(root,'inspect',folder,'--batch','a10','--output',root/'review',ok=False)
        assert not (root/'review').exists()
        folder_rev=base/'folder-review';folder_report=command(root,'inspect',folder,'--batch','a10','--output',folder_rev)
        assert len(folder_report['files'])==1 and folder_report['files'][0]['status']=='可審稿'
        assert not (root/'art/intake/a10').exists() and (root/'docs/assets.csv').read_bytes()==before
        # Source-folder symlink if OS permits it; no traversal or stale review folder.
        try:(folder/'link.png').symlink_to(folder/'new.png')
        except OSError:pass
        else:
            command(root,'inspect',folder,'--batch','a11','--output',base/'link-review',ok=False)
            assert not (base/'link-review').exists()
    print('OK candidate intake: ZIP/folder, PNG/WAV, MP4 structure, OGG CRC, byte dedup, unsupported rejection, explicit plan, replay/tamper/stale/unsafe paths, append-only candidate catalog.')


if __name__=='__main__':main()
