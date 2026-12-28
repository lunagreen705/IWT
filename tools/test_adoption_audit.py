"""Read-only catalogue readiness and proposed-path conflict tests."""
import tempfile
from pathlib import Path
from asset_adoption_audit import audit
from build_editor_profiles import ROLES,data
from test_directed_rehearsal import png
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-adoption-audit-') as t:
        source=Path(t);(source/'docs').mkdir();header='id,類別,審核,使用,路徑,規格,場景或事件,備註\n';rows=[]
        for id,name,code in ROLES:
            path=source/'art/design/approved'/(id+'-base.png');png(path)
            rows.append(f'spr_{id}_01,立繪,已完成,待接入,art/design/approved/{id}-base.png,10x12 透明 PNG,test,fixture')
        catalog=source/'docs/assets.csv';catalog.write_text(header+'\n'.join(rows)+'\n',encoding='utf8');original=catalog.read_bytes()
        r=audit(source);assert len(r['roles'])==6 and all(x['source_present'] and x['approval_required'] and x['actual_alpha_bounds']['anchorY']==10 for x in r['roles'])
        target=source/'game/art/characters/nora-base.png';png(target,color=(80,90,100));assert audit(source)['roles'][0]['proposed_path_conflict'];assert not audit(source)['formal_release_approved'];assert catalog.read_bytes()==original
        catalog.write_text(catalog.read_text(encoding='utf8').replace('spr_nora_01,立繪,已完成','spr_nora_01,立繪,待審'),encoding='utf8')
        assert data(catalog)['characters'][0]['base']==''
    print('OK adoption audit: source anchors, proposed conflict, no approval or copy, unapproved role excluded.')
if __name__=='__main__':main()
