"""Non-canon review: diff, source lease, author confirmation, candidate-only staging."""
import argparse,copy,json,shutil,tempfile
from pathlib import Path
from chapter_review import prepare,validate_review,approve,stage
ROOT=Path(__file__).resolve().parents[1]
def write(path,data):path.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
def expect(fn,msg):
    try:fn()
    except (ValueError,FileExistsError) as e:assert msg in str(e),(msg,str(e));return
    raise AssertionError('expected failure: '+msg)
def main():
    p=argparse.ArgumentParser();p.add_argument('sdk',type=Path,nargs='?');a=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='iwt-review-') as tmp:
        root=Path(tmp);source=root/'source'
        for name in ('game','docs','writing','art'):(source/name).mkdir(parents=True,exist_ok=True)
        (source/'game/script.rpy').write_text('define config.version = "test-only"\n')
        shutil.copyfile(ROOT/'game/trace_art.rpy',source/'game/trace_art.rpy')
        (source/'docs/narrative-v6.md').write_text('TECHNICAL FIXTURE, NOT CANON')
        (source/'writing/opening-04-b.txt').write_text('ORIGINAL TECHNICAL FIXTURE')
        catalog=source/'docs/assets.csv'
        catalog.write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\nbg_candidate,背景,已完成,待接入,art/candidate.png,10x12,fixture,preview\n',encoding='utf8')
        (source/'art/candidate.png').write_bytes(b'not approved; never imported')
        raw={'kind':'iwt-story-logic','schema':1,'flags':[],'lineRules':[],'choiceRules':[],'direction':{'kind':'iwt-direction','schema':1,'compositions':[],'cues':[],
            'script':{'schema':1,'title':'TECHNICAL FIXTURE','entry':'start','scenes':[{'id':'start','title':'Test','lines':[{'speaker':'narrator','text':'Original testing page.'}],'choices':[],'next':''}]}}}
        baseline=root/'baseline.json';candidate=root/'candidate.json';write(baseline,raw);changed=copy.deepcopy(raw);changed['direction']['script']['scenes'][0]['lines'][0]['text']='Updated testing page.';write(candidate,changed)
        review=root/'review';r=prepare(source,candidate,review,baseline=baseline);assert r['summary']['scene_changed']==['start'] and not r['blockers'];assert '-' in (review/'review.diff.txt').read_text();assert validate_review(source,review)==r
        expect(lambda:prepare(source,candidate,review,baseline=baseline),'輸出已存在')
        expect(lambda:approve(source,review,'bad'),'完整審閱指紋')
        expect(lambda:stage(source,review,root/'no-approval',root/'sdk'),'劇情檔缺少')
        expect(lambda:prepare(source,candidate,source/'game/new',new_chapter=True),'倉庫外')
        original=(source/'game/script.rpy').read_bytes();(source/'game/script.rpy').write_bytes(original+b'# changed');expect(lambda:validate_review(source,review),'工作樹已變更');(source/'game/script.rpy').write_bytes(original)
        saved=(review/'candidate.json').read_bytes();(review/'candidate.json').write_bytes(saved+b' ');expect(lambda:validate_review(source,review),'工作樹已變更');(review/'candidate.json').write_bytes(saved)
        diff=(review/'review.diff.txt').read_bytes();(review/'review.diff.txt').write_bytes(diff+b'new');expect(lambda:validate_review(source,review),'差異被更改');(review/'review.diff.txt').write_bytes(diff)
        receipt=approve(source,review,r['review_digest'],bool(r['warnings']));assert not receipt['release_approved'] and not receipt['game_modified'] and not receipt['identity_verified']
        expect(lambda:approve(source,review,r['review_digest'],True),'File exists')
        grey=copy.deepcopy(changed);grey['direction']['compositions']=[{'id':'fixture','layout':{'schema':1,'title':'test','background':'bg_candidate','dialogueGuide':True,'slots':[]}}]
        blocked=root/'blocked.json';write(blocked,grey);br=prepare(source,blocked,root/'blocked-review',new_chapter=True);assert any('素材未達正式接入' in e for e in br['blockers'])
        expect(lambda:approve(source,root/'blocked-review',br['review_digest'],True),'接入阻擋')
        unreachable=copy.deepcopy(changed);unreachable['direction']['script']['scenes'].append({'id':'lost','title':'Lost','lines':[{'speaker':'narrator','text':'Test.'}],'choices':[],'next':''});write(blocked,unreachable)
        ur=prepare(source,blocked,root/'unreachable-review',new_chapter=True);assert any('不可達' in e for e in ur['blockers'])
        if a.sdk:
            art=stage(source,review,root/'native-review',a.sdk);assert art['isolated_native_lint']=='passed' and not art['game_modified'] and (root/'native-review/integration-candidate.json').is_file()
        assert (source/'game/script.rpy').read_bytes()==original
        assert (source/'writing/opening-04-b.txt').read_text()=='ORIGINAL TECHNICAL FIXTURE'
        assert read_candidate(candidate)==changed
    print('OK chapter review: explicit baseline/new, diff and source lease, exact approval digest, unapproved/unreachable blocked, no source writes'+(', native approved isolated Lint.' if a.sdk else '.'))
def read_candidate(p):return json.loads(p.read_text())
if __name__=='__main__':main()
