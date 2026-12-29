"""Local author review UI. Candidate-only, no formal source writes."""
import json,threading,webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from chapter_review import prepare,validate_review,approve,stage

ROOT=Path(__file__).resolve().parents[1]
def main():
    win=tk.Tk();win.title('IWT｜章節審閱與核准');win.geometry('1020x760');win.minsize(760,600)
    frame=ttk.Frame(win,padding=12);frame.pack(fill='both',expand=True);frame.columnconfigure(1,weight=1)
    candidate,baseline,review_path,sdk,stage_path,token=[tk.StringVar() for _ in range(6)]
    new=tk.BooleanVar(value=False);ack=tk.BooleanVar(value=False);status=tk.StringVar(value='選擇草稿與基準，建立倉庫外審閱包。');busy=False
    def line(row,label,var,choose=None):
        ttk.Label(frame,text=label).grid(row=row,column=0,sticky='w',pady=3)
        ttk.Entry(frame,textvariable=var).grid(row=row,column=1,sticky='ew',padx=5)
        if choose:ttk.Button(frame,text='選擇',command=choose).grid(row=row,column=2)
    def pick_file(var):
        f=filedialog.askopenfilename(filetypes=[('JSON','*.json')])
        if f:var.set(f)
    def pick_dir(var,new_name=None):
        f=filedialog.askdirectory()
        if f:var.set(str(Path(f)/new_name) if new_name else f)
    line(0,'候選劇情 JSON',candidate,lambda:pick_file(candidate));line(1,'已核准基準 JSON',baseline,lambda:pick_file(baseline))
    ttk.Checkbutton(frame,text='全新章節（沒有基準，明確聲明）',variable=new).grid(row=2,column=1,sticky='w')
    line(3,'審閱資料夾（新建／已存在）',review_path,lambda:pick_dir(review_path))
    line(4,'Ren’Py SDK',sdk,lambda:pick_dir(sdk))
    line(5,'隔離排演新資料夾',stage_path,lambda:pick_dir(stage_path,'IWT-Approved-Rehearsal'))
    line(6,'作者核對後輸入完整指紋',token)
    ttk.Checkbutton(frame,text='已逐項核對全部提示（不等於實機或正式發行核准）',variable=ack).grid(row=7,column=1,sticky='w')
    buttons=ttk.Frame(frame);buttons.grid(row=8,column=0,columnspan=3,sticky='ew',pady=8)
    ttk.Label(frame,textvariable=status,wraplength=900).grid(row=9,column=0,columnspan=3,sticky='w')
    text=tk.Text(frame,wrap='none',height=24);text.grid(row=10,column=0,columnspan=2,sticky='nsew',pady=8);frame.rowconfigure(10,weight=1)
    sb=ttk.Scrollbar(frame,orient='vertical',command=text.yview);sb.grid(row=10,column=2,sticky='ns');text.configure(yscrollcommand=sb.set)
    horizontal=ttk.Scrollbar(frame,orient='horizontal',command=text.xview);horizontal.grid(row=11,column=0,columnspan=2,sticky='ew');text.configure(xscrollcommand=horizontal.set)
    def show(record,diff_path=None):
        text.configure(state='normal');text.delete('1.0','end')
        summary={k:v for k,v in record.items() if k not in ('protected_source','asset_audit')}
        text.insert('end',json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
        if diff_path:
            file=Path(diff_path)
            with file.open(encoding='utf8') as f:diff=f.read(1_000_001)
            text.insert('end','\n=== 差異預覽 ===\n'+diff[:1_000_000])
            if len(diff)>1_000_000:text.insert('end','\n…請開啟完整差異檔再核准。')
        text.configure(state='disabled')
    def run(fn,diff_path=None):
        nonlocal busy
        if busy:return
        busy=True;status.set('處理本機資料…')
        for b in buttons.winfo_children():b.configure(state='disabled')
        def done(result,error=None):
            nonlocal busy
            busy=False
            for b in buttons.winfo_children():b.configure(state='normal')
            if error:status.set(str(error));messagebox.showerror('未完成',str(error));return
            show(result,diff_path);status.set('完成；正式原稿與 game/ 未修改。')
        def work():
            try:result=fn();win.after(0,lambda:done(result))
            except Exception as exc:
                err=str(exc);win.after(0,lambda:done(None,err))
        threading.Thread(target=work,daemon=True).start()
    def prepare_click():
        if not candidate.get() or not review_path.get() or (not new.get() and not baseline.get()):messagebox.showerror('資料不足','需要候選、審閱資料夾及基準，或明確選擇全新章節。');return
        if new.get() and baseline.get():messagebox.showerror('互斥','清空基準或取消全新章節。');return
        c,r,b,n=candidate.get(),review_path.get(),baseline.get(),new.get()
        run(lambda:prepare(ROOT,c,r,b if b else None,n),Path(r)/'review.diff.txt')
    def load_click():
        r=review_path.get()
        if r:run(lambda:validate_review(ROOT,r),Path(r)/'review.diff.txt')
    def approve_click():
        r,t,w=review_path.get(),token.get().strip(),ack.get()
        if not r or not t:messagebox.showerror('核准缺資料','先查看完整差異及輸入審閱指紋。');return
        if not messagebox.askyesno('作者核准候選','我已閱讀完整差異，明確核准目前候選作為正式接入待驗資料；不會覆寫遊戲、正式發行或假冒簽章。'):return
        run(lambda:approve(ROOT,r,t,w))
    def stage_click():
        r,o,s=review_path.get(),stage_path.get(),sdk.get()
        if not all([r,o,s]):messagebox.showerror('缺資料','指定已有核准紀錄的審閱資料夾、全新排演目錄及 SDK。');return
        run(lambda:stage(ROOT,r,o,s))
    def view_diff():
        p=(Path(review_path.get())/'review.diff.txt').resolve()
        if p.is_file():webbrowser.open(p.as_uri())
        else:messagebox.showerror('缺少差異檔','先建立／載入審閱。')
    for label,fn in [('建立審閱包',prepare_click),('核對既有審閱',load_click),('開啟完整差異',view_diff),('作者核准',approve_click),('建立核准隔離排演＋Lint',stage_click)]:
        ttk.Button(buttons,text=label,command=fn).pack(side='left',padx=3)
    def close():
        if busy:messagebox.showinfo('進行中','等目前步驟結束後再關閉。')
        else:win.destroy()
    win.protocol('WM_DELETE_WINDOW',close);win.mainloop()
if __name__=='__main__':main()
