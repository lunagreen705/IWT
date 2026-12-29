"""Author-reviewed, hash-bound chapter candidate workflow; never edits game/ or publishes."""
import argparse,difflib,hashlib,json,sys
from pathlib import Path
from rehearsal_workflow import audit,run_workflow,digest

KIND='iwt-chapter-review-v1'
MAX_STORY=20*1024*1024
MAX_DIFF=50*1024*1024

def canonical(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')

def sha(b):return hashlib.sha256(b).hexdigest()

def read_json(path):
    p=Path(path)
    if not p.is_file() or p.stat().st_size>MAX_STORY:raise ValueError('劇情檔缺少或超過 20 MiB')
    return json.loads(p.read_text(encoding='utf-8'))

def safe_output(source,path):
    p=Path(path).resolve()
    if p.is_relative_to(Path(source).resolve()):raise ValueError('審閱及排演成果須放在倉庫外的新資料夾')
    if p.exists():raise FileExistsError('輸出已存在，不覆寫')
    return p

def protected_tree(source):
    root=Path(source).resolve()
    required=['docs/assets.csv','docs/narrative-v6.md','writing/opening-04-b.txt']
    files=[root/x for x in required]
    files+=sorted((root/'game').glob('*.rpy'))
    if not any(x.name=='script.rpy' for x in files):raise ValueError('不是完整正式 IWT 工作樹')
    if any(not x.is_file() or x.is_symlink() or not x.resolve().is_relative_to(root) for x in files):raise ValueError('正式基準檔缺少或路徑不安全')
    return {x.relative_to(root).as_posix():digest(x) for x in files}

def scene_map(obj):
    return {s['id']:s for s in obj['direction']['script']['scenes']}

def summarize(old,new):
    old_scene=scene_map(old) if old else {};new_scene=scene_map(new)
    changed=[k for k in sorted(old_scene.keys()&new_scene.keys()) if old_scene[k]!=new_scene[k]]
    return {'scene_added':sorted(new_scene.keys()-old_scene.keys()),'scene_removed':sorted(old_scene.keys()-new_scene.keys()),'scene_changed':changed,
            'entry_changed':bool(old and old['direction']['script']['entry']!=new['direction']['script']['entry']),
            'old_pages':sum(len(x['lines']) for x in old_scene.values()),'new_pages':sum(len(x['lines']) for x in new_scene.values()),
            'pending_manuscript_notes':sum(n.get('status')=='pending' for n in new['direction']['script'].get('manuscriptImport',{}).get('notes',[]))}

def diff_bytes(old,new):
    a=canonical(old).decode().splitlines(keepends=True) if old else []
    b=canonical(new).decode().splitlines(keepends=True)
    # Large/repetitive scripts: unified_diff's SequenceMatcher can be expensive;
    # a precise whole-file replacement is a safe, readable fallback.
    if len(a)+len(b)>20000:
        rows=['--- baseline (whole file)\n','+++ candidate (whole file)\n']+['-'+x for x in a]+['+'+x for x in b]
    else:rows=difflib.unified_diff(a,b,fromfile='baseline.json',tofile='candidate.json',n=2)
    result=''.join(rows).encode('utf-8')
    if len(result)>MAX_DIFF:raise ValueError('差異超過 50 MiB，請按章或場次拆分')
    return result

def facts(source,candidate,baseline,diff):
    source=Path(source).resolve()
    obj=read_json(candidate);old=read_json(baseline) if baseline else None
    report=audit(source,candidate,preview=False)
    blockers=list(report['errors'])
    # Graybox may exclude candidates. A formal integration candidate must
    # never silently omit a referenced private/unapproved or missing asset.
    for x in report['referenced']:
        if x['disposition']!='approved':blockers.append('素材未達正式接入：'+x['id']+'｜'+x['disposition'])
    route=report.get('route') or {}
    if route.get('unreachable'):blockers.append('存在不可達場次')
    if route.get('cycles'):blockers.append('存在無法收束的可達狀態')
    summary=summarize(old,obj)
    warnings=list(report['warnings'])
    if summary['pending_manuscript_notes']:warnings.append('尚有舞台備忘需作者配置／核對，不代表 cue 已接入')
    if summary['scene_removed']:warnings.append('候選刪去既有場次，請核對差異')
    return {'kind':KIND,'policy':'private-review-only','new_chapter':baseline is None,'candidate_sha256':digest(candidate),'baseline_sha256':digest(baseline) if baseline else None,
            'diff_sha256':sha(diff),'protected_source':protected_tree(source),'asset_audit':report,'summary':summary,
            'blockers':list(dict.fromkeys(blockers)),'warnings':list(dict.fromkeys(warnings)),
            'game_modified':False,'release_approved':False}

def write_new(path,raw):
    with Path(path).open('xb') as f:f.write(raw)

def prepare(source,candidate,output,baseline=None,new_chapter=False):
    if (baseline is None)==(not new_chapter):raise ValueError('請明確選擇 --baseline 或 --new-chapter')
    source=Path(source).resolve();output=safe_output(source,output)
    cand=Path(candidate).resolve();base=Path(baseline).resolve() if baseline else None
    obj=read_json(cand);old=read_json(base) if base else None
    diff=diff_bytes(old,obj);record=facts(source,cand,base,diff)
    token=sha(canonical(record));output.mkdir(parents=True,exist_ok=False)
    write_new(output/'candidate.json',cand.read_bytes())
    if base:write_new(output/'baseline.json',base.read_bytes())
    write_new(output/'review.diff.txt',diff)
    write_new(output/'review.json',canonical({**record,'review_digest':token}))
    # Verify that an editor or another process did not change a source while
    # the copy was prepared. The old repo is never edited.
    validate_review(source,output)
    return {**record,'review_digest':token}

def validate_review(source,review):
    p=Path(review).resolve()
    expected=read_json(p/'review.json');token=expected.pop('review_digest',None)
    if expected.get('kind')!=KIND or token!=sha(canonical(expected)):raise ValueError('審閱紀錄損壞或指紋不符')
    cand=p/'candidate.json';base=None if expected['new_chapter'] else p/'baseline.json'
    actual_diff=diff_bytes(read_json(base) if base else None,read_json(cand))
    if (p/'review.diff.txt').read_bytes()!=actual_diff:raise ValueError('審閱差異被更改')
    actual=facts(source,cand,base,actual_diff)
    if actual!=expected:raise ValueError('候選、基準、清單、素材或正式工作樹已變更；請另建審閱包')
    return {**actual,'review_digest':token}

def approve(source,review,confirm,ack_warnings=False):
    review=Path(review).resolve()
    if review.is_relative_to(Path(source).resolve()):raise ValueError('不得在正式倉庫內寫入審閱核准紀錄')
    record=validate_review(source,review)
    if confirm!=record['review_digest']:raise ValueError('請由作者核對差異並提供完整審閱指紋')
    if record['blockers']:raise ValueError('仍有接入阻擋：'+'；'.join(record['blockers']))
    if record['warnings'] and not ack_warnings:raise ValueError('仍有提示，作者核對後才可加 --ack-warnings')
    receipt={'kind':'iwt-candidate-approval-v1','review_digest':confirm,'candidate_sha256':record['candidate_sha256'],'acknowledged_warnings':record['warnings'] if ack_warnings else [],
             'author_confirmation_recorded':True,'identity_verified':False,'game_modified':False,'native_lint_run':False,'release_approved':False}
    write_new(review/'approval.json',canonical(receipt));return receipt

def stage(source,review,output,sdk):
    review=Path(review).resolve();out=safe_output(source,output);record=validate_review(source,review);receipt=read_json(review/'approval.json')
    if receipt.get('kind')!='iwt-candidate-approval-v1' or receipt.get('review_digest')!=record['review_digest'] or receipt.get('candidate_sha256')!=record['candidate_sha256'] or receipt.get('author_confirmation_recorded') is not True or receipt.get('game_modified') is not False or receipt.get('release_approved') is not False or receipt.get('acknowledged_warnings')!=record['warnings']:
        raise ValueError('候選核准紀錄不適用於目前審閱')
    if record['blockers']:raise ValueError('候選仍有接入阻擋')
    result=run_workflow(source,review/'candidate.json',out,sdk,preview=False)
    if result['steps']['lint']!='passed':raise ValueError('原生 Lint 未通過，不產生接入紀錄')
    validate_review(source,review)
    artifact={'kind':'iwt-validated-integration-candidate-v1','review_digest':record['review_digest'],'candidate_sha256':record['candidate_sha256'],'isolated_native_lint':'passed','game_modified':False,'release_approved':False}
    write_new(out/'integration-candidate.json',canonical(artifact));return artifact

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,default=Path(__file__).resolve().parents[1]);sub=p.add_subparsers(dest='action',required=True)
    r=sub.add_parser('prepare');r.add_argument('candidate',type=Path);r.add_argument('output',type=Path);m=r.add_mutually_exclusive_group(required=True);m.add_argument('--baseline',type=Path);m.add_argument('--new-chapter',action='store_true')
    r=sub.add_parser('check');r.add_argument('review',type=Path)
    r=sub.add_parser('approve');r.add_argument('review',type=Path);r.add_argument('--confirm',required=True);r.add_argument('--ack-warnings',action='store_true')
    r=sub.add_parser('stage');r.add_argument('review',type=Path);r.add_argument('output',type=Path);r.add_argument('--sdk',type=Path,required=True)
    a=p.parse_args()
    if a.action=='prepare':result=prepare(a.source,a.candidate,a.output,a.baseline,a.new_chapter)
    elif a.action=='check':result=validate_review(a.source,a.review)
    elif a.action=='approve':result=approve(a.source,a.review,a.confirm,a.ack_warnings)
    else:result=stage(a.source,a.review,a.output,a.sdk)
    print(json.dumps({k:v for k,v in result.items() if k not in ('protected_source','asset_audit')},ensure_ascii=False,indent=2))
    if result.get('blockers'):sys.exit(1)
if __name__=='__main__':main()
