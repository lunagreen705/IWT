"""Read-only approved base-sprite integration checklist. Does not move, copy or approve art."""
import argparse,csv,hashlib,json,re
from collections import Counter
from pathlib import Path
from build_rehearsal import ROOT,AlphaCache,confined
from build_editor_profiles import ROLES
def sha(path):
    with path.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def audit(source,profiles=None):
    source=Path(source).resolve()
    with (source/'docs/assets.csv').open(encoding='utf-8-sig',newline='') as h:rows={r['id']:r for r in csv.DictReader(h)}
    role_profiles={}
    if profiles:
        p=json.loads(Path(profiles).read_text(encoding='utf8'))
        if p.get('kind')!='character-profiles' or p.get('schema')!=1 or not isinstance(p.get('characters'),list):raise ValueError('需要角色規格 JSON')
        role_profiles={r['id']:r for r in p['characters']}
    cache=AlphaCache();characters=[]
    for id,name,code in ROLES:
        asset='spr_'+id+'_01';r=rows.get(asset,{});path=confined(source,r.get('路徑',''));review=r.get('審核','未列'),r.get('使用','未列')
        entry={'id':id,'name':name,'asset_id':asset,'review':review[0],'use':review[1],'source_path':r.get('路徑',''),'source_present':bool(path),'source_sha256':sha(path) if path else None,'engine_approved':review==('已完成','引擎'),'proposed_engine_path':'game/art/characters/'+id+'-base.png','actual_alpha_bounds':None,'approval_required':review!=('已完成','引擎')}
        if path:
            try:entry['actual_alpha_bounds']=cache.bounds(path)
            except ValueError as e:entry['asset_warning']=str(e)
        proposed=source/entry['proposed_engine_path'];valid_proposed=confined(source,entry['proposed_engine_path']);entry['proposed_path_conflict']=proposed.exists() and (not valid_proposed or not path or sha(valid_proposed)!=entry['source_sha256'])
        p=role_profiles.get(id,{})
        entry['profile_handoff']={'exists':bool(p),'head_crop_configured':bool((p.get('portrait') or {}).get('crop')),'closed_eye_configured':bool(p.get('blink') and p['blink'].get('asset')),'configured_expressions':sum(bool(x.get('asset')) for x in (p.get('expressions') or [])),'height_cm':p.get('heightCm')}
        if id in ('vera','mila'):entry['legacy_warning']='正式遊戲目前使用舊版八表情圖集；基礎圖定稿不代表八個新版差分皆可替換。'
        characters.append(entry)
    game=confined(source,'game/script.rpy');match=re.search(r'^define config\.version = "([^"]+)"',game.read_text(encoding='utf8'),re.M) if game else None
    return {'kind':'IWT read-only asset adoption checklist','formal_game_version':match.group(1) if match else None,'formal_release_approved':False,'review_counts':dict(Counter(r['審核'] for r in rows.values())),'use_counts':dict(Counter(r['使用'] for r in rows.values())),'roles':characters,'not_made':[{'id':r['id'],'category':r['類別'],'context':r['場景或事件']} for r in rows.values() if r['審核']=='尚未製作'],'needs_review_or_fix':[{'id':r['id'],'review':r['審核'],'use':r['使用']} for r in rows.values() if r['審核'] in ('待審','需修正')]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--profiles',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();r=audit(a.source,a.profiles)
    if a.output:
        target=a.output.resolve()
        if any(target.is_relative_to(a.source.resolve()/folder) for folder in ('game','art','writing')):raise ValueError('報告不可寫進正式遊戲或原稿')
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('x',encoding='utf8') as h:json.dump(r,h,ensure_ascii=False,indent=2);h.write('\n')
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
