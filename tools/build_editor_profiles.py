"""Derive six known role IDs and approved base references from the source catalogue."""
import argparse,csv,hashlib,json
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'editor/approved-profiles.js'
ROLES=(('nora','埃斯特・魏斯','E.WEISS'),('vera','維拉・史坦因','V.STEIN'),('mila','米拉・史坦因','M.STEIN'),('laurent','泰奧多爾・洛朗','T.LAURENT'),('gideon','基甸・沃斯','G.VOSS'),('aurelia','奧蕾莉亞・韋伯','A.WEBER'))
def data(catalog_file,proportion_file=ROOT/'docs/character-proportions.json'):
    proportions=json.loads(Path(proportion_file).read_text(encoding='utf8'))
    values=proportions['characters'];reference=proportions['preview_reference']
    if proportions['schema']!=1 or set(values)!={x[0] for x in ROLES} or not (reference['height_cm']>0 and reference['visible_px']>0):raise ValueError('角色比例基準格式錯誤')
    for role in values.values():
        if not 100<=role['heightCm']<=250 or len(role['headRatios'])!=2 or not all(3<=x<=10 for x in role['headRatios']):raise ValueError('角色比例超出有效範圍')
    with Path(catalog_file).open(encoding='utf-8-sig',newline='') as h:rows={r['id']:r for r in csv.DictReader(h)}
    relevant=[];characters=[]
    for id,name,code in ROLES:
        asset='spr_'+id+'_01';r=rows.get(asset,{});path=r.get('路徑','');safe=bool(path and not PurePosixPath(path).is_absolute() and '..' not in PurePosixPath(path).parts and '\\' not in path)
        approved=r.get('審核')=='已完成' and r.get('類別')=='立繪' and safe
        base=asset if approved else ''
        relevant.append([asset,r.get('審核'),r.get('使用'),path,r.get('規格')])
        characters.append({'id':id,'name':name,'code':code,'base':base,'heightCm':values[id]['heightCm'],'headRatios':values[id]['headRatios'],'previewHeight':round(reference['visible_px']*values[id]['heightCm']/reference['height_cm']),'footOffsetX':0,'footOffsetY':0,'portrait':{'asset':base,'crop':None},'blink':{'asset':'','crop':None,'interval':4000,'duration':140},'turnarounds':[],'details':[],'expressions':[],'poses':[],'costumes':[],'lighting':[],'palette':[],'notes':('來源：'+asset+'；用途 '+str(r.get('使用'))+'。' if approved else '未核准，不指定基礎素材。')+' 總監已定身高與兩欄頭身原值；新配置按 168 cm＝440 px 等比試看，非正式人體像素。兩欄語義待總監標名；頭像裁切、服裝／表情／閉眼及色票仍待核定。'})
    return {'kind':'character-profiles','schema':1,'source_rows_sha256':hashlib.sha256(json.dumps(relevant,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest(),'proportion_spec_sha256':hashlib.sha256(Path(proportion_file).read_bytes()).hexdigest(),'characters':characters}
def render():
    return '/* Generated from docs/assets.csv and docs/character-proportions.json; no artwork approval changes. */\n(function(root){const p='+json.dumps(data(ROOT/'docs/assets.csv'),ensure_ascii=False,separators=(',',':'))+';if(typeof module==="object"&&module.exports)module.exports=p;else root.IWTApprovedProfiles=p;})(typeof globalThis!=="undefined"?globalThis:this);\n'
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();s=render()
    if a.check:
        if TARGET.read_text(encoding='utf8')!=s:raise SystemExit('FAIL approved profile starter stale')
    else:TARGET.write_text(s,encoding='utf8')
    print('OK role starter: six known IDs, director-approved proportions, reviewed source refs only; unapproved details never inferred.')
if __name__=='__main__':main()
