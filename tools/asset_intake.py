"""Offline, explicit candidate intake; never activates game assets or approves releases."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import struct
import tempfile
import unicodedata
import wave
import zipfile

from check_assets import FIELDS, png_size, webp_size, check_ogg, check_media
from build_catalog import verify_catalog

ROOT = Path(__file__).resolve().parents[1]
MEDIA = {'.png', '.webp', '.jpg', '.jpeg', '.psd', '.wav', '.ogg', '.mp4'}
MAX_FILES = 2000
MAX_FILE_BYTES = 256 * 1024**2
MAX_TOTAL_BYTES = 2 * 1024**3
MAX_PIXELS = 60_000_000
CONSENT = '確認僅匯入待審候選；不核准引擎或發行'
BATCH = re.compile(r'[a-z][a-z0-9_]{0,31}\Z')
RESERVED = re.compile(r'(?i)(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')


def read_json(path):
    if not path.is_file() or path.stat().st_size > 32 * 1024**2:
        raise ValueError('JSON 缺失或超過 32 MiB')
    return json.loads(path.read_bytes())


def safe_name(name):
    if not isinstance(name, str) or not name or len(name) > 512:
        raise ValueError('無效或過長交件路徑')
    parts = name.split('/')
    if any(not part or part in ('.', '..') or len(part) > 200 or part[-1] in (' ', '.')
           or RESERVED.match(part) or re.search(r'[\\:<>"|?*\x00-\x1f\x7f]', part)
           or unicodedata.normalize('NFC', part) != part for part in parts):
        raise ValueError('不安全或非 NFC 交件路徑：' + name)
    return name


def overlap(a, b):
    return a == b or a.is_relative_to(b) or b.is_relative_to(a)


def safe_repo_file(root, rel):
    safe_name(rel)
    path = root
    for part in PurePosixPath(rel).parts:
        path = path / part
        if path.is_symlink():
            raise ValueError('倉庫內不接受符號連結：' + rel)
    if not path.resolve().is_relative_to(root):
        raise ValueError('倉庫路徑逃逸')
    return path


def inventory(root):
    path = safe_repo_file(root, 'docs/assets.csv')
    raw = path.read_bytes()
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError('素材清單欄位不符')
    rows = list(reader)
    ids, paths, hashes = set(), set(), {}
    for r in rows:
        if None in r or None in r.values() or r['id'] in ids:
            raise ValueError('既有素材清單無效或 ID 重複')
        ids.add(r['id'])
        rel = r['路徑']
        if not rel:
            continue
        if rel.casefold() in paths:
            raise ValueError('既有素材路徑重複')
        paths.add(rel.casefold())
        file = safe_repo_file(root, rel)
        if not file.is_file():
            raise ValueError('既有素材缺件：' + rel)
        hashes.setdefault(file_hash(file), []).append(r['id'])
    return raw, rows, ids, paths, hashes


def jpeg_size(data):
    if not data.startswith(b'\xff\xd8') or not data.endswith(b'\xff\xd9'):
        raise ValueError('JPEG 缺頭尾')
    i = 2
    while i < len(data) - 4:
        if data[i] != 255:
            raise ValueError('JPEG 標記失效')
        while i < len(data) and data[i] == 255:
            i += 1
        if i >= len(data):
            break
        marker = data[i]
        i += 1
        if marker == 0xDA:
            break
        if marker == 0x01 or 0xD0 <= marker <= 0xD7:
            continue
        if i + 2 > len(data):
            break
        length = int.from_bytes(data[i:i+2], 'big')
        if length < 2 or i + length > len(data):
            raise ValueError('JPEG 標記長度錯誤')
        if marker in (0xC0,0xC1,0xC2,0xC3,0xC5,0xC6,0xC7,0xC9,0xCA,0xCB,0xCD,0xCE,0xCF):
            if length < 8:
                raise ValueError('JPEG SOF 過短')
            height, width = struct.unpack_from('>HH', data, i+3)
            return width, height
        i += length
    raise ValueError('JPEG 無法量測尺寸')


def mp4_boxes(data, start=0, end=None):
    """Read ISO BMFF box boundaries, without decoding or touching mdat."""
    end = len(data) if end is None else end
    count=0
    while start < end:
        count+=1
        if count>20000:
            raise ValueError('MP4 容器區塊數過多')
        if end-start < 8:
            raise ValueError('MP4 區塊頭不完整')
        length, kind = struct.unpack_from('>I4s',data,start)
        header = 8
        if length == 1:
            if end-start < 16:
                raise ValueError('MP4 64-bit 區塊頭不完整')
            length = struct.unpack_from('>Q',data,start+8)[0]
            header = 16
        elif length == 0:
            length = end-start
        if kind == b'uuid':
            header += 16
        if length < header or length > end-start:
            raise ValueError('MP4 區塊長度錯誤')
        yield kind, start+header, start+length
        start += length


def mp4_info(data):
    top = list(mp4_boxes(data))
    if not top or top[0][0] != b'ftyp' or not any(kind==b'mdat' and end>p for kind,p,end in top):
        raise ValueError('MP4 缺類型或媒體資料')
    movie = [item for item in top if item[0]==b'moov']
    if len(movie)!=1:
        raise ValueError('MP4 缺唯一 moov 容器')
    _,p,end=movie[0]
    children=list(mp4_boxes(data,p,end))
    headers=[item for item in children if item[0]==b'mvhd']
    if len(headers)!=1:
        raise ValueError('MP4 缺唯一 mvhd')
    _,p,end=headers[0]
    version=data[p] if p<end else -1
    if version==0 and end-p>=20:
        rate,duration=struct.unpack_from('>II',data,p+12)
    elif version==1 and end-p>=32:
        rate,duration=struct.unpack_from('>IQ',data,p+20)
    else:
        raise ValueError('MP4 mvhd 無效')
    if not rate or not duration or duration > rate*24*60*60:
        raise ValueError('MP4 時長異常')
    video_dims=[]
    for kind,p,end in children:
        if kind!=b'trak':
            continue
        track=list(mp4_boxes(data,p,end))
        video=False
        for typ,mp,me in track:
            if typ==b'mdia':
                for t,hp,he in mp4_boxes(data,mp,me):
                    if t==b'hdlr' and he-hp>=12 and data[hp+8:hp+12]==b'vide':
                        video=True
        if not video:
            continue
        tkhd=[item for item in track if item[0]==b'tkhd']
        if len(tkhd)!=1:
            raise ValueError('MP4 視訊缺唯一 tkhd')
        _,tp,te=tkhd[0]
        version=data[tp] if tp<te else -1
        required=84 if version==0 else 96 if version==1 else 0
        if not required or te-tp<required:
            raise ValueError('MP4 tkhd 內容不足')
        width,height=struct.unpack_from('>II',data,tp+required-8)
        width,height=width>>16,height>>16
        if not width or not height or width*height>MAX_PIXELS:
            raise ValueError('MP4 視訊軌顯示尺寸異常')
        video_dims.append((width,height))
    if not video_dims:
        raise ValueError('MP4 未找到可辨識視訊軌')
    width,height=video_dims[0]
    return {'category':'試演影片','spec':f'{width}x{height} MP4 {duration/rate:.4f}s',
            'width':width,'height':height,'duration_seconds':round(duration/rate,4),
            'check':'MP4 容器、首視訊軌顯示尺寸及總時長；未解碼影音，待實際試播'}


def ogg_crc_table():
    table=[]
    for i in range(256):
        value=i<<24
        for _ in range(8):
            value=((value<<1)^0x04c11db7 if value&0x80000000 else value<<1)&0xffffffff
        table.append(value)
    return table


OGG_CRC_TABLE=ogg_crc_table()


def ogg_crc(page):
    crc=0
    for i,value in enumerate(page):
        if 22<=i<26:
            value=0
        crc=((crc<<8)&0xffffffff)^OGG_CRC_TABLE[((crc>>24)&255)^value]
    return crc


def ogg_pages(data):
    """Verify page boundaries and one non-chained stream, not Vorbis payload decoding."""
    pos=0
    sequence=0
    serial=None
    eos=False
    continuation=False
    while pos<len(data):
        if sequence>100000:
            raise ValueError('OGG 頁次過多')
        if len(data)-pos<27 or data[pos:pos+5]!=b'OggS\x00' or eos:
            raise ValueError('OGG 頁結構錯誤、缺頭或非單一串流')
        flags=data[pos+5]
        stream,page=struct.unpack_from('<II',data,pos+14)
        if serial is None:
            serial=stream
        if stream!=serial or page!=sequence or flags&~7 or (bool(flags&2)!=(sequence==0)) or bool(flags&1)!=continuation:
            raise ValueError('OGG 串流／頁次不一致')
        count=data[pos+26]
        packet=pos+27+count
        if packet>len(data):
            raise ValueError('OGG 分段表不完整')
        end=packet+sum(data[pos+27:packet])
        if end>len(data):
            raise ValueError('OGG 封包越界')
        crc=struct.unpack_from('<I',data,pos+22)[0]
        if ogg_crc(memoryview(data)[pos:end])!=crc:
            raise ValueError('OGG 頁 CRC 錯誤')
        if count:
            continuation=data[packet-1]==255
        eos=bool(flags&4)
        if eos and continuation:
            raise ValueError('OGG 結尾封包不完整')
        sequence+=1
        pos=end
    if not eos:
        raise ValueError('OGG 缺末頁')

def media_info(data, extension):
    """Existing repo rules are applied again to staged files; header/structure only, not artistic review."""
    size = None
    if extension == '.png':
        size = png_size(data)
        detail = 'PNG' + (' RGBA' if data[25] == 6 else '')
        kind = '待分類圖像'
    elif extension == '.webp':
        size = webp_size(data)
        detail, kind = 'WebP', '待分類圖像'
    elif extension in ('.jpg', '.jpeg'):
        size = jpeg_size(data)
        detail, kind = 'JPEG', '待分類圖像'
    elif extension == '.psd':
        if len(data) < 26 or data[:6] != b'8BPS\x00\x01':
            raise ValueError('PSD 檔頭錯誤')
        channels, height, width, depth, mode = struct.unpack_from('>HIIHH', data, 12)
        if (channels, depth, mode) != (4, 8, 3):
            raise ValueError('PSD 需 8-bit RGBA')
        size, detail, kind = (width, height), '8-bit RGBA PSD（未解碼圖層）', '原始工程'
    elif extension == '.wav':
        with wave.open(io.BytesIO(data)) as stream:
            ch, rate, bits, frames = stream.getnchannels(), stream.getframerate(), stream.getsampwidth()*8, stream.getnframes()
            if ch not in (1,2) or rate != 48000 or bits != 24 or not frames or len(stream.readframes(frames)) != frames*ch*3:
                raise ValueError('WAV 需完整 48kHz / 24-bit 單聲道或立體聲 PCM')
        return {'category':'聲音候選','spec':f'48kHz / 24-bit WAV {frames/rate:.4f}s ' + ('單聲道' if ch==1 else '立體聲'),
                'duration_seconds':round(frames/rate,4),'channels':ch,'sample_rate':rate,'check':'WAV 帶完整 PCM 資料，待聽審'}
    elif extension == '.ogg':
        check_ogg(data, '')
        ogg_pages(data)
        start = 27 + data[26]
        ch, rate = struct.unpack_from('<BI', data, start+11)
        last = data.rfind(b'OggS')
        granule = struct.unpack_from('<Q', data, last+6)[0]
        if not 0 < granule <= 24*60*60*rate:
            raise ValueError('OGG 最末頁時長異常')
        return {'category':'聲音候選','spec':f'48kHz / Vorbis OGG {granule/rate:.4f}s ' + ('單聲道' if ch==1 else '立體聲'),
                'duration_seconds':round(granule/rate,4),'channels':ch,'sample_rate':rate,'check':'OGG 頭尾、單一串流頁結構／CRC 及採樣資訊，未完整解碼，待聽審'}
    elif extension == '.mp4':
        return mp4_info(data)
    else:
        raise ValueError('不支援的媒體類型')
    if min(size) < 1 or size[0]*size[1] > MAX_PIXELS:
        raise ValueError('像素數異常或超過 6000 萬')
    return {'category':kind,'spec':f'{size[0]}x{size[1]} {detail}','width':size[0],'height':size[1],
            'check':'圖片結構／尺寸核對，未全量解碼，待視覺審查'}


def member_files(package):
    """Yield sorted safe path and bytes (no external extraction). Reject collisions & symlinks globally."""
    if package.is_file():
        if package.suffix.lower() != '.zip':
            raise ValueError('請提供 ZIP 或解壓縮資料夾')
        with zipfile.ZipFile(package) as z:
            members = list(z.infolist())
            if len(members) > MAX_FILES:
                raise ValueError('ZIP 項目超過上限')
            names, files = set(), []
            total = 0
            for m in members:
                name = safe_name(m.filename.rstrip('/') if m.is_dir() else m.filename)
                folded = name.casefold()
                if folded in names:
                    raise ValueError('ZIP 交件路徑重複：' + name)
                names.add(folded)
                if m.flag_bits & 1 or stat.S_IFMT(m.external_attr >> 16) not in (0, stat.S_IFREG, stat.S_IFDIR):
                    raise ValueError('ZIP 有加密、符號連結或特殊項目：' + name)
                if m.is_dir():
                    continue
                total += m.file_size
                if total > MAX_TOTAL_BYTES or m.file_size > MAX_FILE_BYTES:
                    raise ValueError('ZIP 解壓大小超過安全上限')
                files.append((name, m))
            for name, m in sorted(files):
                if Path(name).suffix.lower() in MEDIA:
                    with z.open(m) as s:
                        data = s.read(MAX_FILE_BYTES+1)
                    if len(data) != m.file_size:
                        raise ValueError('ZIP 檔案長度異常：' + name)
                else:
                    data = None
                yield name, data
    elif package.is_dir():
        files, seen, total = [], set(), 0
        for p in package.rglob('*'):
            rel = safe_name(p.relative_to(package).as_posix())
            if rel.casefold() in seen:
                raise ValueError('資料夾路徑重複：' + rel)
            seen.add(rel.casefold())
            if len(seen) > MAX_FILES or p.is_symlink():
                raise ValueError('資料夾項目過多或包含符號連結')
            if p.is_dir():
                continue
            if not p.is_file():
                raise ValueError('不接受特殊檔案')
            n = p.stat().st_size
            total += n
            if n > MAX_FILE_BYTES or total > MAX_TOTAL_BYTES:
                raise ValueError('交件大小超過安全上限')
            files.append((rel,p,n))
        for rel,p,n in sorted(files):
            if p.is_symlink() or not p.resolve().is_relative_to(package):
                raise ValueError('來源路徑已變更')
            data = p.read_bytes() if p.suffix.lower() in MEDIA else None
            if data is not None and len(data) != n:
                raise ValueError('來源檔案已變更')
            yield rel, data
    else:
        raise ValueError('來源不存在')


def validate_batch(batch):
    if not BATCH.fullmatch(batch) or RESERVED.match(batch):
        raise ValueError('批次代碼使用小寫英數底線（如 a09_r2）')


def batch_dir(root, batch):
    validate_batch(batch)
    path = safe_repo_file(root, 'art/intake/' + batch)
    if path.exists():
        raise ValueError('同批次候選庫已存在，不覆寫；請使用新批次代碼')
    return path


def inspect(root, package, batch, output):
    root, package, output = (Path(p).resolve() for p in (root, package, output))
    batch_dir(root, batch)
    if overlap(root, output) or overlap(package, output) or overlap(root, package):
        raise ValueError('交件來源／審稿目錄必須彼此獨立且在倉庫外')
    if output.exists() or not output.parent.is_dir():
        raise ValueError('選擇尚不存在且上層資料夾已存在的審稿目錄')
    raw, rows, ids, paths, hashes = inventory(root)
    records, batch_hashes = [], {}
    output.mkdir()
    try:
        (output/'media').mkdir()
        for name,data in member_files(package):
            record = {'source':name,'status':'忽略','reason':'非支援媒體；不解包、不執行、不匯入'}
            if data is not None:
                ext = Path(name).suffix.lower()
                digest = sha(data)
                record.update({'sha256':digest,'bytes':len(data)})
                try:
                    meta = media_info(data, ext)
                    record.update(meta)
                    if digest in hashes:
                        record.update(status='重複',reason='既有清單 ID：'+ '、'.join(hashes[digest]))
                    elif digest in batch_hashes:
                        record.update(status='重複',reason='此批次同 SHA：'+ batch_hashes[digest])
                    else:
                        key = f'intake_{batch}_{digest[:20]}'
                        target = f'art/intake/{batch}/{key}{ext}'
                        if key in ids or target.casefold() in paths:
                            raise ValueError('目標 ID／路徑衝突')
                        preview = 'media/'+key+ext
                        file = output/preview
                        with file.open('xb') as h:
                            h.write(data)
                        check_media(file, {'id':key,'規格':meta['spec']})
                        batch_hashes[digest] = name
                        record.update(status='可審稿',reason='等待總監勾選「僅候選匯入」',id=key,preview=preview,target=target)
                except (ValueError, OSError, struct.error, EOFError, wave.Error) as e:
                    record.update(status='拒絕',reason=str(e))
            records.append(record)
        report = {'kind':'iwt-candidate-intake','schema':1,'batch':batch,'inventory_sha256':sha(raw),'files':records,
                  'engine_approved':False,'release_approved':False}
        manifest = json_bytes(report)
        (output/'manifest.json').write_bytes(manifest)
        template = (Path(__file__).with_name('asset_intake_review.html')).read_text(encoding='utf8')
        # JSON script encoding prevents markup injection from untrusted filenames.
        encoded = json.dumps(report,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
        (output/'review.html').write_text(template.replace('__IWT_MANIFEST_SHA__',sha(manifest)).replace('__IWT_REPORT_JSON__',encoded),encoding='utf8')
        return report
    except BaseException:
        shutil.rmtree(output)
        raise


def apply(root, review, plan_file):
    root, review, plan_file = (Path(p).resolve() for p in (root,review,plan_file))
    if overlap(root, review) or plan_file.is_relative_to(root):
        raise ValueError('請選倉庫外的審稿目錄及計畫')
    report = read_json(review/'manifest.json')
    plan = read_json(plan_file)
    manifest_hash = file_hash(review/'manifest.json')
    if (report.get('kind') != 'iwt-candidate-intake' or report.get('schema') != 1
         or plan.get('kind') != 'iwt-candidate-intake-plan' or plan.get('schema') != 1
         or plan.get('manifest_sha256') != manifest_hash or plan.get('batch') != report.get('batch')
         or plan.get('consent') != CONSENT or plan.get('engine_approved') is not False
         or plan.get('release_approved') is not False):
        raise ValueError('選件計畫與審稿清單不符，或缺少候選匯入明確同意')
    batch = report['batch']
    target_dir = batch_dir(root,batch)
    selected = plan.get('selected')
    if (not isinstance(selected,list) or not selected or len(selected)>MAX_FILES
        or any(not isinstance(key,str) for key in selected) or len(set(selected)) != len(selected)):
        raise ValueError('需明確勾選不重複的候選素材')
    available = {r['id']:r for r in report['files'] if r.get('status') == '可審稿'}
    if not all(key in available for key in selected):
        raise ValueError('選件含無效、重複或拒絕項目')
    csv_path = safe_repo_file(root,'docs/assets.csv')
    lock = safe_repo_file(root,'docs/.asset-intake.lock')
    if lock.exists():
        raise ValueError('另有候選匯入工作進行中；先確認無其他程序')
    # Lock coordinates this tool only; verify bytes immediately before the atomic CSV replacement.
    with lock.open('x',encoding='utf8') as h:
        h.write('IWT candidate intake only\n')
    temp = None
    moved = False
    csv_committed = False
    try:
        verify_catalog(root)  # includes check_assets; require a clean catalog before any writes
        raw, rows, ids, paths, known = inventory(root)
        if sha(raw) != report['inventory_sha256']:
            raise ValueError('素材清單已更新，重新掃描審稿')
        batch_dir(root,batch)
        temp = Path(tempfile.mkdtemp(prefix='.iwt-intake-',dir=root))
        staged = temp/'batch'
        staged.mkdir()
        adopted = []
        for key in sorted(selected):
            r = available[key]
            source_name = safe_name(r['source'])
            ext = Path(source_name).suffix.lower()
            digest = r.get('sha256','')
            if ext not in MEDIA or not re.fullmatch('[0-9a-f]{64}',digest) or key != f'intake_{batch}_{digest[:20]}':
                raise ValueError('候選 ID／檔名不合法')
            filename = key+ext
            rel = f'art/intake/{batch}/{filename}'
            source = review/'media'/filename
            if (r.get('preview') != 'media/'+filename or r.get('target') != rel or source.is_symlink()
                    or (review/'media').is_symlink() or not source.is_file() or not source.resolve().is_relative_to(review)):
                raise ValueError('審稿副本或候選路徑不一致')
            if not 0 < source.stat().st_size <= MAX_FILE_BYTES:
                raise ValueError('審稿副本大小異常')
            data = source.read_bytes()
            if sha(data) != digest or len(data) != r['bytes']:
                raise ValueError('審稿檔已被更動：'+source_name)
            if key in ids or rel.casefold() in paths or digest in known:
                raise ValueError('目標 ID、路徑或內容已存在：'+source_name)
            meta = media_info(data,ext)
            new = {'id':key,'類別':meta['category'],'審核':'待審','使用':'參考','路徑':rel,'規格':meta['spec'],
                   '場景或事件':'未指定（總監核定後另行安排）','備註':f'{batch}｜候選匯入（未核准引擎）｜原件：{source_name}'}
            with (staged/filename).open('xb') as h:
                h.write(data)
            check_media(staged/filename,new)
            rows.append(new)
            ids.add(key); paths.add(rel.casefold()); known[digest]=[key]
            adopted.append({'id':key,'path':rel,'source':source_name,'sha256':digest,'bytes':len(data)})
        receipt = {'kind':'iwt-candidate-intake-receipt','schema':1,'batch':batch,'manifest_sha256':manifest_hash,'files':adopted,
                   'consent':CONSENT,'engine_approved':False,'release_approved':False}
        (staged/'receipt.json').write_bytes(json_bytes(receipt))
        # Preserve original CSV bytes/format, append only new rows; existing field layout is untouched.
        out = io.StringIO(newline='')
        writer = csv.DictWriter(out,fieldnames=FIELDS,lineterminator='\n')
        writer.writerows(rows[-len(adopted):])
        next_raw = raw + (b'' if raw.endswith(b'\n') else b'\n') + out.getvalue().encode('utf8')
        new_csv = temp/'assets.csv'
        new_csv.write_bytes(next_raw)
        if csv_path.read_bytes() != raw:
            raise ValueError('素材清單已被其他工作更動')
        # Parent creation is confined and the default path is never game/.
        target_dir.parent.mkdir(parents=True,exist_ok=True)
        batch_dir(root,batch)
        staged.rename(target_dir)
        moved = True
        if csv_path.read_bytes() != raw:
            raise ValueError('素材清單已被其他工作更動')
        os.replace(new_csv,csv_path)
        csv_committed = True
        try:
            verify_catalog(root)
        except BaseException:
            if csv_path.read_bytes() == next_raw:
                rollback = temp/'rollback.csv'
                rollback.write_bytes(raw)
                os.replace(rollback,csv_path)
                csv_committed = False
            raise
        return receipt
    finally:
        if moved and not csv_committed:
            shutil.rmtree(target_dir)
        if temp is not None:
            shutil.rmtree(temp)
        lock.unlink()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='action', required=True)
    scan = sub.add_parser('inspect',help='建立倉庫外審稿目錄（唯讀倉庫）')
    scan.add_argument('package',type=Path)
    scan.add_argument('--batch',required=True)
    scan.add_argument('--output',type=Path,required=True)
    use = sub.add_parser('apply',help='套用總監匯出的候選選件計畫（不接入引擎）')
    use.add_argument('--review',type=Path,required=True)
    use.add_argument('--plan',type=Path,required=True)
    for entry in (scan,use):
        entry.add_argument('--source',type=Path,default=ROOT)
    a = p.parse_args(argv)
    try:
        result = inspect(a.source,a.package,a.batch,a.output) if a.action=='inspect' else apply(a.source,a.review,a.plan)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (OSError, ValueError, KeyError, TypeError, csv.Error, zipfile.BadZipFile, RuntimeError) as exc:
        print('FAIL 候選匯入：'+str(exc))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
