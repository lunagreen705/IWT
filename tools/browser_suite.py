"""Run all offline editor Chromium regression scripts, continue independent checks on failures."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--list',action='store_true');p.add_argument('--report',type=Path);p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--only',nargs='*');a=p.parse_args()
    all_tests=sorted((ROOT/'tools').glob('test_*_browser.py'))+[ROOT/'tools/test_character_pipeline.py']
    if a.only:
        unknown=set(a.only)-{x.stem for x in all_tests}
        if unknown:raise ValueError('Unknown test names: '+', '.join(sorted(unknown)))
        all_tests=[x for x in all_tests if x.stem in a.only]
    if a.list:
        print('\n'.join(x.stem for x in all_tests));return
    if a.report and a.report.exists():raise FileExistsError('Report already exists')
    results=[];start=time.perf_counter()
    for test in all_tests:
        args=[sys.executable,str(test)]
        if test.stem=='test_glass_browser':args+=['--card',str(a.source/'game/art/ink/clear-window.png')]
        if test.stem in ('test_approved_profiles_browser','test_a05_browser'):args+=['--source',str(a.source)]
        print(f'▶ {test.stem}',flush=True);t=time.perf_counter()
        try:
            result=subprocess.run(args,cwd=ROOT,env=dict(os.environ),capture_output=True,text=True,encoding='utf8',errors='replace',timeout=300 if test.stem=='test_a05_browser' else 180)
            output=(result.stdout+'\n'+result.stderr).strip();ok=result.returncode==0;code=result.returncode
        except subprocess.TimeoutExpired as e:
            output='Timed out';ok=False;code=-1
        seconds=round(time.perf_counter()-t,2)
        results.append({'name':test.stem,'passed':ok,'seconds':seconds,'returncode':code})
        print('\n'.join(output.splitlines()[-30:]),flush=True)
        print(f'{"PASS" if ok else "FAIL"} {test.stem} ({seconds}s)',flush=True)
    report={'kind':'offline browser regression suite','passed':sum(x['passed'] for x in results),'failed':sum(not x['passed'] for x in results),'total':len(results),'seconds':round(time.perf_counter()-start,2),'results':results}
    if a.report:
        target=a.report.resolve()
        if any(target.is_relative_to(ROOT/folder) for folder in ('game','art','writing')):raise ValueError('Use a separate report directory')
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('x',encoding='utf8') as h:json.dump(report,h,indent=2);h.write('\n')
    print(json.dumps(report,indent=2));sys.exit(1 if report['failed'] else 0)
if __name__=='__main__':main()
