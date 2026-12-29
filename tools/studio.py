"""Offline IWT Studio launcher. Python stdlib GUI; Node/Ren'Py SDK supplied by author."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import sys
import threading
import webbrowser
from local_launcher import discover_sdk, workflow_command

ROOT=Path(__file__).resolve().parents[1]


def command(action, story=None, project=None, sdk=None, preview=False, destination=None, root=ROOT):
    root=Path(root).resolve()
    if action=='diagnostics':return [sys.executable,str(root/'tools/local_launcher.py'),'--diagnostics']+(['--sdk',str(sdk)] if sdk else [])
    if action=='workflow_package':
        if not destination:raise ValueError('請選擇全新的私人測試包目錄')
        return workflow_command(root,story or '',project or '',sdk,preview,False,destination)
    if action=='browser_suite':return [sys.executable,str(root/'tools/browser_suite.py')]
    if action=='chapter_review':return [sys.executable,str(root/'tools/chapter_review_gui.py')]
    if action=='sprite_review':return [sys.executable,str(root/'tools/sprite_review_gui.py')]
    if action=='adoption':return [sys.executable,str(root/'tools/asset_adoption_audit.py')]
    if action=='verify':return [sys.executable,str(root/'tools/verify.py')]
    if action=='workflow':
        if not story or not Path(story).is_file() or not project or Path(project).exists():raise ValueError('選擇作者劇情 JSON 與尚不存在的新排演目錄')
        if not sdk or not (Path(sdk)/('renpy.exe' if os.name=='nt' else 'renpy.sh')).is_file():raise ValueError('先選擇有效 Ren’Py SDK')
        return [sys.executable,str(root/'tools/rehearsal_workflow.py'),str(Path(story).resolve()),str(Path(project).resolve()),'--sdk',str(Path(sdk).resolve())]+(['--preview-assets'] if preview else [])
    if action=='build':
        if not shutil.which('node'):raise ValueError('找不到 Node.js')
        if not story or not Path(story).is_file():raise ValueError('請選擇劇情邏輯 JSON')
        if not project or Path(project).exists():raise ValueError('輸出要選尚未存在的全新排演資料夾')
        argv=[sys.executable,str(root/'tools/build_rehearsal.py'),str(Path(story).resolve()),str(Path(project).resolve())]
        return argv+(['--preview-assets'] if preview else [])
    if not sdk:raise ValueError('選擇已安裝的 Ren’Py SDK 8.6.2')
    sdk=Path(sdk).resolve();exe=sdk/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    if not exe.is_file():raise ValueError('找不到 Ren’Py SDK 啟動檔')
    if action in ('test_logic','test_direction','test_opening','test_ui','test_localization','test_visual','test_interaction','test_evidence','test_glass','test_mask','test_mixer','test_cue_conditions','test_profile','test_performance'):
        test={'test_logic':'test_story_engine.py','test_direction':'test_directed_rehearsal.py','test_opening':'test_directed_opening.py','test_ui':'test_rehearsal_ui.py','test_localization':'test_localization_engine.py','test_visual':'test_rehearsal_visual.py','test_interaction':'test_interaction_engine.py','test_evidence':'test_evidence_engine.py','test_glass':'test_glass_engine.py','test_mask':'test_mask_engine.py','test_mixer':'test_mixer_engine.py','test_cue_conditions':'test_cue_conditions_engine.py','test_profile':'profile_rehearsal.py','test_performance':'test_performance_engine.py'}[action]
        return [sys.executable,str(root/'tools'/test),str(sdk)]
    if not project:raise ValueError('先選擇建置完成的隔離排演資料夾')
    project=Path(project).resolve();report=project/'rehearsal-report.json'
    if not report.is_file():raise ValueError('找不到隔離排演報告，請勿選正式 IWT 遊戲')
    metadata=json.loads(report.read_text(encoding='utf8'))
    if metadata.get('kind')!='IWT isolated rehearsal':raise ValueError('不是 IWT 隔離排演專案')
    if action=='lint':return [str(exe),str(project),'lint','--error-code']
    if action=='play':return [str(exe),str(project)]
    if action=='package':
        if metadata.get('resume_only'):raise ValueError('可攜進度恢復排演含私人路線，不可打包')
        if metadata.get('preview_assets') or any(a.get('preview_only') for a in metadata.get('asset_copies',[])):raise ValueError('包含私下預覽素材的排演不可打包')
        if metadata.get('package_policy')!='private-qa-v1':raise ValueError('請用新版建置工具重新建立排演，避免未設定包名或原稿外漏。')
        for item in metadata.get('asset_copies',[]):
            media=(project/'game'/item['media_path']).resolve()
            if not media.is_relative_to((project/'game/editor_media').resolve()) or not media.is_file() or hashlib.sha256(media.read_bytes()).hexdigest()!=item['source_sha256']:raise ValueError('排演素材已變更或缺檔，請重新建置。')
        expected={item['media_path'] for item in metadata.get('asset_copies',[])}
        actual={x.relative_to(project/'game').as_posix() for x in (project/'game/editor_media').rglob('*') if x.is_file()}
        if expected!=actual:raise ValueError('發現未登記的排演素材，請重新建置。')
        allowed={'draft.rpy','directed_runtime.rpy','direction_data.rpy','start.rpy','shared_trace_art.rpy','rehearsal_ui.rpy'}
        if {x.name for x in (project/'game').glob('*.rpy')}!=allowed:raise ValueError('排演含額外腳本，請建立乾淨專案。')
        if not destination:raise ValueError('選擇新建的輸出資料夾')
        destination=Path(destination).resolve()
        if destination.exists():raise ValueError('請使用全新打包輸出資料夾，不覆寫既有檔案')
        if destination.is_relative_to(project) or destination.is_relative_to(root/'game'):raise ValueError('不得將打包輸出放入遊戲或排演專案內')
        return [str(exe),str(sdk/'launcher'),'distribute',str(project),'--package','pc','--no-update','--destination',str(destination)]
    raise ValueError('未知工作')


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--open',choices=['workspace','script','assets','characters','timeline','story','graph','localization']);args=parser.parse_args()
    editors={'workspace':'workspace.html','script':'index.html','assets':'assets.html','characters':'characters.html','timeline':'timeline.html','story':'story.html','graph':'graph.html','localization':'localization.html'}
    if args.open:webbrowser.open((ROOT/'editor'/editors[args.open]).as_uri());return
    try:import tkinter as tk;from tkinter import ttk,filedialog,messagebox
    except ImportError:raise SystemExit('此 Python 未安裝 Tkinter。請直接開起 editor/index.html 並使用 build_rehearsal.py。')
    window=tk.Tk();window.title('IWT Studio | 離線遊戲技術工作台');window.geometry('900x680');window.minsize(720,540)
    frame=ttk.Frame(window,padding=14);frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='IWT Studio · 離線工具',font=('TkDefaultFont',16,'bold')).pack(anchor='w')
    links=ttk.Frame(frame);links.pack(fill='x',pady=8)
    for id,text in [('workspace','統一工作區'),('script','劇本'),('assets','素材構圖'),('characters','角色設定'),('timeline','分鏡'),('story','條件留痕'),('graph','分支節點'),('localization','翻譯校對')]:ttk.Button(links,text=text,command=lambda key=id:webbrowser.open((ROOT/'editor'/editors[key]).as_uri())).pack(side='left',padx=3)
    form=ttk.Frame(frame);form.pack(fill='x');form.columnconfigure(1,weight=1)
    story,project,sdk,dest=(tk.StringVar() for _ in range(4));preview=tk.BooleanVar(value=False)
    found_sdk=discover_sdk(ROOT)
    if found_sdk:sdk.set(str(found_sdk))
    def row(i,label,var,chooser):ttk.Label(form,text=label).grid(row=i,column=0,sticky='w',padx=4,pady=5);ttk.Entry(form,textvariable=var).grid(row=i,column=1,sticky='ew',padx=4);ttk.Button(form,text='選擇',command=chooser).grid(row=i,column=2,padx=4)
    def select_file():
        sel=filedialog.askopenfilename(filetypes=[('IWT 邏輯 JSON','*.json')]);
        if sel:story.set(sel)
    def select_dir(var):
        sel=filedialog.askdirectory(mustexist=True)
        if sel:var.set(sel)
    def new_dir(var,name):
        parent=filedialog.askdirectory(mustexist=True)
        if parent:var.set(str(Path(parent)/name))
    row(0,'劇情邏輯 JSON',story,select_file);row(1,'排演專案路徑',project,lambda:new_dir(project,'IWT-Rehearsal'));row(2,'Ren’Py SDK 目錄',sdk,lambda:select_dir(sdk));row(3,'打包新資料夾',dest,lambda:new_dir(dest,'IWT-Private-QA'))
    ttk.Checkbutton(frame,text='只供私下審稿：允許複製候選素材（禁止打包）',variable=preview).pack(anchor='w',pady=5)
    ttk.Label(frame,text='正式 game/ 與 art/ 不會被修改。打包僅為已核准素材的私人測試件，不會發布。').pack(anchor='w')
    toolbar=ttk.Frame(frame);toolbar.pack(fill='x',pady=8);logs=tk.Text(frame,height=18,wrap='word',state='disabled');logs.pack(fill='both',expand=True)
    q=queue.Queue();running={'process':None,'busy':False};buttons=[]
    def append(text):logs.configure(state='normal');logs.insert('end',text);logs.see('end');logs.configure(state='disabled')
    def run(action):
        if running['busy']:return
        try:argv=command(action,story.get(),project.get(),sdk.get(),preview.get(),dest.get())
        except Exception as exc:messagebox.showerror('無法啟動',str(exc));return
        if action in ('package','workflow_package') and not messagebox.askyesno('建立私人驗收包','確認建置私人 QA 排演包？不會發布，正式發行仍需總監核可。'):return
        running['busy']=True
        for button in buttons:button.state(['disabled'])
        append('\n▶ '+subprocess.list2cmdline(argv)+'\n')
        def worker():
            try:
                process=subprocess.Popen(argv,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace');running['process']=process
                for line in process.stdout:q.put(('log',line))
                q.put(('log',f'完成，結束碼：{process.wait()}\n'))
            except Exception as exc:q.put(('log',str(exc)+'\n'))
            finally:q.put(('done',None))
        threading.Thread(target=worker,daemon=True).start()
    for index,(action,text) in enumerate([('diagnostics','離線環境診斷'),('workflow_package','一鍵私人 QA'),('workflow','預檢＋建置＋Lint'),('build','建立排演'),('lint','Lint'),('play','試玩'),('verify','全庫檢查'),('browser_suite','瀏覽器全回測'),('adoption','正式接入盤點'),('sprite_review','私人差分驗收'),('chapter_review','章節審閱與核准'),('test_logic','邏輯回測'),('test_direction','演出回測'),('test_opening','04-B 回測'),('test_ui','UI 回測'),('test_localization','翻譯回測'),('test_visual','長文視覺回測'),('test_interaction','互動回測'),('test_evidence','證物回測'),('test_glass','彩窗回測'),('test_mask','遮罩回測'),('test_mixer','混音回測'),('test_cue_conditions','條件演出回測'),('test_profile','六人效能量測'),('test_performance','低負載回測'),('package','私人測試包')]):
        b=ttk.Button(toolbar,text=text,command=lambda a=action:run(a));b.grid(row=index//5,column=index%5,padx=2,pady=2,sticky='w');buttons.append(b)
    def poll():
        while not q.empty():
            kind,data=q.get_nowait()
            if kind=='log':append(data)
            else:
                running['busy']=False;running['process']=None
                for button in buttons:button.state(['!disabled'])
        window.after(100,poll)
    def close():
        if running['busy']:
            messagebox.showinfo('工作進行中','等待目前的建置／試玩程序結束後再關閉。');return
        window.destroy()
    window.protocol('WM_DELETE_WINDOW',close);poll();window.mainloop()

if __name__=='__main__':main()
