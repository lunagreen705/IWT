"""Two-step offline candidate intake UI for the director; no auto approval."""
from pathlib import Path
import argparse
import threading
import queue
import webbrowser

from asset_intake import ROOT, inspect, apply


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=ROOT)
    args=p.parse_args()
    try:
        import tkinter as tk
        from tkinter import ttk,filedialog,messagebox
    except ImportError:
        raise SystemExit('缺 Tkinter。可改用 python tools/asset_intake.py inspect/apply；審稿頁不需安裝。')
    win=tk.Tk()
    win.title('IWT｜A 組候選交件工具（不接入遊戲）')
    win.geometry('780x420')
    frame=ttk.Frame(win,padding=16)
    frame.pack(fill='both',expand=True)
    frame.columnconfigure(1,weight=1)
    ttk.Label(frame,text='A 組交件 → 審稿選件 → 待審候選庫',font=('TkDefaultFont',16,'bold')).grid(row=0,columnspan=3,sticky='w')
    ttk.Label(frame,text='不需網路。只接受支援媒體、不執行 ZIP 內程式、不自動核准。').grid(row=1,columnspan=3,sticky='w',pady=5)
    package,batch,review,plan=(tk.StringVar() for _ in range(4))
    batch.set('a09')
    status=tk.StringVar(value='先選交件來源，再選審稿輸出的上層資料夾。')
    def pick_zip():
        v=filedialog.askopenfilename(filetypes=[('ZIP','*.zip')])
        if v:package.set(v)
    def pick_folder():
        v=filedialog.askdirectory()
        if v:package.set(v)
    def pick_new():
        v=filedialog.askdirectory()
        if v:review.set(str(Path(v)/('IWT-'+batch.get()+'-review')))
    def pick_existing():
        v=filedialog.askdirectory()
        if v:review.set(v)
    def pick_plan():
        v=filedialog.askopenfilename(filetypes=[('候選選件計畫','*.json')])
        if v:plan.set(v)
    def row(i,label,var,actions):
        ttk.Label(frame,text=label).grid(row=i,column=0,sticky='w',pady=5)
        ttk.Entry(frame,textvariable=var).grid(row=i,column=1,sticky='ew',padx=6)
        actions_frame=ttk.Frame(frame);actions_frame.grid(row=i,column=2,sticky='ew')
        for text,command in actions:
            ttk.Button(actions_frame,text=text,command=command).pack(side='left',padx=2)
    row(2,'交件來源',package,[('ZIP',pick_zip),('資料夾',pick_folder)])
    row(3,'批次代碼',batch,[])
    row(4,'審稿資料夾',review,[('新建位置',pick_new),('選既有',pick_existing)])
    row(5,'選件 JSON',plan,[('選取',pick_plan)])
    controls=ttk.Frame(frame);controls.grid(row=6,columnspan=3,sticky='w',pady=12)
    results=queue.Queue();busy=False;buttons=[]
    def run(action):
        nonlocal busy
        if busy:return
        fields=(package.get().strip(),batch.get().strip(),review.get().strip(),plan.get().strip())
        if not fields[2] or (action=='inspect' and not fields[0]) or (action=='apply' and not fields[3]):
            messagebox.showerror('欄位不足','請選取正確的來源／審稿資料夾／選件計畫。');return
        if action=='apply' and not messagebox.askyesno('僅匯入待審候選','確認寫入候選 art/intake/ 與素材清單？不會核准引擎、覆寫原件或發布。'):
            return
        busy=True
        for button in buttons:button.state(['disabled'])
        status.set('檢查與驗證中…')
        def work():
            try:
                pkg,b,rev,pl=fields
                if action=='inspect':
                    result=inspect(args.source,pkg,b,rev)
                    count=sum(x['status']=='可審稿' for x in result['files'])
                    results.put((True,f'審稿已建立：{count} 件可選。請在瀏覽器勾選並下載計畫。',Path(rev)/'review.html'))
                else:
                    result=apply(args.source,rev,pl)
                    results.put((True,f'已匯入 {len(result["files"])} 件待審候選，未接入引擎。',None))
            except Exception as exc:
                results.put((False,str(exc),None))
        threading.Thread(target=work,daemon=True).start()
    def open_review():
        path=Path(review.get()).resolve()/'review.html'
        if path.is_file():webbrowser.open(path.as_uri())
        else:messagebox.showerror('尚未審稿','先建立或選取審稿資料夾。')
    for label,action in [('1 建立審稿',lambda:run('inspect')),('開啟審稿頁',open_review),('2 匯入選件（待審）',lambda:run('apply'))]:
        button=ttk.Button(controls,text=label,command=action);button.pack(side='left',padx=4);buttons.append(button)
    ttk.Separator(frame).grid(row=7,columnspan=3,sticky='ew')
    ttk.Label(frame,textvariable=status,wraplength=720).grid(row=8,columnspan=3,sticky='w',pady=10)
    ttk.Label(frame,text='檢查失敗請先處理錯誤再重試；若清單變更，重新建立審稿資料夾。正式引擎接入仍走總監核准與獨立 QA。',wraplength=720).grid(row=9,columnspan=3,sticky='w')
    def poll():
        nonlocal busy
        try:
            ok,msg,path=results.get_nowait()
        except queue.Empty:
            pass
        else:
            busy=False
            for b in buttons:b.state(['!disabled'])
            status.set(msg)
            if path:webbrowser.open(path.resolve().as_uri())
            if not ok:messagebox.showerror('未匯入',msg)
        win.after(100,poll)
    def close():
        if busy:messagebox.showinfo('請稍候','工作進行中，請等待完成。')
        else:win.destroy()
    win.protocol('WM_DELETE_WINDOW',close)
    poll();win.mainloop()

if __name__=='__main__':main()
