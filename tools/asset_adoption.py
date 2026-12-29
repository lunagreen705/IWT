"""Explicit offline adoption of selected existing IWT candidate media, not a release."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

from build_catalog import PREVIEW, mappings, render, verify_catalog
from check_assets import FIELDS, check_media

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "docs/assets.csv"
CATALOG = "game/catalog.rpy"
JOURNAL = ".iwt-asset-adoption"
SCHEMA = "iwt-adoption-plan-v1"
SHA = re.compile(r"^[0-9a-f]{64}$")
ID = re.compile(r"^[a-z][a-z0-9_]{0,95}$")
GROUPS = {
    "背景": "background", "事件圖": "cg", "CG": "cg", "CG 原畫": "cg", "事件插畫": "cg", "事件CG":"cg", "事件 CG":"cg",
    "道具": "prop", "道具美術": "prop",
    "環境音": "amb", "音效": "sfx", "介面音效": "sfx", "原創配樂": "bgm", "配樂": "bgm",
}
AUDIO = {"amb", "sfx", "bgm"}
TYPE_NAMES = {"background":"背景", "cg":"事件CG", "prop":"道具", "amb":"環境音", "sfx":"音效", "bgm":"原創配樂"}
CUE_REF = "editor/part1-cue-reference.js"
BINDINGS = "writing/part1-bindings.json"
PART1_SOURCE = "writing/part1-source.json"
PAIR = {"sheet_w17_old", "sheet_w17_new"}
MAX_BYTES = 200 * 1024**2


def digest(data):
    return hashlib.sha256(data).hexdigest()


def plain(root, rel, *, missing=False, directory=False):
    if not isinstance(rel, str) or not rel or not rel.startswith(("art/", "game/", "docs/", "editor/", "writing/")) or "\\" in rel or ":" in rel or any(p in ("", ".", "..") for p in rel.split("/")):
        raise ValueError(f"禁止此路徑：{rel}")
    root = Path(root).resolve()
    path = root
    for i, part in enumerate(rel.split("/")):
        path /= part
        if path.is_symlink():
            raise ValueError(f"禁止符號連結：{rel}")
        if not path.exists():
            if missing:
                continue
            raise ValueError(f"缺檔：{rel}")
        s = path.lstat()
        if getattr(s, "st_file_attributes", 0) & 0x400:
            raise ValueError(f"禁止重解析點：{rel}")
        expected_dir = i < len(rel.split("/")) - 1 or directory
        if expected_dir and not stat.S_ISDIR(s.st_mode):
            raise ValueError(f"應為資料夾：{path}")
        if not expected_dir and (not stat.S_ISREG(s.st_mode) or s.st_nlink != 1):
            raise ValueError(f"必須是單一普通檔案：{path}")
    return path


def read_media(root, rel):
    p = plain(root, rel)
    if p.stat().st_size > MAX_BYTES:
        raise ValueError(f"單一素材超過 200 MiB：{rel}")
    return p.read_bytes()


def rows_from(data):
    csv_rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    if csv_rows.fieldnames != FIELDS:
        raise ValueError("素材清單欄位錯誤")
    result = list(csv_rows)
    if any(None in row or None in row.values() for row in result) or len({r["id"] for r in result}) != len(result):
        raise ValueError("素材清單欄位或 ID 重複")
    return result


def serialize(rows):
    out = io.StringIO(newline="")
    w = csv.DictWriter(out, FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode("utf-8")


def registry(root):
    return rows_from(plain(root, REGISTRY).read_bytes())


def category(row):
    return GROUPS.get(row["類別"])


def source_reason(row, chosen=None):
    if row["審核"] not in ("待審", "已完成") or row["使用"] not in ("待接入", "參考"):
        return "需修正、尚未製作、已接入或非候選；須先完成審稿／修正"
    group = category(row)
    path = row["路徑"]
    if row["類別"] in ("待分類圖像", "聲音候選"):
        allowed = ("background","cg","prop") if row["類別"] == "待分類圖像" else tuple(AUDIO)
        if chosen and chosen not in allowed:
            return "總監指定類別與來源媒體不相容"
        group = chosen or allowed[0]
    elif chosen and chosen != group:
        return "總監指定類別與登記類別不同"
    if not group:
        return "本工具不接入角色、圖層、特效、母帶、UI 或其他專用素材"
    if not path or not path.startswith(("art/", "game/art/backdrops/")):
        return "僅已登記的原始／候選媒體可接入"
    ext = PurePosixPath(path).suffix
    if ext not in ({".ogg"} if group in AUDIO else {".png", ".webp"}):
        return "不支援此格式；A 組須交付 PNG/WebP 或 48kHz Vorbis OGG"
    return None


def list_candidates(root=ROOT):
    result = []
    for row in registry(root):
        reason = source_reason(row)
        if not reason:
            result.append({"id": row["id"], "group": category(row), "category": row["類別"], "review": row["審核"], "context": row["場景或事件"], "path": row["路徑"], "spec": row["規格"]})
    return result


def destination(row, key, group):
    ext = PurePosixPath(row["路徑"]).suffix
    if key.startswith(("spr_", "a05_engine_", "source_")):
        raise ValueError(f"目標為專用／保存 ID，不允許：{key}")
    if group in AUDIO:
        if not key.startswith(group + "_"):
            raise ValueError(f"音訊 ID 必須以 {group}_ 開頭")
        return f"game/audio/{group}/{key}.ogg"
    if key.startswith(("amb_", "sfx_", "bgm_")):
        raise ValueError("畫面不可指定音訊 ID")
    if key in PREVIEW:
        if group not in ("background", "cg") or ext != ".png":
            raise ValueError(f"{key} 正式場景須 PNG")
        return f"game/art/stage/{key}.png"
    if key in PAIR:
        if group != "prop" or ext != ".png":
            raise ValueError(f"{key} 須 RGBA PNG")
        return f"game/art/sheets/{key}.png"
    folder = "props" if group == "prop" else "stage"
    return f"game/art/{folder}/{key}{ext}"


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def baseline(root):
    result = {}
    for rel in (REGISTRY, CATALOG, "editor/approved-profiles.js", CUE_REF, BINDINGS, PART1_SOURCE):
        if rel not in (REGISTRY, CATALOG) and not (root / rel).exists():
            continue
        result[rel] = digest(plain(root, rel).read_bytes())
    return result


def cue_reference(root):
    from part1_bindings import reference
    return reference(json.loads(plain(root, PART1_SOURCE).read_text(encoding="utf-8")), root=root, verify_files=True)


def binding_witness(root, original):
    if BINDINGS not in original:
        return None
    if CUE_REF not in original or PART1_SOURCE not in original:
        raise ValueError("已存在第一部綁定，但缺少生成參考檔／原稿")
    from part1_bindings import read_mapping, witness_mapping
    current = read_mapping(plain(root,BINDINGS))
    return witness_mapping(current, cue_reference(root), root=root)


def make_plan(root, selections, *, validate_base=True):
    root = Path(root).resolve()
    if (root / JOURNAL).exists():
        raise ValueError("前次接入尚未完成／已鎖定，先確認專案與日誌")
    original = baseline(root)
    if validate_base:
        verify_catalog(root)
    rows = registry(root)
    byid = {r["id"]: r for r in rows}
    targets, sources, occupied = set(), set(), {r["路徑"].casefold() for r in rows if r["路徑"]}
    entries = []
    for selection in selections:
        src, target = selection[:2]
        chosen = selection[2] if len(selection) > 2 else None
        if not isinstance(src, str) or not isinstance(target, str) or not ID.fullmatch(src) or not ID.fullmatch(target):
            raise ValueError("素材 ID 格式錯誤")
        if src in sources or target in targets:
            raise ValueError("每次接入只允許每個候選／目標各一筆")
        if src not in byid:
            raise ValueError(f"找不到候選：{src}")
        row = byid[src]
        prior = byid.get(target)
        group = chosen or category(row)
        if not group:
            raise ValueError(f"{src} 尚未分類，必須由總監明示目標類別")
        if reason := source_reason(row, group):
            raise ValueError(f"{src}：{reason}")
        if prior and (prior["使用"] == "引擎" or (prior["id"] != src and category(prior) != group)):
            raise ValueError(f"目標 {target} 已接入或類別不符；不允許覆寫")
        if prior and prior["路徑"] and f"source_{target}" in byid:
            raise ValueError(f"來源保留 ID 已存在：source_{target}，先整理清單")
        p = plain(root, row["路徑"])
        # Source metadata must already match official file format before plan creation.
        check_media(p, row)
        media = read_media(root, row["路徑"])
        dest = destination(row, target, group)
        if dest.casefold() in occupied or plain(root, dest, missing=True).exists():
            raise ValueError(f"目的檔存在或已登記，不允許覆寫：{dest}")
        # Existing case-insensitive aliases are unsafe even on case-sensitive Linux.
        parent = (root / dest).parent
        if parent.is_dir() and any(x.name.casefold() == Path(dest).name.casefold() for x in parent.iterdir()):
            raise ValueError(f"目的檔大小寫衝突：{dest}")
        if target in PAIR:
            check_media(p, {**row, "id": target})
        entries.append({"source_id": src, "source_path": row["路徑"], "source_sha256": digest(media), "bytes": len(media),
                        "target_id": target, "target_path": dest, "category": row["類別"], "group": group,
                        "context": prior["場景或事件"] if prior else row["場景或事件"],
                        "preserved_target_path": prior["路徑"] if prior else "", "preserved_id": f"source_{target}" if prior and prior["路徑"] else ""})
        occupied.add(dest.casefold())
        sources.add(src)
        targets.add(target)
    if not entries:
        raise ValueError("至少選擇一個候選")
    # Avoid dependencies in the same plan (src row must not be silently rewritten by another entry).
    if any(e["source_id"] in targets and e["source_id"] != e["target_id"] for e in entries):
        raise ValueError("同一批候選與目標交叉使用，請分次接入")
    live = {r["id"] for r in rows if r["使用"] == "引擎"} | targets
    if PAIR & live and not PAIR <= live:
        raise ValueError("正式 W-17 舊／新圖紙須同批接入且由總監核對版本")
    witness = binding_witness(root, original)
    plan = {"kind": SCHEMA, "baseline": original, "entries": sorted(entries, key=lambda e:e["target_id"]), "binding_witness":witness, "formal_release_approved": False}
    plan["plan_sha256"] = digest(canonical(plan))
    return plan


def new_registry(rows, plan):
    byid = {r["id"]: r for r in rows}
    rewritten = {r["id"]: dict(r) for r in rows}
    added = []
    for e in plan["entries"]:
        src, target = e["source_id"], e["target_id"]
        source = byid[src]
        old = byid.get(target)
        if old:
            if old["路徑"]:
                # Retain source path byte-for-byte, plus original approval state, without engine use.
                kept = dict(old)
                kept["id"] = e["preserved_id"]
                kept["使用"] = "參考"
                kept["備註"] += f"｜正式接入前來源保存；對應 {target}，原件不改"
                added.append(kept)
            del rewritten[target]
        new = dict(source)
        new.update({"id":target, "審核":"已完成", "使用":"引擎", "路徑":e["target_path"], "場景或事件":e["context"]})
        new["類別"] = TYPE_NAMES[e["group"]]
        new["備註"] = f"總監已逐項核准本機接入｜來源 {e['source_path']}｜SHA-256 {e['source_sha256']}｜計畫 {plan['plan_sha256']}｜未代表正式發行"
        added.append(new)
    return list(rewritten.values()) + added


def write_atomic(path, data):
    path = Path(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".iwt-adopt-", delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def token(plan):
    return "ADOPT-" + plan["plan_sha256"][:12]


def verify_plan(root, plan):
    if not isinstance(plan, dict) or plan.get("kind") != SCHEMA or not isinstance(plan.get("entries"), list):
        raise ValueError("不是有效的接入計畫")
    expected = make_plan(root, [(x["source_id"], x["target_id"], x["group"]) for x in plan["entries"]])
    if expected != plan:
        raise ValueError("清單、原檔、計畫或目的檔已變更，請重新計畫和核准")
    return expected


def apply(root, plan, confirmation, rights, *, progress=None):
    root = Path(root).resolve()
    if not isinstance(plan, dict) or not isinstance(plan.get("plan_sha256"), str) or not SHA.fullmatch(plan["plan_sha256"]):
        raise ValueError("計畫摘要格式錯誤")
    if confirmation != token(plan) or rights is not True:
        raise ValueError("需輸入本次計畫確認代碼與逐項確認權利，才可接入")
    verify_plan(root, plan)
    journal = root / JOURNAL
    journal.mkdir(mode=0o700)
    created = []
    made_dirs = []
    original = {}
    written = {}
    completed = False
    try:
        # Freeze original CSV/catalogue in a local journal before any repository changes.
        for rel in plan["baseline"]:
            p = plain(root, rel)
            b = p.read_bytes()
            if digest(b) != plan["baseline"][rel]:
                raise ValueError("規格或清單已被修改")
            original[rel] = b
            if rel in (REGISTRY, CATALOG, CUE_REF):
                (journal / (p.name + ".before")).write_bytes(b)
        (journal / "plan.json").write_bytes(canonical(plan))
        # Rehash all selected source bytes and stage in memory before mutating files.
        media = {}
        for e in plan["entries"]:
            b = read_media(root, e["source_path"])
            if len(b) != e["bytes"] or digest(b) != e["source_sha256"]:
                raise ValueError("來源檔已變更，請重新核准")
            media[e["target_id"]] = b
        for e in plan["entries"]:
            dst = plain(root, e["target_path"], missing=True)
            if dst.exists():
                raise ValueError(f"目的已存在：{dst}")
            cursor = dst.parent
            missing_dirs = []
            while not cursor.exists():
                missing_dirs.append(cursor)
                cursor = cursor.parent
            for folder in reversed(missing_dirs):
                folder.mkdir()
                made_dirs.append(folder)
            if progress:
                progress(f"接入 {e['target_id']}")
            with dst.open("xb") as w:
                created.append(dst)
                w.write(media[e["target_id"]])
                w.flush()
                os.fsync(w.fileno())
        # Keep the source rows and all pre-existing engine IDs, use authoritative catalog compiler.
        next_bytes = serialize(new_registry(rows_from(original[REGISTRY]), plan))
        if plain(root, REGISTRY).read_bytes() != original[REGISTRY]:
            raise ValueError("接入中清單被其他程式修改")
        write_atomic(root / REGISTRY, next_bytes)
        written[REGISTRY] = next_bytes
        compiled = render(root).encode("utf-8")
        if plain(root, CATALOG).read_bytes() != original[CATALOG]:
            raise ValueError("接入中引擎清單被其他程式修改")
        write_atomic(root / CATALOG, compiled)
        written[CATALOG] = compiled
        verify_catalog(root)
        live, _ = mappings(root)
        for e in plan["entries"]:
            if live.get(e["target_id"]) != e["target_path"][5:] or digest(plain(root, e["target_path"]).read_bytes()) != e["source_sha256"] or digest(read_media(root, e["source_path"])) != e["source_sha256"]:
                raise ValueError("新素材或原件雜湊核對失敗")
        if (root / "art/source-import.json").exists():
            from check_source_import import verify_source_import
            verify_source_import(root)
        mapping_review = None
        if CUE_REF in original:
            # Generated presentation catalogue refresh only; installed author mapping never changed.
            from build_part1_bindings import render_ref
            ref = cue_reference(root)
            cue_bytes = render_ref(ref).encode("utf-8")
            if plain(root, CUE_REF).read_bytes() != original[CUE_REF]:
                raise ValueError("接入中演出參考被其他程式修改")
            if cue_bytes != original[CUE_REF]:
                write_atomic(root / CUE_REF, cue_bytes)
                written[CUE_REF] = cue_bytes
            witness = plan["binding_witness"]
            if witness:
                from part1_bindings import migrate_catalog
                if plain(root,BINDINGS).read_bytes() != original[BINDINGS]:
                    raise ValueError("接入中綁定檔被其他程式修改")
                if witness["catalogRevision"] != ref["catalogRevision"]:
                    mapping_review = migrate_catalog(witness, ref, root=root)
        # Generic media cannot mutate character profile rows. Existing generated profile remains bit-exact.
        if "editor/approved-profiles.js" in original and plain(root, "editor/approved-profiles.js").read_bytes() != original["editor/approved-profiles.js"]:
            raise ValueError("角色規格已被其他程式修改")
        completed = True
        return {"kind":"iwt-asset-adoption-result", "plan_sha256":plan["plan_sha256"], "adopted":plan["entries"], "approved_engine_assets":len(live), "catalog_verified":True, "mapping_review_candidate": mapping_review, "formal_release_approved":False}
    except BaseException:
        rollback_errors = []
        for rel, current in reversed(list(written.items())):
            try:
                if plain(root, rel).read_bytes() != current:
                    raise ValueError(f"其他程式已修改 {rel}；請檢查日誌")
                write_atomic(root / rel, original[rel])
            except Exception as exc:
                rollback_errors.append(str(exc))
        for dst in reversed(created):
            try:
                dst.unlink(missing_ok=True)
            except OSError as exc:
                rollback_errors.append(str(exc))
        for d in reversed(made_dirs):
            try:
                d.rmdir()
            except OSError:
                pass
        if rollback_errors:
            raise RuntimeError("接入未完成，回復遇到問題；保留 .iwt-asset-adoption 日誌：" + "；".join(rollback_errors))
        completed = True  # rollback succeeded, journal no longer needed
        raise
    finally:
        if completed:
            shutil.rmtree(journal)


def save_plan(path, plan):
    path = Path(path)
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(plan, out, ensure_ascii=False, indent=2)
        out.write("\n")


def selections_from(args):
    result = []
    for spec in args:
        selected, _, group = spec.partition(":")
        src, sep, target = selected.partition("=")
        result.append((src, target if sep else src, group or None))
    return result


def preview(path):
    # Path already validated as a local registered PNG/WebP/OGG file.
    if os.name == "nt":
        os.startfile(str(path))
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])


def gui(root=ROOT):
    import queue
    import threading
    import tkinter as tk
    from tkinter import ttk, messagebox, filedialog, simpledialog
    root = Path(root).resolve()
    try:
        window = tk.Tk()
    except tk.TclError as exc:
        raise RuntimeError("無法啟動圖形介面。可用 list / plan / apply 命令列。") from exc
    window.title("IWT｜總監素材接入")
    window.geometry("1000x660")
    frame = ttk.Frame(window, padding=16)
    frame.pack(fill="both", expand=True)
    ttk.Label(frame, text="將指定的 A 組候選接入引擎", font=("TkDefaultFont", 16, "bold")).pack(anchor="w")
    ttk.Label(frame, text="逐一審看／試聽 → 加入清單 → 生成雜湊鎖定計畫 → 確認接入。未確認不寫檔。").pack(anchor="w")
    box = ttk.Treeview(frame, columns=("group", "review", "context", "path"), show="tree headings", selectmode="browse", height=12)
    box.heading("#0", text="候選 ID")
    for k, v, width in (("group","類別",100),("review","目前審核",90),("context","劇情",120),("path","原件位置",440)):
        box.heading(k, text=v)
        box.column(k, width=width)
    box.pack(fill="both", expand=True, pady=8)
    status = tk.StringVar(value="尚未選定")
    selected = {}
    candidates = {}
    controls = ttk.Frame(frame)
    controls.pack(fill="x")
    target = tk.StringVar()
    ttk.Label(controls, text="目標引擎 ID（可留空＝候選 ID）").pack(side="left")
    ttk.Entry(controls, textvariable=target, width=22).pack(side="left", padx=5)
    class_choice = tk.StringVar(value="沿用登記類別")
    ttk.Combobox(controls, textvariable=class_choice, state="readonly", width=13, values=["沿用登記類別"]+list(TYPE_NAMES.values())).pack(side="left")
    q = queue.Queue()
    busy = False
    buttons = []

    def fresh():
        candidates.clear()
        box.delete(*box.get_children())
        for item in list_candidates(root):
            candidates[item["id"]] = item
            box.insert("", "end", iid=item["id"], text=item["id"], values=(item["category"], item["review"], item["context"], item["path"]))

    def current():
        ids = box.selection()
        if not ids:
            raise ValueError("先選一項候選")
        return ids[0]

    def see():
        try:
            item = candidates[current()]
            path = plain(root, item["path"])
            check_media(path, next(r for r in registry(root) if r["id"] == item["id"]))
            preview(path)
        except Exception as exc:
            messagebox.showerror("無法預覽", str(exc))

    def update():
        status.set("待接入選擇：" + "、".join(f"{a} → {b[0]} ({TYPE_NAMES.get(b[1], b[1] or '原類別')})" for a, b in selected.items()) if selected else "尚未選定")

    def add():
        try:
            src = current()
            dst = target.get().strip() or src
            if not ID.fullmatch(dst):
                raise ValueError("目標 ID 必須使用小寫英文、數字和底線")
            group = next((k for k,v in TYPE_NAMES.items() if v == class_choice.get()), None)
            selected[src] = (dst, group)
            class_choice.set("沿用登記類別")
            target.set("")
            update()
        except Exception as exc:
            messagebox.showerror("無法加入", str(exc))

    def plan_then_apply():
        nonlocal busy
        if busy:
            return
        try:
            plan = make_plan(root, [(src,dst,group) for src,(dst,group) in selected.items()])
        except Exception as exc:
            messagebox.showerror("無法建立接入計畫", str(exc))
            return
        details = "\n".join(f"{e['source_id']} → {e['target_id']} ({TYPE_NAMES[e['group']]})\n{e['target_path']}\nSHA-256 {e['source_sha256']}" for e in plan["entries"])
        save = filedialog.asksaveasfilename(title="將審核計畫另存；不覆寫", defaultextension=".json", initialfile="IWT-adoption-plan.json", filetypes=[("JSON","*.json")])
        if not save:
            return
        try:
            save_plan(save, plan)
        except OSError as exc:
            messagebox.showerror("無法儲存計畫", str(exc))
            return
        review_path = Path(save).with_name(Path(save).stem + "-bindings-reviewed.json")
        if plan["binding_witness"] and review_path.exists():
            messagebox.showerror("無法接入", "待審綁定輸出已存在；請另存新計畫名稱。")
            return
        if not messagebox.askyesno("總監最終核准", f"{details}\n\n我已逐項審看／試聽，核對權利、角色與劇情版本；確認只把這批素材接入本機引擎。這不是正式發行。"):
            return
        entered = simpledialog.askstring("確認代碼", f"為防誤操作，請輸入：{token(plan)}")
        if entered != token(plan):
            messagebox.showinfo("未接入", "確認代碼未吻合。原件和引擎均未改。")
            return
        busy = True
        for b in buttons:
            b.state(["disabled"])
        def worker():
            try:
                result = apply(root, plan, entered, True, progress=lambda s:q.put(("p", s)))
                text = f"接入 {len(result['adopted'])} 項，已核對原件及引擎白名單。請重新整理 cue 工作台並進行實機試演。"
                if result["mapping_review_candidate"]:
                    try:
                        save_plan(review_path, result["mapping_review_candidate"])
                        text += "\n既有綁定未修改，新的待審綁定已儲存： " + str(review_path)
                    except OSError:
                        text += "\n素材已接入，但待審綁定另存失敗。可執行 review-map 命令，由已保存的接入計畫取回。"
                q.put(("ok",text))
            except Exception as exc:
                q.put(("err", str(exc)))
        threading.Thread(target=worker, daemon=True).start()

    def poll():
        nonlocal busy
        while True:
            try:
                kind, message = q.get_nowait()
            except queue.Empty:
                break
            if kind == "p":
                status.set(message)
                continue
            busy = False
            for b in buttons:
                b.state(["!disabled"])
            if kind == "ok":
                selected.clear()
                fresh()
                update()
                messagebox.showinfo("接入完成", message)
            else:
                messagebox.showerror("未完成", message)
        window.after(100, poll)

    for label, action in [("審看／試聽", see), ("加入選定", add), ("清空選定", lambda:(selected.clear(),update())), ("儲存計畫並核准接入", plan_then_apply)]:
        b = ttk.Button(controls, text=label, command=action)
        b.pack(side="left", padx=2)
        buttons.append(b)
    ttk.Label(frame, textvariable=status, wraplength=920).pack(anchor="w", pady=8)
    ttk.Label(frame, text="提醒：需修正、尚未製作、角色差分、母帶以及現有引擎素材不可直接接入。W-17 必須先核對作者版本。").pack(anchor="w")
    def close():
        if busy:
            messagebox.showinfo("工作進行中", "請等待接入／回復完成。")
        else:
            window.destroy()
    window.protocol("WM_DELETE_WINDOW", close)
    fresh()
    poll()
    window.mainloop()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, default=ROOT)
    sub = p.add_subparsers(dest="action")
    sub.add_parser("gui")
    sub.add_parser("list")
    draft = sub.add_parser("plan")
    draft.add_argument("output", type=Path)
    draft.add_argument("selections", nargs="+", help="candidate_id 或 candidate_id=engine_id")
    commit = sub.add_parser("apply")
    commit.add_argument("plan", type=Path)
    commit.add_argument("--confirm", required=True)
    commit.add_argument("--rights-confirmed", action="store_true")
    review = sub.add_parser("review-map", help="由已保存接入計畫取回重新核對的待審綁定")
    review.add_argument("plan", type=Path)
    review.add_argument("output", type=Path)
    a = p.parse_args(argv)
    try:
        if a.action in (None, "gui"):
            gui(a.source)
            return 0
        if a.action == "list":
            result = list_candidates(a.source)
        elif a.action == "plan":
            result = make_plan(a.source, selections_from(a.selections))
            save_plan(a.output, result)
            result = {**result, "confirmation_code": token(result)}
        elif a.action == "apply":
            result = apply(a.source, json.loads(a.plan.read_text(encoding="utf-8")), a.confirm, a.rights_confirmed)
        else:
            from part1_bindings import migrate_catalog
            plan = json.loads(a.plan.read_text(encoding="utf-8"))
            signed = {k:v for k,v in plan.items() if k != "plan_sha256"}
            if plan.get("kind") != SCHEMA or digest(canonical(signed)) != plan.get("plan_sha256") or not plan.get("binding_witness"):
                raise ValueError("計畫無有效綁定見證")
            result = migrate_catalog(plan["binding_witness"], cue_reference(a.source.resolve()), root=a.source.resolve())
            save_plan(a.output, result)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError, RuntimeError, ImportError) as exc:
        print("FAIL: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
