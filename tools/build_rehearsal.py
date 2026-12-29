"""Build a NEW isolated IWT Ren'Py rehearsal project (never the production game/)."""
import argparse
import csv
from collections import OrderedDict
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import zlib

ROOT=Path(__file__).resolve().parents[1]


def paeth(a,b,c):
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c)
    return a if pa<=pb and pa<=pc else b if pb<=pc else c


def decode_png_alpha(path):
    """Decode a bounded PNG once, retaining only its alpha plane."""
    data=Path(path).read_bytes()
    if data[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('不是 PNG')
    offset=8;chunks=[];w=h=0;color=None;transparent=False
    while offset+12<=len(data):
        n=struct.unpack_from('>I',data,offset)[0];typ=data[offset+4:offset+8];chunk=data[offset+8:offset+8+n];offset+=n+12
        if len(chunk)!=n:raise ValueError('PNG 截斷')
        if typ==b'IHDR':
            w,h,depth,color,compression,filtering,interlace=struct.unpack('>IIBBBBB',chunk)
            if depth!=8 or color not in (2,6) or (compression,filtering,interlace)!=(0,0,0) or w<1 or h<1 or w*h>16_000_000:raise ValueError('需要非交錯 8-bit RGBA 或 RGB PNG')
        elif typ==b'IDAT':chunks.append(chunk)
        elif typ==b'tRNS':transparent=True
        elif typ==b'IEND':break
    if not w or not h or not chunks:raise ValueError('PNG 沒有圖像資料')
    if color==2 and transparent:raise ValueError('RGB tRNS 裁切尚不支援，請用 RGBA PNG')
    step=w*(4 if color==6 else 3)+1;expected=h*step;dec=zlib.decompressobj();raw=dec.decompress(b''.join(chunks),expected+1)
    if len(raw)!=expected or not dec.eof or dec.unconsumed_tail:raise ValueError('PNG 資料大小不符')
    if color==2:return w,h,None
    prev=bytearray(w);plane=bytearray(w*h)
    for y in range(h):
        start=y*step;kind=raw[start];row=bytearray(raw[start+4:start+step:4]);a=0
        if kind not in (0,1,2,3,4):raise ValueError('不支援 PNG 濾波')
        if kind==2:
            row=bytearray((v+b)&255 for v,b in zip(row,prev))
        elif kind:
            for x in range(w):
                b=prev[x];c=prev[x-1] if x else 0
                add=a if kind==1 else (a+b)//2 if kind==3 else paeth(a,b,c)
                a=row[x]=(row[x]+add)&255
        plane[y*w:(y+1)*w]=row
        prev=row
    return w,h,bytes(plane)


def check_transition_mask(path):
    """Ren'Py reads red channel; require exact 1280x720 opaque 8-bit PNG."""
    data=Path(path).read_bytes()
    if data[:8]!=b"\x89PNG\r\n\x1a\n":raise ValueError("遮罩必須是 PNG")
    offset=8;chunks=[];color=None;transparency=False
    while offset+12<=len(data):
        n=struct.unpack_from(">I",data,offset)[0];typ=data[offset+4:offset+8];chunk=data[offset+8:offset+8+n];offset+=n+12
        if len(chunk)!=n:raise ValueError("遮罩 PNG 截斷")
        if typ==b"IHDR":
            w,h,depth,color,compression,filtering,interlace=struct.unpack(">IIBBBBB",chunk)
            if (w,h,depth)!=(1280,720,8) or color not in (0,2,6) or (compression,filtering,interlace)!=(0,0,0):raise ValueError("遮罩需非交錯 1280×720 8-bit 灰階/RGB/RGBA PNG")
        elif typ==b"IDAT":chunks.append(chunk)
        elif typ==b"tRNS":transparency=True
        elif typ==b"IEND":break
    if color is None or not chunks or transparency:raise ValueError("遮罩需完整不透明 PNG")
    if color in (2,6):
        w,h,alpha=decode_png_alpha(path)
        if alpha is not None and min(alpha)!=255:raise ValueError("遮罩不得包含透明像素")
    else:
        expected=720*(1280+1);decoder=zlib.decompressobj();raw=decoder.decompress(b"".join(chunks),expected+1)
        if len(raw)!=expected or not decoder.eof or decoder.unconsumed_tail:raise ValueError("灰階遮罩資料大小不符")
        if any(raw[y*1281]>4 for y in range(720)):raise ValueError("灰階遮罩濾波無效")

def alpha_bounds_from_plane(decoded, threshold=24, crop=None):
    w,h,plane=decoded
    crop=crop or {'x':0,'y':0,'w':w,'h':h};cx,cy,cw,ch=(crop[k] for k in ('x','y','w','h'))
    if not all(isinstance(v,int) and not isinstance(v,bool) for v in (cx,cy,cw,ch)) or min(cx,cy)<0 or min(cw,ch)<1 or cx+cw>w or cy+ch>h:raise ValueError('裁切超出原始像素')
    if plane is None:return dict(w=cw,h=ch,left=0,top=0,right=cw,bottom=ch,anchorX=cw/2,anchorY=ch)
    mask_table=bytes(1 if v>=threshold else 0 for v in range(256))
    left=cw;right=-1;top=ch;bottom=-1;rows=[]
    for y in range(cy,cy+ch):
        start=y*w+cx;mask=plane[start:start+cw].translate(mask_table)
        lo=mask.find(b"\x01");hi=mask.rfind(b"\x01")
        rows.append((cw if lo<0 else lo,hi))
        if hi>=0:left=min(left,lo);right=max(right,hi);top=min(top,y-cy);bottom=y-cy
    if right<0:raise ValueError('立繪沒有可見像素')
    band=max(1,int((bottom-top+1)*.02+.5));lowest=[r for r in rows[max(top,bottom-band+1):bottom+1] if r[1]>=0]
    ax=(min(r[0] for r in lowest)+max(r[1] for r in lowest)+1)/2
    return dict(w=cw,h=ch,left=left,top=top,right=right+1,bottom=bottom+1,anchorX=ax,anchorY=bottom+1)


def alpha_bounds(path, threshold=24, crop=None):
    """PNG alpha bounds independent of GUI or third-party Python packages."""
    return alpha_bounds_from_plane(decode_png_alpha(path),threshold,crop)


class AlphaCache:
    """Per-build LRU of decoded alpha planes (not full RGB pixels)."""
    def __init__(self,max_bytes=64*1024*1024):
        self.max_bytes=max_bytes;self.data=OrderedDict();self.bytes=0;self.decodes=0

    def bounds(self,path,crop=None,threshold=24):
        key=Path(path)
        if key in self.data:
            decoded=self.data.pop(key);self.data[key]=decoded
        else:
            decoded=decode_png_alpha(path);self.decodes+=1
            size=len(decoded[2]) if decoded[2] is not None else 0
            if size<=self.max_bytes:
                while self.data and (self.bytes+size>self.max_bytes or len(self.data)>=64):
                    _,old=self.data.popitem(last=False);self.bytes-=len(old[2]) if old[2] is not None else 0
                self.data[key]=decoded;self.bytes+=size
        return alpha_bounds_from_plane(decoded,threshold,crop)


def rect(slot, m):
    scale=slot['height']/(m['bottom']-m['top'])
    return [slot['asset'],round(slot['x']-(m['anchorX']+slot['offsetX'])*scale),round(slot['feet']-(m['anchorY']+slot['offsetY'])*scale),max(1,round(m['w']*scale)),max(1,round(m['h']*scale)),tuple(slot['crop'][k] for k in ('x','y','w','h')) if slot.get('crop') else None,slot.get('character'),slot['x'],slot['feet']]


def confined(root, rel):
    p=Path(rel)
    if not rel or p.is_absolute() or '..' in p.parts or '\\' in rel or ':' in rel:return None
    path=(root/p).resolve()
    return path if path.is_relative_to(root) and path.is_file() else None


def build(source, story_file, output, preview_assets=False, resume_checkpoint=None, accept_revised_page=False):
    source=Path(source).resolve();story_file=Path(story_file).resolve();output=Path(output).resolve()
    if output.exists():raise FileExistsError('請指定尚未存在的新試演專案資料夾')
    if output.is_relative_to((source/'game').resolve()) or output.is_relative_to((source/'art').resolve()):raise ValueError('不能輸出到正式 game/ 或 art/')
    catalog_file=source/'docs/assets.csv';raw=story_file.read_bytes();resume_digest=None
    if resume_checkpoint:
        resume_checkpoint=Path(resume_checkpoint).resolve()
        if resume_checkpoint.stat().st_size>2*1024*1024:raise ValueError('可攜進度過大')
        resume_digest=hashlib.sha256(resume_checkpoint.read_bytes()).hexdigest()
    if len(raw)>10*1024*1024:raise ValueError('草稿資料過大')
    story=json.loads(raw);direction=story['direction']
    with catalog_file.open(encoding='utf-8-sig',newline='') as handle:
        catalog={r['id']:r for r in csv.DictReader(handle)}
    warnings=[];used=set();sprites=set();masks=set()
    for comp in direction['compositions']:
        layout=comp['layout']
        if layout['background']:used.add(layout['background'])
        for s in layout['slots']:
            used.add(s['asset']);sprites.add(s['asset'])
            if s.get('portrait'):used.add(s['portrait']['asset'])
            if s.get('blink'):used.add(s['blink']['asset']);sprites.add(s['blink']['asset'])
    for interaction in story.get('interactions',[]):
        for evidence in interaction.get('evidence',[]):used.add(evidence['asset'])
    for cue in direction['cues']:
        if cue['type']=='glass' and cue['data']['show']:used.add('window_card')
        if cue['type']=='transition' and cue['data'].get('mode')=='mask':used.add(cue['data']['maskAsset']);masks.add(cue['data']['maskAsset'])
        if cue['type']=='audio' and cue['data']['action']=='play':used.add(cue['data']['asset'])
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='iwt-rehearsal-',dir=output.parent) as tmp:
        project=Path(tmp)/'project';game=project/'game';game.mkdir(parents=True);media_dir=game/'editor_media';media_dir.mkdir()
        # Node validates all IDs, typed conditions, asset categories, page anchors and bounded routes.
        subprocess.run(['node',str(ROOT/'tools/compile_directed.cjs'),str(story_file),str(catalog_file),str(game/'draft.rpy')]+([str(Path(resume_checkpoint).resolve())]+(['--accept-revised-page'] if accept_revised_page else []) if resume_checkpoint else []),check=True)
        media={};metrics={};paths={};copied=[];alpha_cache=AlphaCache()
        allowed={'.png','.webp','.jpg','.jpeg','.svg','.ogg','.oga','.wav','.mp3','.m4a','.flac'}
        for asset in sorted(used):
            r=catalog.get(asset)
            if not r:raise ValueError('清單未知素材 ID: '+asset)
            approved=r['審核']=='已完成' and r['使用']=='引擎'
            if not approved and not preview_assets:
                warnings.append(f'{asset}: {r["審核"]}/{r["使用"]}，預設不複製');continue
            path=confined(source,r['路徑'])
            if not path or path.suffix.lower() not in allowed:
                warnings.append(f'{asset}: 缺檔／不支援，靜音或替代底色');continue
            if asset in masks:
                try:check_transition_mask(path)
                except ValueError as exc:warnings.append(f'{asset}: {exc}，使用普通淡接');continue
            if asset=='window_card':
                try:
                    w,h,alpha=decode_png_alpha(path)
                    if (w,h)!=(400,460) or alpha is None or min(alpha)==255:raise ValueError('需原 400×460 透明彩窗 PNG')
                except ValueError as exc:warnings.append(f'{asset}: {exc}，不顯示彩窗');continue
            if asset in sprites:
                try:metrics[(asset,None)]=alpha_cache.bounds(path)
                except ValueError as exc:warnings.append(f'{asset}: {exc}，略過立繪');continue
            dest=media_dir/(asset+path.suffix.lower());shutil.copyfile(path,dest)
            media[asset]=dest.relative_to(game).as_posix();paths[asset]=path;copied.append({'id':asset,'preview_only':not approved,'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'media_path':media[asset]})
        compositions={}
        for c in direction['compositions']:
            placements=[];portraits={}
            for slot in c['layout']['slots']:
                asset=slot['asset'];crop=slot.get('crop');key=(asset,tuple(crop[k] for k in ('x','y','w','h')) if crop else None)
                if asset in paths:
                    try:
                        if key not in metrics:metrics[key]=alpha_cache.bounds(paths[asset],crop=crop)
                        placement=rect(slot,metrics[key]);blink=slot.get('blink');blink_frame=None
                        if blink and blink['asset'] in paths:
                            bcrop=blink.get('crop');bkey=(blink['asset'],tuple(bcrop[k] for k in ('x','y','w','h')) if bcrop else None)
                            try:
                                if bkey not in metrics:metrics[bkey]=alpha_cache.bounds(paths[blink['asset']],crop=bcrop)
                                if (metrics[key]['w'],metrics[key]['h'])!=(metrics[bkey]['w'],metrics[bkey]['h']):raise ValueError('眨眼幀尺寸與母圖不一致')
                                blink_frame=(blink['asset'],tuple(bcrop[k] for k in ('x','y','w','h')) if bcrop else None,blink['interval'],blink['duration'])
                            except ValueError as exc:warnings.append(f'{blink["asset"]}: {exc}，眨眼停用')
                        placement.append(blink_frame);placements.append(placement)
                    except ValueError as exc:warnings.append(f'{asset}: {exc}，略過裁切立繪')
                port=slot.get('portrait')
                if port and slot.get('character') and port['asset'] in media:
                    pcrop=port.get('crop');portraits[slot['character']]=(port['asset'],tuple(pcrop[k] for k in ('x','y','w','h')) if pcrop else None)
            compositions[c['id']]={'background':c['layout']['background'],'slots':placements,'portraits':portraits}
        pages={}
        for c in direction['cues']:pages.setdefault((c['scene'],c['line']),[]).append(c)
        for key,rows in pages.items():rows.sort(key=lambda x:x['at']) # stable order at equal offsets
        font=confined(source,'game/fonts/NotoSansMonoCJKtc-Regular.otf');license_file=confined(source,'game/fonts/Noto-OFL.txt')
        font_name='DejaVuSans.ttf'
        if font and license_file:
            dst=game/'fonts';dst.mkdir();shutil.copyfile(font,dst/font.name);shutil.copyfile(license_file,dst/license_file.name);font_name='fonts/'+font.name
        else:warnings.append('未帶入專案正式字型；使用 Ren’Py 預設字型（可能不涵蓋繁中）')
        trace=confined(source,'game/trace_art.rpy')
        if not trace:raise ValueError('需要 IWT 現有 trace_art.rpy 作為共用留痕繪圖來源')
        prefix=trace.read_text(encoding='utf8').split('\nscreen ',1)[0]
        if 'class IwtTraceFrame(' not in prefix:raise ValueError('留痕繪圖來源變更，需核對適配')
        (game/'shared_trace_art.rpy').write_text('# Isolated copy of production IwtTraceFrame/IwtGlass definitions.\n'+prefix+'\n',encoding='utf8')
        approved={r['id'] for r in copied if not r['preview_only']}
        review_cg={c['id']:c['layout']['background'] for c in direction['compositions'] if c['layout']['background'] in approved and catalog[c['layout']['background']]['類別']=='事件圖'}
        review_music=sorted(i for i in approved if catalog[i]['類別']=='原創配樂')
        review_scenes={s['id']:s['title'] for s in direction['script']['scenes']}
        speaker_names={'narrator':'旁白','nora':'埃斯特','vera':'維拉','mila':'米拉','laurent':'洛朗','gideon':'基甸','aurelia':'奧蕾莉亞'}
        if story.get('localization'):speaker_names.update(story['localization']['castNames'])
        checkpoint_pages={(s['id'],i):{'id':l.get('pageId'),'index':i,'speaker':l['speaker'],'text':l['text']} for s in direction['script']['scenes'] for i,l in enumerate(s['lines'])}
        checkpoint_scene_keys={s['id']:s.get('sceneKey') for s in direction['script']['scenes']}
        review_lines={(s['id'],i):(speaker_names.get(l['speaker'],l['speaker']),l['text']) for s in direction['script']['scenes'] for i,l in enumerate(s['lines'])}
        (game/'direction_data.rpy').write_text('define iwt_directed_media = '+repr(media)+'\ndefine iwt_directed_compositions = '+repr(compositions)+'\ndefine iwt_directed_pages = '+repr(pages)+'\ndefine iwt_directed_font = '+repr(font_name)+'\ndefine iwt_directed_preview_only = '+repr(preview_assets)+'\ndefine iwt_directed_review_scenes = '+repr(review_scenes)+'\ndefine iwt_directed_review_lines = '+repr(review_lines)+'\ndefine iwt_directed_review_cg = '+repr(review_cg)+'\ndefine iwt_directed_review_music = '+repr(review_music)+'\ndefine iwt_directed_checkpoint_pages = '+repr(checkpoint_pages)+'\ndefine iwt_directed_checkpoint_scene_keys = '+repr(checkpoint_scene_keys)+'\ndefine iwt_directed_checkpoint_entry = '+repr(direction['script']['entry'])+'\ndefine iwt_directed_cue_conditions = '+repr({r['cue']:r['when'] for r in story.get('cueRules',[])})+'\n',encoding='utf8')
        shutil.copyfile(ROOT/'tools/directed_runtime.rpy',game/'directed_runtime.rpy')
        shutil.copyfile(ROOT/'tools/rehearsal_ui.rpy',game/'rehearsal_ui.rpy')
        # A native save namespace is based on the exact generated runtime and
        # media, not author-only metadata or JSON formatting. Changed scripts,
        # engine, assets or preview status are never treated as compatible.
        digest=hashlib.sha256(b'IWT-native-save-abi-v4\0'+(b'preview' if preview_assets else b'approved'))
        for file in sorted((p for p in game.rglob('*') if p.is_file()),key=lambda p:p.relative_to(game).as_posix()):
            name=file.relative_to(game).as_posix().encode('utf8');digest.update(len(name).to_bytes(4,'big'));digest.update(name)
            with file.open('rb') as handle:digest.update(hashlib.file_digest(handle,'sha256').digest())
        fingerprint=digest.hexdigest()
        save_namespace='IWT-Directed-v4-'+('preview-' if preview_assets else 'approved-')+fingerprint[:32]
        (game/'start.rpy').write_text('define build.name = "IWTRehearsal"\ndefine config.name = "IWT Editor — isolated rehearsal"\ndefine config.version = "0.29-rehearsal"\ndefine config.screen_width = 1280\ndefine config.screen_height = 720\ndefine config.save_directory = '+repr(save_namespace)+'\ndefault preferences.text_cps = 14\ndefault preferences.skip_unseen = False\nlabel start:\n    call iwt_logic_entry\n    return\n\ninit python:\n    build.classify("game/**.rpy", None)\n    build.classify("rehearsal-report.json", None)\n    build.classify("tests/**", None)\n    build.classify("saves/**", None)\n    build.classify("**.log", None)\n    build.classify("log.txt", None)\n    build.classify("traceback.txt", None)\n    build.classify("errors.txt", None)\n',encoding='utf8')
        if resume_checkpoint and hashlib.sha256(resume_checkpoint.read_bytes()).hexdigest()!=resume_digest:raise ValueError('可攜進度在建置中變更，請重試')
        report={'kind':'IWT isolated rehearsal','package_policy':'private-qa-v1','preview_assets':preview_assets,'story_sha256':hashlib.sha256(raw).hexdigest(),'resume_only':bool(resume_checkpoint),'resume_checkpoint_sha256':resume_digest,'native_save_abi':4,'native_save_namespace':save_namespace,'native_save_compatibility_sha256':fingerprint,'asset_copies':copied,'warnings':warnings,'localization':story.get('localization',{}).get('targetLanguage')}
        (project/'rehearsal-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        if output.exists():raise FileExistsError('輸出已存在，未覆寫')
        project.rename(output)
    print(f'Isolated rehearsal: {output} ({len(copied)} assets, {len(warnings)} warnings). Not a distribution.')
    for w in warnings:print('REVIEW',w)
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('story',type=Path,help='B21 IWT-story-logic.json');parser.add_argument('output',type=Path,help='new isolated Ren’Py project directory')
    parser.add_argument('--source',type=Path,default=ROOT,help='IWT repository directory, default current source checkout')
    parser.add_argument('--preview-assets',action='store_true',help='explicitly include candidate/reference assets for private isolated rehearsal; never distribute')
    parser.add_argument('--resume-checkpoint',type=Path,help='private verified semantic checkpoint JSON');parser.add_argument('--accept-revised-page',action='store_true',help='author explicitly confirmed page/scene relocation or changed text');args=parser.parse_args();build(args.source,args.story,args.output,args.preview_assets,args.resume_checkpoint,args.accept_revised_page)

if __name__=='__main__':main()
