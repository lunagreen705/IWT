"""Private sprite review: technical PNG fixtures, no production art or uploads."""
import hashlib,json,struct,tempfile,zlib
from pathlib import Path
from sprite_variant_review import ROOT,review,save_report,inspect
from studio import command

def png(path,rect=(12,6,35,55),rgb=(150,110,100),w=64,h=64,opaque=False):
    def chunk(kind,data):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
    data=b''.join(b'\0'+b''.join(bytes((*rgb,255 if opaque or rect[0]<=x<rect[2] and rect[1]<=y<rect[3] else 0)) for x in range(w)) for y in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(data))+chunk(b'IEND',b''))
with tempfile.TemporaryDirectory() as t:
    root=Path(t);source=root/'source';(source/'docs').mkdir(parents=True);(source/'art').mkdir();candidate=root/'candidate';candidate.mkdir()
    base=source/'art/base.png';png(base);catalog=source/'docs/assets.csv';catalog.write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\nspr_vera_01,立繪,已完成,待接入,art/base.png,RGBA,Vera,fixture\n',encoding='utf8')
    before={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in (base,catalog)}
    png(candidate/'aligned.png',rgb=(100,110,150));png(candidate/'shifted.png',rect=(12,6,35,62));png(candidate/'opaque.png',opaque=True);png(candidate/'pose.png',rect=(12,6,35,62));png(candidate/'portrait.png',rect=(12,6,35,35),h=40)
    (candidate/'duplicate.png').write_bytes((candidate/'aligned.png').read_bytes());(candidate/'broken.png').write_bytes((candidate/'aligned.png').read_bytes()[:-1])
    def e(id,path,kind='expression',role='vera',**kwargs):return dict(id=id,path=path,role=role,kind=kind,intent='Non-canon test',motherSha256=before[base],**kwargs)
    rows=[e('aligned','aligned.png'),e('shifted','shifted.png'),e('opaque','opaque.png'),e('pose','pose.png','pose'),e('portrait','portrait.png','portrait'),e('duplicate','duplicate.png'),e('broken','broken.png')]
    report=review(source,candidate,{'kind':'iwt-sprite-review-v1','entries':rows})
    by={e['id']:e for e in report['entries']}
    assert report['technicalPassed']==4,report
    assert by['aligned']['delta']['anchorY']==0 and by['aligned']['delta']['silhouetteChangedFraction']==0
    assert any('錨點' in x for x in by['shifted']['errors'])
    assert any('透明' in x for x in by['opaque']['errors'])
    assert by['pose']['technicalReady'] and any('獨立配置' in x for x in by['pose']['warnings'])
    assert by['portrait']['technicalReady'] and by['portrait']['delta'] is None
    assert any('相同' in x for x in by['duplicate']['warnings'])
    assert by['broken']['errors']
    assert not report['artApproved'] and not report['uploadAllowed'] and not report['engineAdopted']
    assert before=={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in before}
    assert not any(x.is_file() for x in source.rglob('*') if x not in before)
    changed=dict(rows[0],motherSha256='0'*64);assert review(source,candidate,{'kind':'iwt-sprite-review-v1','entries':[changed]})['technicalPassed']==0
    for illegal in [dict(rows[0],path='../source/art/base.png'),dict(rows[0],id='spr_vera_01')]:
        try:review(source,candidate,{'kind':'iwt-sprite-review-v1','entries':[illegal]})
        except ValueError:pass
        else:raise AssertionError('unsafe path or ID accepted')
    bad=(candidate/'badcrc.png');raw=bytearray((candidate/'aligned.png').read_bytes());raw[20]^=1;bad.write_bytes(raw)
    try:inspect(bad)
    except ValueError as e:assert 'CRC' in str(e)
    else:raise AssertionError('corrupted chunk accepted')
    output=root/'report.json';save_report(source,candidate,output,report);assert json.loads(output.read_text())==report
    for bad_out in [output,source/'report.json',candidate/'report.json']:
        try:save_report(source,candidate,bad_out,report)
        except (ValueError,FileExistsError):pass
        else:raise AssertionError('unsafe report output')
    assert command('sprite_review')[-1].endswith('sprite_review_gui.py')
# When the complete checkout is available, exercise a real approved mother
# without uploading or changing it. A private copy is explicitly a duplicate.
if (ROOT/'art/design/approved/vera-base.png').is_file():
    import shutil
    with tempfile.TemporaryDirectory() as t:
        root=Path(t);shutil.copyfile(ROOT/'art/design/approved/vera-base.png',root/'copy.png')
        real=review(ROOT,root,{'kind':'iwt-sprite-review-v1','entries':[dict(id='qa_duplicate',role='vera',kind='expression',path='copy.png',intent='Technical duplicate test only')]})
        assert real['technicalPassed']==1 and any('與母圖相同' in msg for msg in real['entries'][0]['warnings'])
        assert not real['uploadAllowed']
print('OK private sprite review: alpha, exact anchors, pose/portrait, CRC, duplicates, mother fingerprint, confinement, no source writes.')
