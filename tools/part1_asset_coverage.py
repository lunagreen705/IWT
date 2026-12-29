"""Read-only first-part candidate audit. No media adoption, release or authored changes."""
import argparse
import collections
import csv
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path
from asset_intake import media_info, MAX_FILE_BYTES
from part1_bindings import reference, PAIR_PROP_CUES, read_mapping, validate

ROOT=Path(__file__).resolve().parents[1]
A08_AUDIO={
    'crt_hum.ogg':'amb_crt',
    'mech_key_stop.ogg':'sfx_keys',
    'dos_error_beep.ogg':'sfx_error09',
    'boiler_low_rumble.ogg':'amb_boiler',
    'glass_chime_clear.ogg':'sfx_glass',
    'curfew_bell_distant.ogg':'sfx_bell',
    'pneumatic_thud.ogg':'sfx_capsule',
}
A08_NEW={'crt_power_off.ogg','distant_page_turn.ogg'}
A09_AUDIO={'boiler_and_rain.ogg','door_swing_sudden.ogg','capsule_roll.ogg','aurelia_soft_laugh.ogg','rain_soft_loop.ogg','wooden_stairs_creak.ogg'}
A10_AUDIO={'rain_on_tin_roof.ogg','alcohol_lamp_ignite.ogg','wax_scrape_and_twist.ogg','blueprint_unroll.ogg','dorm_lock_click.ogg'}
LIBRARY_VISUALS={
    'bg_old_wing_corridor_dusk': [('A08/art/bg_04b_room.png','場次不符，僅審鏡','實際畫面是終端機室；原 cue 為黃昏長廊。不可直接採用。'),
                               ('A08/art/bg_corridor.png','待時段核對','長廊候選；需確認黃昏／夜間連戲。')],
    'bg_old_wing_archive_hall':[('A08/art/archive_door.png','可視審','長廊、半掩門旁長椅。')],
    'bg_gothic_clear_window':[('A08/art/cg_window.webp','可視審','無色哥德窗；以 BG 靜態圖呈現須明示用途。')],
    'bg_old_wing_corridor_night':[('A08/art/bg_corridor.png','待時段核對','長廊候選；需確認前後景一致及夜間光線。')],
    'bg_old_archive_door_night':[('A09/art/door.png','可視審','夜雨與關閉木門；A09 原 cue block 1。')],
    'cg_ch01_aurelia_catch':[('A09/art/catch.png','需修正','A09 README 明示雙手位置待修；不能直接作正式 CG。')],
    'bg_old_attic_night_lamp':[('A08/art/bg_attic.png','可視審','空閣樓、暖燈與夜景；同一原場景符號用於 ch2、ch13。'),
                             ('A10/art/attic.png','非純背景，需導演選擇','包含兩角色及茶桌，屬完整劇照而不是單獨 BG。')],
    'prop_copper_capsule':[('A10/art/wax.png','需演出適配','兩手開封與桌面完整劇照，不是獨立透明道具。')],
    'prop_w17_contents':[('A10/art/contents.png','需演出適配','整幅特寫含膠囊、捲稿、玻璃、便條；不能當透明單物件。')],
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build(root, a07_a09, a10):
    root=Path(root)
    ref=reference(json.loads((root/'writing/part1-source.json').read_text(encoding='utf8')),root)
    mapping_path=root/'writing/part1-bindings.json'
    mapping=read_mapping(mapping_path) if mapping_path.is_file() else None
    installed=validate(mapping,ref,root) if mapping else {}
    witnesses=mapping.get('assetWitnesses',{}) if mapping else {}
    with (root/'docs/part1-cues.tsv').open(encoding='utf8',newline='') as f:
        tsv=list(csv.DictReader(f,delimiter='\t'))
    if len(tsv)!=len(ref['rows']) or any(a['chapter']!=b['chapter'] or a['block']!=int(b['block']) or a['text']!=b['author_cue'] for a,b in zip(ref['rows'],tsv)):
        raise ValueError('原稿 cue reference 與 TSV 對照失效')
    with (root/'docs/assets.csv').open(encoding='utf8',newline='') as f:
        assets={r['id']:r for r in csv.DictReader(f)}
    source_manifest={r['path']:r for r in json.loads((root/'art/source-import.json').read_text(encoding='utf8'))}
    with zipfile.ZipFile(a07_a09) as earlier,zipfile.ZipFile(a10) as latest:
        packages={'A07-R3':(earlier,'IWT-A07-A09.zip'),'A08':(earlier,'IWT-A07-A09.zip'),'A09':(earlier,'IWT-A07-A09.zip'),'A10':(latest,'IWT-A10.zip')}
        # The explicitly authored A08 audio cue table is the alias evidence.
        cues=list(csv.DictReader(io.StringIO(earlier.read('A08/04B-cues.tsv').decode('utf8')),delimiter='\t'))
        alias_paths={r['author_path']:r['source'] for r in cues}
        for name,aid in A08_AUDIO.items():
            expected='src/'+aid+'.wav'
            if alias_paths.get(name)!=expected:raise ValueError('A08 alias evidence differs: '+name)
            wav=earlier.read('A08/'+expected)
            original=source_manifest['art/a01/audio/master/'+aid+'.wav']
            if digest(wav)!=original['sha256'] or len(wav)!=original['bytes']:
                raise ValueError('A08 WAV source no longer equals preserved A01 master')
        cache={}
        def archive(member,state,note,target):
            z,pack=packages[member.split('/')[0]]
            if member not in cache:
                info=z.getinfo(member)
                if not 0 < info.file_size <= MAX_FILE_BYTES:
                    raise ValueError('Candidate archive member exceeds limit: '+member)
                payload=z.read(info)
                info=media_info(payload,Path(member).suffix.lower())
                cache[member]={'source_type':'library_zip_member','archive':pack,'path':member,'sha256':digest(payload),'bytes':len(payload),'spec':info['spec']}
            return {**cache[member],'proposal':state,'evidence':note,'suggested_target_id':target,
                    'engine_approved':False,'director_action_required':True}
        def repo(aid,state,note,target=None):
            active=assets[aid]
            row=active if state=='核准專用成對' else assets.get('source_'+aid,active)
            m=source_manifest.get(row['路徑'],{})
            candidate=root/row['路徑']
            if not m and candidate.is_file():
                payload=candidate.read_bytes()
                m={'sha256':digest(payload),'bytes':len(payload)}
            return {'source_type':'repository','asset_id':row['id'],'path':row['路徑'],'sha256':m.get('sha256'),
                    'bytes':m.get('bytes'),'spec':row['規格'],'proposal':state,'evidence':note,'suggested_target_id':target or aid,
                    'engine_approved':row['使用']=='引擎' and row['審核']=='已完成',
                    'director_action_required':state!='核准專用成對'}
        rows=[]
        for cue,stage in zip(ref['rows'],tsv):
            row={**cue,'runtime_status':stage['status'],'candidates':[],
                 'installed_asset_id':installed.get(cue['id']),'human_qa_required':True}
            audio=re.fullmatch(r'play (ambient|sound) "audio/([^"]+)"(?: fadein [0-9.]+)?',cue['text'])
            symbol=re.match(r'^(?:scene|show) ([a-z0-9_]+)',cue['text'])
            symbol=symbol[1] if symbol else None
            chapter=cue['chapter']
            if audio:
                channel,filename=audio.groups()
                target=('amb_' if channel=='ambient' else 'sfx_')+filename.removesuffix('.ogg')
                if chapter.startswith('prologue_') and filename in A08_AUDIO:
                    aid=A08_AUDIO[filename]
                    row['candidates'].append(repo(aid,'精確音檔候選','A08 04B-cues.tsv 明示對應，A08 WAV SHA256 與已保存 A01 母帶一致；仍須逐檔聽審。'))
                elif chapter.startswith('prologue_') and filename in A08_NEW:
                    row['candidates'].append(archive('A08/audio/'+filename,'精確音檔候選','A08 04B-cues.tsv 明示新交件；已驗 OGG 媒體結構／規格。',target))
                elif chapter.startswith('ch01_') and filename in A09_AUDIO:
                    note='A09 README 與 review.tsv 明示此原 cue；已驗 OGG 媒體結構／規格。'
                    if filename=='aurelia_soft_laugh.ogg':note+='輕笑是試音、非正式聲優，必須另核定。'
                    row['candidates'].append(archive('A09/audio/'+filename,'精確音檔候選',note,target))
                elif chapter.startswith('ch02_') and filename in A10_AUDIO:
                    row['candidates'].append(archive('A10/audio/'+filename,'精確音檔候選','A10 README／scene.js 對應原 cue；已驗 OGG 媒體結構／規格。',target))
            if symbol in LIBRARY_VISUALS:
                for member,state,note in LIBRARY_VISUALS[symbol]:
                    row['candidates'].append(archive(member,state,note,symbol))
            if symbol=='bg_archive_classroom_morning':
                row['candidates'].append(repo('bg_classroom','教室示意／須取景','原素材成列座位、黑板、左窗；掛鐘非7:55。總監新增核准本章教室示意，程式取景須處理連戲，原圖不改。',None))
            if symbol=='bg_old_wing_corridor_night':
                row['candidates'].append(repo('bg_arch','普通拱窗','原先 BG04 原畫（1672×941）；現實普通蒙塵玻璃、煙囪及銅管，總監新增核准此精確返回鏡。','bg_arch'))
            if symbol=='bg_old_attic_dusk_sun':
                row['candidates'].append(archive('A08/art/bg_attic.png','同景／須程式黃昏調光','同一閣樓來源，總監追加核准黃昏調光重用；不聲稱原夜景等於黃昏。','bg_old_attic_night_lamp'))
            if symbol=='bg_old_attic_dark_alone':
                row['candidates'].append(archive('A08/art/bg_attic.png','同景／須程式熄燈調光','同一閣樓來源，總監追加核准熄燈場次取景調光重用；不得讓已熄的燈在構圖上發光。','bg_old_attic_night_lamp'))
            if symbol in PAIR_PROP_CUES:
                for aid in ('sheet_w17_old','sheet_w17_new'):
                    source=source_manifest['art/a02/props/'+aid+'.png']
                    if assets[aid]['審核']!='已完成' or assets[aid]['使用']!='引擎':
                        raise ValueError('This post-approval audit needs the approved W17 pair')
                    evidence=repo(aid,'核准專用成對','總監 2026-12-29 23:39:58 台北明確核准 A02 原件成對接入；原圖多第5格，切勿單張綁定。')
                    evidence.update({'sha256':source['sha256'],'bytes':source['bytes'],'source_original':source['path']})
                    row['candidates'].append(evidence)
                row['binding_mode']='builtin_pair'
                row['approval_required']=False
            elif cue['kind']:
                row['binding_mode']='generic'
                row['approval_required']=cue['id'] not in installed
            else:
                row['binding_mode']='direction'
                row['approval_required']=False
            for c in row['candidates']:
                target=row['installed_asset_id']
                if target and target==c['suggested_target_id'] and witnesses.get(target,{}).get('sha256')==c['sha256']:
                    c['director_action_required']=False
                    c['approval_state']='已核准接入（待最終視聽／原生驗收）'
                elif c['proposal']=='核准專用成對':
                    c['approval_state']='已核准接入（待原生驗收）'
                else:
                    c['approval_state']='未核准此 cue 接入'
            rows.append(row)
    return {
        'kind':'iwt-part1-asset-coverage-audit-v1',
        'sourceRevision':ref['sourceRevision'],'catalogRevision':ref['catalogRevision'],
        'note':'候選不是批准；已驗 v2 綁定及 W-17 專用成對標示現行批准，此報告不代表發行，程式演出仍須原生 QA。',
        'summary':{'authored_cues':len(rows),'generic_bindable':sum(r['binding_mode']=='generic' for r in rows),
                   'generic_approved_bindings':len(installed),'builtin_pair_cues':sum(r['binding_mode']=='builtin_pair' for r in rows),
                   'exact_audio_candidate_occurrences':sum(any(c['proposal']=='精確音檔候選' for c in r['candidates']) for r in rows),
                   'generic_with_review_evidence':sum(r['binding_mode']=='generic' and bool(r['candidates']) for r in rows),
                   'generic_without_review_evidence':sum(r['binding_mode']=='generic' and not r['candidates'] for r in rows)},
        'rows':rows,
    }


def markdown(report):
    lines=['# 第一部正式音畫核准工作表（待審候選）','',
           '本表記錄可追溯候選及已核准接入範圍，不代表公開發行批准。W-17 舊／新成對圖紙及已驗證 v2 綁定有明確核准；未綁候選不會自動接入。已接入仍須最終視聽及原生 QA。','',
           f"原稿 {report['summary']['authored_cues']} 條 cue；通用綁定 {report['summary']['generic_bindable']} 條，已實際核准綁定 {report['summary']['generic_approved_bindings']}；專用 W-17 2 條。序章至第 2 章共有 {report['summary']['exact_audio_candidate_occurrences']} 次具明確音檔候選。",'',
           '## 音檔候選及接入核准紀錄','',
           '| 原稿章／區塊及檔名 | 實際來源／規格／核准狀態 | SHA-256（完整） |',
           '| --- | --- | --- |']
    grouped={}
    for row in report['rows']:
        for c in row['candidates']:
            if c['proposal']=='精確音檔候選':
                key=c['path']
                if key not in grouped:grouped[key]=[c,[]]
                grouped[key][1].append(row)
    def location(row):
        chapter='序章' if row['chapter'].startswith('prologue_') else '第'+str(int(row['chapter'].split('_')[0][2:]))+'章'
        return chapter+' #'+str(row['block'])
    for c,rows in grouped.values():
        names=', '.join(location(r)+' '+re.search(r'audio/([^"]+)',r['text'])[1] for r in rows)
        source=(c.get('archive','倉庫')+' — '+c['path']).replace('|','／')
        lines.append(f"| {names} | {source}；{c['spec']}；{c['approval_state']} | `{c['sha256']}` |")
    lines.extend(['','> 輕笑試音不是正式聲優。A08 近銅聲、鍵聲、兩段循環應逐場聽審；不要把試片混音當循環。','',
                  '## 背景／事件圖／道具候選暨核准紀錄','','| 原稿場次及符號 | 來源／審核重點 | SHA-256（完整） |','| --- | --- | --- |'])
    seen=set()
    for row in report['rows']:
        for c in row['candidates']:
            if c['proposal'] in ('精確音檔候選','核准專用成對'):continue
            key=(row['chapter'],row['text'],c['path'])
            if key in seen:continue
            seen.add(key)
            label=location(row)+' '+row['text']
            lines.append(f"| {label} | {c.get('archive','倉庫')} — {c['path']}；**{c['proposal']}**：{c['evidence']}；{c['approval_state']} | "+(f"`{c['sha256']}`" if c['sha256'] else '未列原件 SHA；需另核')+" |")
    lines.extend(['','## 已核准 W-17 成對圖紙','','舊圖 7 格／現行 6 格，兩圖 1114×300 RGBA，差 5,204 pixels，差異 bbox x=656..749、y=81..226。第 5 章原 cue #9 並列，#14 原文後高亮第 5 格；不新增謎題、分支或把單張誤當疊圖。','','## 正式候選仍缺甚麼','','- 第 3–13 章大多數原稿聲音（例如洗手台、水龍頭、巡邏、蒸氣、風鈴、懷錶各動作及樓梯腳步）未有精確交件證據。僅使用通用音效不能稱為正式完成。','- 第 3–13 章大多數精確背景尚未交件：核心走廊／洗手間、地下丙區、斜陽走廊、晚餐堂、溫室午後、辦公室與光學教室。檔案科教室已獲總監認可示意使用，壁鐘程式取景仍須原生驗收；黃昏、熄燈閣樓已批准同圖調光重用。','- CG #02 走廊三人對峙、CG #03 洛朗撥帽簷欠符合原文的正式圖；A07 R3 各鏡是歷史試作，不用合錶、彩色窗、提早開封、散髮接住替代實際原文。','- 埃斯特指定側影及扶帽手勢、奧蕾莉亞夜裝、正式公告道具、溫室秒錶特寫仍待 A 組交件／導演適配。A10 膠囊與內容 PNG 是舞台整幅劇照，須明確演出方式。','- A07–A10 內的 HTML/JS/MP4/preview 音檔是獨立排演，不接入遊戲。A10 額外敬茶瓷杯音不在原 cue，不自行加上。','- 單句純程式演出、W17、正式背景/音檔混音與存讀必須在 Windows/Linux 原生新版本再驗；這份清單不判定人體、構圖或權利。','','逐條穩定 cue ID 候選及實際檔案雜湊見 [part1-asset-coverage.json](part1-asset-coverage.json)。'])
    return '\n'.join(lines)+'\n'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=ROOT)
    p.add_argument('--a07-a09',required=True,type=Path)
    p.add_argument('--a10',required=True,type=Path)
    p.add_argument('--json',required=True,type=Path)
    p.add_argument('--markdown',required=True,type=Path)
    a=p.parse_args()
    if a.json.exists() or a.markdown.exists():p.error('報告不得覆寫既有檔案')
    result=build(a.source,a.a07_a09,a.a10)
    with a.json.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    with a.markdown.open('x',encoding='utf8') as f:f.write(markdown(result))
    print(json.dumps(result['summary'],ensure_ascii=False))


if __name__=='__main__':main()
