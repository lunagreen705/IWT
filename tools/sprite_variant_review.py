"""Read-only offline sprite variant review. Never copies, generates, uploads or approves art."""
import argparse,csv,hashlib,json,re,struct,zlib
from pathlib import Path
from build_rehearsal import ROOT,confined,decode_png_alpha,alpha_bounds_from_plane
ROLES=('nora','vera','mila','laurent','gideon','aurelia')
KINDS=('expression','pose','outfit','portrait')
MAX_BYTES=20*1024*1024

def sha(data):return hashlib.sha256(data).hexdigest()

def inspect(path):
    if path.stat().st_size>MAX_BYTES:raise ValueError('PNG 超過 20 MiB')
    raw=path.read_bytes()
    if raw[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('不是 PNG')
    offset=8;seen=set();ended=False
    while offset+12<=len(raw):
        length=struct.unpack_from('>I',raw,offset)[0];end=offset+12+length
        if end>len(raw):raise ValueError('PNG chunk 截斷')
        kind=raw[offset+4:offset+8];data=raw[offset+8:offset+8+length]
        if (zlib.crc32(kind+data)&0xffffffff)!=struct.unpack_from('>I',raw,end-4)[0]:raise ValueError('PNG CRC 不符')
        if not seen and kind!=b'IHDR':raise ValueError('PNG 缺 IHDR')
        if kind==b'IHDR' and (kind in seen or length!=13):raise ValueError('PNG IHDR 無效')
        if kind==b'acTL':raise ValueError('不接受動態 PNG')
        seen.add(kind);offset=end
        if kind==b'IEND':
            if length or offset!=len(raw):raise ValueError('PNG IEND／尾端資料無效')
            ended=True;break
    if not ended or b'IDAT' not in seen:raise ValueError('PNG 缺 IEND／IDAT')
    decoded=decode_png_alpha(path)
    # Read again only to detect an external edit while inspecting. Do not silently
    # report a fingerprint for different bytes from those used in analysis.
    if sha(path.read_bytes())!=sha(raw):raise ValueError('PNG 檢查期間變更，請重試')
    w,h,plane=decoded
    if plane is None or min(plane)==255:raise ValueError('差分必須真正含透明通道及透明背景')
    if min(plane)>24:raise ValueError('沒有有效透明區域')
    bounds=alpha_bounds_from_plane(decoded)
    visible=sum(plane.translate(bytes(1 if a>=24 else 0 for a in range(256))))
    return {'sha256':sha(raw),'bytes':len(raw),'bounds':bounds,'visibleFraction':round(visible/(w*h),4)},plane

def review(source,candidate,manifest):
    source=Path(source).resolve();candidate=Path(candidate).resolve()
    if not candidate.is_dir() or candidate.is_relative_to(source) or source.is_relative_to(candidate):raise ValueError('候選圖必須位於倉庫外的獨立資料夾')
    if not isinstance(manifest,dict) or manifest.get('kind')!='iwt-sprite-review-v1' or not isinstance(manifest.get('entries'),list) or not 1<=len(manifest['entries'])<=96:raise ValueError('需要 1～96 筆私人差分清單')
    catalog=source/'docs/assets.csv'
    with catalog.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    ids=[r['id'] for r in rows]
    if len(set(ids))!=len(ids):raise ValueError('正式素材清單 ID 重複')
    by_id={r['id']:r for r in rows};mothers={};results=[];used_ids=set();used_paths=set();used_hashes={}
    for entry in manifest['entries']:
        if not isinstance(entry,dict):raise ValueError('差分項目需為物件')
        id=entry.get('id');role=entry.get('role');kind=entry.get('kind');rel=entry.get('path');note=entry.get('intent')
        if not isinstance(id,str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,39}',id) or id in used_ids or id in by_id:raise ValueError('候選 ID 無效、重複或與正式素材衝突')
        if role not in ROLES or kind not in KINDS or not isinstance(rel,str) or not rel.lower().endswith('.png') or not isinstance(note,str) or len(note)>240 or not note.strip():raise ValueError('需指定角色、差分類型、PNG 相對路徑與表演意圖')
        path=confined(candidate,rel)
        if not path or path in used_paths:raise ValueError('候選路徑無效、不在資料夾內或重複')
        used_ids.add(id);used_paths.add(path);errors=[];warnings=[];mother_id='spr_'+role+'_01'
        row=by_id.get(mother_id);mother=confined(source,row.get('路徑','')) if row else None
        if not row or row.get('審核')!='已完成' or row.get('使用') not in ('待接入','引擎') or not mother:errors.append('缺少已定稿的同角色母圖')
        if role not in mothers and mother and not errors:
            try:mothers[role]=inspect(mother)
            except (ValueError,OSError,zlib.error,struct.error) as exc:errors.append('母圖無法驗證：'+str(exc))
        base=mothers.get(role);candidate_info=None;delta=None
        try:candidate_info,plane=inspect(path)
        except (ValueError,OSError,zlib.error,struct.error) as exc:errors.append(str(exc))
        if base and candidate_info:
            info,bplane=base;declared=entry.get('motherSha256');
            if declared is not None and (not isinstance(declared,str) or declared!=info['sha256']):errors.append('宣告的母圖指紋與現行定稿不一致')
            if declared is None:warnings.append('未宣告生成時母圖指紋；本次僅比較現行母圖，不證明實際衍生來源')
            b=info['bounds'];c=candidate_info['bounds'];delta={'anchorX':round(c['anchorX']-b['anchorX'],2),'anchorY':round(c['anchorY']-b['anchorY'],2),'visibleHeight':(c['bottom']-c['top'])-(b['bottom']-b['top']),'sameCanvas':(b['w'],b['h'])==(c['w'],c['h'])}
            if kind=='expression':
                if not delta['sameCanvas']:errors.append('局部表情須與母圖相同畫布；改姿勢請另列 pose')
                elif abs(delta['anchorY'])>max(4,b['h']*.005) or abs(delta['anchorX'])>max(4,b['w']*.005):errors.append('局部表情腳底錨點漂移，請對齊母圖')
                if abs(delta['visibleHeight'])>max(4,b['h']*.01):warnings.append('局部表情可見高度變化，人工核對髮型／姿態')
                if delta['sameCanvas']:
                    mask=bytes(1 if x>=24 else 0 for x in range(256));x=plane.translate(mask);y=bplane.translate(mask)
                    delta['silhouetteChangedFraction']=round(sum(a!=b for a,b in zip(x,y))/len(x),4)
                    if delta['silhouetteChangedFraction']>.03:warnings.append('局部表情輪廓變化超過畫布 3%，人工核對姿態或衣裝')
            elif kind in ('pose','outfit') and (not delta['sameCanvas'] or abs(delta['anchorY'])>4 or abs(delta['anchorX'])>4):warnings.append('姿態／換裝錨點不同，需獨立配置，不強制套用母圖站位')
            if candidate_info['sha256']==info['sha256']:warnings.append('內容與母圖相同，不應當作新差分計數')
            if candidate_info['sha256'] in used_hashes:warnings.append('候選內容與 '+used_hashes[candidate_info['sha256']]+' 相同')
            used_hashes.setdefault(candidate_info['sha256'],id)
        result={'id':id,'role':role,'kind':kind,'path':rel,'intent':note,'motherAsset':mother_id,'motherPath':row.get('路徑') if row else None,'mother':base[0] if base else None,'candidate':candidate_info,'delta':None if kind=='portrait' else delta,'errors':errors,'warnings':warnings,'technicalReady':not errors,'artApproved':False,'uploadAllowed':False}
        results.append(result)
    return {'kind':'iwt-private-sprite-review-v1','catalogSha256':sha(catalog.read_bytes()),'technicalPassed':sum(x['technicalReady'] for x in results),'count':len(results),'entries':results,'artApproved':False,'engineAdopted':False,'uploadAllowed':False,'manualReview':['角色神韻與個別性','臉、身材、線條、紙墨與衣裝','角色身份、正式劇本用途、總監核准']}

def save_report(source,candidate,output,result):
    output=Path(output).resolve()
    if output.is_relative_to(Path(source).resolve()) or output.is_relative_to(Path(candidate).resolve()):raise ValueError('報告須保存於倉庫與候選圖資料夾之外')
    with output.open('x',encoding='utf8') as h:json.dump(result,h,ensure_ascii=False,indent=2);h.write('\n')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('candidate',type=Path);p.add_argument('manifest',type=Path);p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.manifest.stat().st_size>1024*1024:raise ValueError('清單過大')
    result=review(a.source,a.candidate,json.loads(a.manifest.read_text(encoding='utf8')))
    if a.output:save_report(a.source,a.candidate,a.output,result)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if result['technicalPassed']!=result['count']:raise SystemExit(1)
if __name__=='__main__':main()
