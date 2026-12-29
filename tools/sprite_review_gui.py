"""Author-operated local sprite review form. No network or image writes."""
import json
from pathlib import Path
from sprite_variant_review import ROOT,ROLES,KINDS,review,save_report

def main():
    import tkinter as tk
    from tkinter import ttk,filedialog,messagebox
    root=tk.Tk();root.title('IWT｜私人差分驗收');root.geometry('850x700')
    frame=ttk.Frame(root,padding=12);frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='比較現行母圖與私人候選。純技術檢核，不批准、不提交、不改圖。').pack(anchor='w')
    folder=tk.StringVar();role=tk.StringVar(value='nora');kind=tk.StringVar(value='expression');intent=tk.StringVar();path=tk.StringVar();entries=[];last=None
    row=ttk.Frame(frame);row.pack(fill='x')
    ttk.Entry(row,textvariable=folder,state='readonly').pack(side='left',fill='x',expand=True)
    def choose_folder():
        nonlocal last
        selection=filedialog.askdirectory(mustexist=True)
        if selection and (not entries or messagebox.askyesno('更換資料夾','更換後清空本次候選清單？')):
            folder.set(selection);entries.clear();last=None;path.set('');refresh()
    ttk.Button(row,text='選倉庫外候選資料夾',command=choose_folder).pack(side='left')
    row=ttk.Frame(frame);row.pack(fill='x',pady=5)
    ttk.Combobox(row,textvariable=role,values=ROLES,state='readonly',width=10).pack(side='left')
    ttk.Combobox(row,textvariable=kind,values=KINDS,state='readonly',width=12).pack(side='left')
    ttk.Entry(row,textvariable=path).pack(side='left',fill='x',expand=True)
    def choose_png():
        selected=filedialog.askopenfilename(initialdir=folder.get() or None,filetypes=[('PNG','*.png')])
        if selected:
            try:path.set(Path(selected).resolve().relative_to(Path(folder.get()).resolve()).as_posix())
            except ValueError:messagebox.showerror('位置不符','請選候選資料夾內的 PNG。')
    ttk.Button(row,text='選 PNG',command=choose_png).pack(side='left')
    row=ttk.Frame(frame);row.pack(fill='x')
    ttk.Label(row,text='表演意圖').pack(side='left');ttk.Entry(row,textvariable=intent).pack(side='left',fill='x',expand=True)
    listing=tk.Listbox(frame,height=8);listing.pack(fill='x',pady=5)
    def refresh():
        listing.delete(0,'end')
        for e in entries:listing.insert('end',e['id']+'｜'+e['role']+'／'+e['kind']+'｜'+e['path']+'｜'+e['intent'])
    def add():
        nonlocal last
        if not folder.get() or not path.get() or not intent.get().strip():messagebox.showerror('資料不足','需要候選資料夾、PNG、角色、類型及表演意圖。');return
        n=1;prefix='candidate_'+role.get()+'_'
        while any(e['id']==prefix+str(n) for e in entries):n+=1
        entries.append({'id':prefix+str(n),'role':role.get(),'kind':kind.get(),'path':path.get(),'intent':intent.get().strip()});last=None;refresh();path.set('');intent.set('')
    def remove():
        nonlocal last
        sel=listing.curselection()
        if sel:entries.pop(sel[0]);last=None;refresh()
    ttk.Button(row,text='加入候選',command=add).pack(side='left');ttk.Button(frame,text='移除選取項目（只移除清單）',command=remove).pack(anchor='w')
    log=tk.Text(frame,wrap='word');log.pack(fill='both',expand=True,pady=5)
    def run():
        nonlocal last
        try:
            last=review(ROOT,folder.get(),{'kind':'iwt-sprite-review-v1','entries':entries})
            log.delete('1.0','end');log.insert('end',f"技術通過 {last['technicalPassed']}/{last['count']}，藝術核准仍需總監。\n")
            for e in last['entries']:
                log.insert('end','\n'+e['id']+' '+e['intent']+'\n'+json.dumps(e['delta'],ensure_ascii=False)+'\n')
                for m in e['errors']:log.insert('end','錯誤：'+m+'\n')
                for m in e['warnings']:log.insert('end','提醒：'+m+'\n')
        except Exception as exc:last=None;messagebox.showerror('無法檢查',str(exc))
    def save():
        if last is None:messagebox.showinfo('尚未驗收','先執行檢核。');return
        target=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('JSON','*.json')])
        if target:
            try:save_report(ROOT,folder.get(),target,last);messagebox.showinfo('保存成功','只保存本機文字報告，沒有修改／提交圖片。')
            except Exception as exc:messagebox.showerror('無法保存',str(exc))
    row=ttk.Frame(frame);row.pack(fill='x');ttk.Button(row,text='檢核清單',command=run).pack(side='left');ttk.Button(row,text='保存新 JSON 報告',command=save).pack(side='left')
    root.mainloop()
if __name__=='__main__':main()
