"""Produce an offline, read-only IWT Part 1 QA dashboard (stdlib only)."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import html
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
import webbrowser

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
INPUTS = (
    "writing/part1-source.json", "docs/part1-cues.tsv", "docs/assets.csv",
    "game/part1_reading.rpy", "game/part1_ui.rpy",
    "tools/build_part1.py", "tools/test_part1.py",
)
OPTIONAL_INPUTS = ("game/catalog.rpy", "tools/part1_bindings.py", "writing/part1-bindings.json")
TESTS = (
    ("generated", "生成檔與原稿一致", "tools/build_part1.py", ("--check",), 30,
     "若原稿或素材映射已修改，先在獨立工作副本重新生成，再執行這項檢查。"),
    ("structure", "第一部結構及分支回歸", "tools/test_part1.py", (), 90,
     "檢查原稿段落、選項／旗標、演出備忘或生成稿差異；先讀下方錯誤摘要，不要直接改生成稿。"),
    ("assets", "全庫現有素材規格", "tools/check_assets.py", (), 120,
     "核對清單 ID、實際檔名、格式、尺寸及未列檔案；待審不是核准。"),
    ("repository", "整倉庫回歸（不含原生 Ren’Py）", "tools/verify.py", (), 300,
     "依下方檢查輸出找出失敗模組；若未安裝 Node.js，部分回歸會被略過。"),
)
ASSET_STATES = {"待審", "已完成", "需修正", "尚未製作"}
ASSET_USES = {"引擎", "網頁", "參考", "待接入"}
ISSUE_LIMIT = 1000


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_repo_path(root: Path, relative: str) -> Path | None:
    posix = PurePosixPath(relative)
    if (not relative or posix.is_absolute() or ".." in posix.parts or
            "\\" in relative or ":" in relative or posix.as_posix() != relative):
        return None
    path = root / relative
    try:
        if not path.resolve().is_relative_to(root.resolve()):
            return None
    except (OSError, RuntimeError):
        return None
    return path


def cue_bucket(state: str) -> str:
    """Conservative: a cue status is a reported workflow state, never proof of playback."""
    if ("已接入" in state or "已綁定" in state or "已映射" in state):
        return "partial" if "待" in state or "仍須" in state else "connected"
    if any(marker in state for marker in ("待", "暗底", "靜音", "未實作", "未接入")):
        return "pending"
    return "unclassified"


def read_rows(path: Path, columns: set[str], delimiter=",") -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter=delimiter, strict=True)
        if not columns.issubset(reader.fieldnames or []) or len(set(reader.fieldnames or [])) != len(reader.fieldnames or []):
            raise ValueError("必須欄位缺漏或重複")
        result = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"第 {reader.line_num} 行欄數不符")
            result.append(row)
        return result



def read_binding_map(path: Path) -> dict:
    """Strict v1/v2 file shape, no imported executable or witness path reads."""
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError("綁定 JSON 欄位重複：" + key)
            out[key] = value
        return out
    if path.stat().st_size > 256 * 1024:
        raise ValueError("綁定檔超過 256 KiB")
    mapping = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=pairs)
    keys = {"format", "version", "sourceRevision", "catalogRevision", "bindings"}
    if (not isinstance(mapping, dict) or mapping.get("format") != "iwt-part1-cue-bindings"
            or type(mapping.get("version")) is not int or mapping["version"] not in (1, 2)):
        raise ValueError("無法辨識演出綁定格式與版本")
    if mapping["version"] == 2:
        keys.add("assetWitnesses")
    if set(mapping) != keys:
        raise ValueError("綁定欄位不符版本")
    if any(not isinstance(mapping[k], str) or not re.fullmatch(r"[0-9a-f]{64}", mapping[k])
           for k in ("sourceRevision", "catalogRevision")):
        raise ValueError("綁定的來源或白名單修訂格式不符")
    selected = mapping["bindings"]
    if not isinstance(selected, dict) or not all(
            re.fullmatch(r"cue_[0-9a-f]{32}", k) and isinstance(v, str)
            and re.fullmatch(r"[a-z][a-z0-9_]{0,127}", v)
            for k, v in selected.items()):
        raise ValueError("演出綁定不是有效 ID 對照表")
    if mapping["version"] == 2:
        witnesses = mapping["assetWitnesses"]
        if not isinstance(witnesses, dict) or set(witnesses) != set(selected.values()):
            raise ValueError("素材見證未恰好覆蓋已選素材")
        for aid, row in witnesses.items():
            if not isinstance(row, dict) or set(row) != {"kind", "path", "sha256"}:
                raise ValueError("素材見證欄位不符：" + aid)
            media = row["path"]
            if (not isinstance(row["kind"], str) or row["kind"] not in {"background", "cg", "prop", "ambient", "sound"}
                    or not isinstance(media, str) or not re.fullmatch(r"(?:art|audio)/[A-Za-z0-9_.\-/]+", media)
                    or any(part in ("", ".", "..") for part in media.split("/"))
                    or not isinstance(row["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"])):
                raise ValueError("素材見證格式不符：" + aid)
    return mapping


def check_binding_authority(root: Path, source: dict, mapping: dict, status: dict, defect) -> None:
    """Use only the trusted sibling validator and catalog paths, never a path from mapping data."""
    local_tools = Path(__file__).resolve().parent
    binder_path = local_tools / "part1_bindings.py"
    builder_path = local_tools / "build_part1.py"
    if (root.resolve() != local_tools.parent or not binder_path.is_file() or binder_path.resolve().parent != local_tools
            or not builder_path.is_file() or builder_path.resolve().parent != local_tools):
        status["validation"] = "未執行引擎綁定核對（缺少同版驗證工具）"
        return
    try:
        import part1_bindings as binder
        if Path(binder.__file__).resolve() != binder_path.resolve():
            raise ValueError("同版綁定驗證模組來源不符")
        # Refuse unsafe catalog paths before reading the static Ren'Py assignment.
        for relative in ("game/catalog.rpy", "docs/assets.csv"):
            path = safe_repo_path(root, relative)
            if path is None or not path.is_file():
                raise ValueError("無法安全讀取白名單：" + relative)
        reference = binder.reference(source, root=root)
        if mapping["sourceRevision"] != reference["sourceRevision"]:
            status["validation"] = "原稿 cue 修訂過期"
            defect("cue_mapping_source_stale", "writing/part1-bindings.json", "綁定原稿 cue 修訂不符目前正式原稿",
                   "回到演出對接重新核對所有改動的 cue；不能自動套用舊綁定。")
            return
        if mapping["catalogRevision"] != reference["catalogRevision"]:
            status["validation"] = "核准白名單修訂過期"
            action = "更新演出對接參照及核准素材；不能直接套用舊綁定。"
            extra = ""
            if mapping["version"] == 2:
                try:
                    binder.migrate_catalog(mapping, reference, root=root)
                    extra = "；既選素材路徑、類型及 SHA-256 目前相同，可由總監另存並審核遷移候選"
                    action = "依演出綁定手冊使用 --migrate 建立新候選，親自核對後才 --apply-bindings。"
                    status["validation"] = "白名單過期；目前符合另存遷移候選條件"
                except (AttributeError, OSError, ValueError, AssertionError, TypeError, KeyError) as error:
                    extra = "；遷移候選不可直接建立：" + str(error)
                    status["validation"] = "白名單過期；既選素材或見證不相符"
                    if any(x in str(error) for x in ("SHA256 改變", "檔頭不符", "素材缺檔", "已選素材路徑／類型改變")):
                        defect("cue_mapping_asset_changed", "writing/part1-bindings.json", str(error),
                               "重新核對原核准素材及見證，不可直接遷移或覆蓋原見證。")
            defect("cue_mapping_catalog_stale", "writing/part1-bindings.json", "綁定白名單修訂不符目前核准素材清單" + extra, action)
            return
        binder.validate(mapping, reference, root=root, verify_files=True)
        status["validation"] = ("同版 cue、核准素材與 SHA-256 見證通過" if mapping["version"] == 2 else
                                "同版 cue、核准素材及檔頭通過；v1 無原始 SHA-256 見證")
    except (ImportError, AttributeError, OSError, ValueError, AssertionError, TypeError, KeyError, IndexError, SyntaxError) as error:
        status["validation"] = "綁定核對失敗"
        detail = str(error)
        code = "cue_mapping_asset_changed" if any(x in detail for x in ("SHA256 改變", "檔頭不符", "素材缺檔", "已選素材路徑／類型改變")) else "cue_mapping_authority"
        defect(code, "writing/part1-bindings.json", detail, "核對核准白名單與選定素材原檔；不可用重建見證掩蓋未審核變更。")


def collect(root: Path) -> dict:
    root = root.resolve()
    issues: list[dict] = []
    inputs = {}
    def defect(code, where, detail, action):
        if len(issues) < ISSUE_LIMIT:
            issues.append({"code": code, "where": where, "detail": detail, "action": action})
    for relative in (*INPUTS, *(rel for rel in OPTIONAL_INPUTS if (root / rel).exists() or (root / rel).is_symlink())):
        path = safe_repo_path(root, relative)
        if path is None or not path.is_file():
            defect("missing_input", relative, "必要輸入找不到", "下載完整的 IWT 倉庫；不要以候選素材或其他版本覆蓋。")
        else:
            try:
                inputs[relative] = file_hash(path)
            except OSError as error:
                defect("unreadable_input", relative, str(error), "核對讀取權限或重新下載原檔。")
    report = {"kind": "iwt-part1-quality-v1", "inputs": inputs, "issues": issues,
              "input_digest": hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest(),
              "chapters": [], "source": {}, "cue_states": {}, "cue_buckets": {},
              "assets": {}, "approval_rows": [], "tests": [],
              "bindings": {"installed": False, "mapped_cues": 0, "selected": None, "version": None,
                           "witnesses": 0, "validation": "未安裝綁定"}}
    by_chapter: dict[str, list] = {}
    summary_by_chapter: dict[str, dict] = {}
    flags: list[str] = []
    menu_count = 0
    source_valid = False
    try:
        path = safe_repo_path(root, INPUTS[0])
        if path is None:
            raise ValueError("原稿路徑不安全")
        source = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(source, dict) or source.get("schema") != 1 or not isinstance(source.get("chapters"), list):
            raise ValueError("原稿不是 IWT schema 1 或缺少章節陣列")
        for chapter in source["chapters"]:
            if (not isinstance(chapter, dict) or not isinstance(chapter.get("id"), str)
                    or not chapter["id"] or not isinstance(chapter.get("blocks"), list)):
                raise ValueError("章節 ID 或 blocks 格式不符")
            cid, blocks = chapter["id"], chapter["blocks"]
            if cid in by_chapter:
                raise ValueError(f"章節 ID 重複：{cid}")
            if any(not isinstance(b, dict) or not isinstance(b.get("kind"), str) or not isinstance(b.get("text"), str) for b in blocks):
                raise ValueError(f"{cid} 有不完整的段落")
            by_chapter[cid] = blocks
            summary_by_chapter[cid] = {"id": cid, "title": str(chapter.get("title", cid)),
                                       "blocks": len(blocks), "menus": sum(b["kind"] == "menu" for b in blocks),
                                       "cues": 0, "mapped": 0, "connected": 0, "partial": 0, "pending": 0, "unclassified": 0}
            for b in blocks:
                if b["kind"] == "menu":
                    menu_count += 1
                    found = re.findall(r"^▸ 選項 ([AB])｜.+?\s+\$ (flag_[a-z0-9_]+) = True$", b["text"], re.M)
                    if [letter for letter, _ in found] != ["A", "B"]:
                        defect("menu_flags", cid, "選項不是一組 A/B 或旗標格式不符", "到原稿工作台核對該章選項；保留作者指定 A/B 與旗標。")
                    flags.extend(flag for _, flag in found)
        if len(flags) != len(set(flags)):
            defect("duplicate_flags", INPUTS[0], "存在同名分支旗標", "核對作者原稿和選項旗標，不要自動重新命名。")
        if not by_chapter:
            defect("empty_source", INPUTS[0], "原稿沒有章節", "核對第一部原稿來源。")
        source_valid = True
        report["source"] = {"revision": str(source.get("revision", "未知")), "chapters": len(by_chapter),
                            "blocks": sum(len(x) for x in by_chapter.values()), "menus": menu_count,
                            "flags": len(set(flags)), "static_combinations": str(2 ** menu_count) if menu_count <= 80 else "超過 2^80"}
    except (OSError, ValueError, TypeError, UnicodeError) as error:
        defect("source_invalid", INPUTS[0], str(error), "確認原稿 JSON 格式與來源；先保存備份，不要修補生成稿。")
    states, buckets, mapped_assets = Counter(), Counter(), Counter()
    cue_valid = False
    try:
        path = safe_repo_path(root, INPUTS[1])
        if path is None:
            raise ValueError("演出表路徑不安全")
        cues = read_rows(path, {"chapter", "block", "branch", "author_cue", "status"}, "\t")
        for cue in cues:
            cid, number, branch, state = (cue[k] for k in ("chapter", "block", "branch", "status"))
            if source_valid:
                try:
                    blocks = by_chapter[cid]
                    n = int(number)
                    if n < 1 or n > len(blocks):
                        raise ValueError("段落超出範圍")
                    block = blocks[n-1]
                    if branch not in ("", "A", "B") or block["kind"] != ("menu" if branch else "direction"):
                        raise ValueError("分支與段落類型不符")
                    lines = block["text"].splitlines()
                    if branch:
                        # Restrict a cue to the exact authored A/B response,
                        # not just the same block (both branches share block index).
                        active, chosen = None, []
                        for line in lines:
                            heading = re.match(r"^▸ 選項 ([AB])｜", line)
                            if heading:
                                active = heading[1]
                            elif active == branch:
                                chosen.append(line)
                        lines = chosen
                    if cue["author_cue"] not in lines:
                        raise ValueError("演出備忘不在指定原稿段落／選項")
                except (KeyError, ValueError) as error:
                    defect("cue_reference", f"{cid} / {number} / {branch}", str(error),
                           "重新生成演出表或重新綁定這條 cue；不能沿用變更前的段落編號。")
            states[state or "未標明狀態"] += 1
            bucket = cue_bucket(state)
            buckets[bucket] += 1
            bound = re.match(r"^已接入核准素材｜([a-z][a-z0-9_]*)；", state)
            if bound:
                mapped_assets[bound[1]] += 1
            if cid in summary_by_chapter:
                summary_by_chapter[cid]["cues"] += 1
                summary_by_chapter[cid]["mapped"] += int(bool(bound))
                summary_by_chapter[cid][bucket] += 1
        report["cue_states"] = dict(states)
        report["cue_buckets"] = dict(buckets)
        cue_valid = True
    except (OSError, ValueError, csv.Error, UnicodeError) as error:
        defect("cue_invalid", INPUTS[1], str(error), "確認 TSV 欄位與 UTF-8 格式；從正式原稿重建演出表。")
    # cue_inventory reports only validated compiled mappings. Cross-check
    # the installed mapping cheaply; the --run generator check still validates
    # exact identities, approvals, paths, media and source / catalog revisions.
    report["bindings"]["mapped_cues"] = sum(mapped_assets.values())
    mapping_path = root / "writing/part1-bindings.json"
    if mapping_path.exists() or mapping_path.is_symlink():
        report["bindings"]["installed"] = True
        try:
            mapping_path = safe_repo_path(root, "writing/part1-bindings.json")
            if mapping_path is None:
                raise ValueError("綁定檔路徑不安全")
            mapping = read_binding_map(mapping_path)
            selections = mapping["bindings"]
            report["bindings"].update(selected=len(selections), version=mapping["version"],
                                      witnesses=len(mapping.get("assetWitnesses", {})),
                                      validation="格式通過；尚未執行引擎綁定核對")
            if source_valid:
                check_binding_authority(root, source, mapping, report["bindings"], defect)
            if cue_valid and Counter(selections.values()) != mapped_assets:
                defect("cue_mapping_mismatch", "writing/part1-bindings.json / docs/part1-cues.tsv",
                       "已保存綁定與生成演出表列出的核准素材數量或 ID 不一致",
                       "先執行生成檔檢查；核對綁定修訂，再從已驗證的綁定重建。")
        except (OSError, UnicodeError, ValueError, TypeError) as error:
            report["bindings"]["validation"] = "綁定格式無效"
            defect("cue_mapping_invalid", "writing/part1-bindings.json", str(error),
                   "在演出對接工具重新核對並匯出綁定，不直接修改生成稿。")
    elif mapped_assets:
        defect("cue_mapping_missing", "writing/part1-bindings.json", "演出表有綁定素材，但本機未找到已保存綁定",
               "找回已核准綁定檔，或從沒有綁定的安全原稿重新生成。")
    report["chapters"] = list(summary_by_chapter.values())
    try:
        path = safe_repo_path(root, INPUTS[2])
        if path is None:
            raise ValueError("素材表路徑不安全")
        assets = read_rows(path, {"id", "審核", "使用", "路徑", "類別", "場景或事件"})
        asset_states, uses = Counter(), Counter()
        seen_ids, seen_paths = set(), set()
        engine = ready = 0
        for a in assets:
            key, state, use, relative, category, scene = (a[k] for k in ("id", "審核", "使用", "路徑", "類別", "場景或事件"))
            asset_states[state] += 1
            uses[use] += 1
            if key in seen_ids or not re.fullmatch(r"[a-z][a-z0-9_]*", key):
                defect("asset_id", key, "素材 ID 重複或格式錯誤", "改由素材清單／A 組接件流程修正。")
            seen_ids.add(key)
            if state not in ASSET_STATES or use not in ASSET_USES:
                defect("asset_state", key, f"{state} ／ {use}", "確認素材審核與用途列，不要自行核准。")
            if relative:
                if relative.casefold() in seen_paths:
                    defect("asset_duplicate_path", key, relative, "核對重複路徑；保留正確的素材 ID。")
                seen_paths.add(relative.casefold())
                path = safe_repo_path(root, relative)
                if path is None:
                    defect("asset_path", key, relative, "素材路徑只能位於倉庫內。")
                elif not path.is_file():
                    defect("asset_file_missing", key, relative, "素材表宣告有檔，但本機找不到；先確認是否完整解壓。")
            else:
                path = None
                if state != "尚未製作":
                    defect("asset_no_path", key, "素材清單沒有路徑", "核對 A 組交件或清單；未製作才允許留空。")
            if state == "尚未製作" and (relative or use != "待接入"):
                defect("asset_state_conflict", key, "未製作項目卻已有路徑或非待接入", "核對素材狀態。")
            if use == "引擎":
                engine += 1
                if state != "已完成":
                    defect("asset_unapproved_engine", key, state, "阻擋正式接入；等待總監核准後再使用。")
                elif path is not None and path.is_file():
                    ready += 1
            if state in ("待審", "需修正", "尚未製作") or use == "待接入":
                report["approval_rows"].append({"id": key, "category": category, "state": state,
                                               "use": use, "scene": scene, "relative": relative})
        report["assets"] = {"total": len(assets), "states": dict(asset_states), "usage": dict(uses),
                            "engine_registered": engine, "engine_present_complete": ready}
    except (OSError, ValueError, csv.Error, UnicodeError) as error:
        defect("asset_invalid", INPUTS[2], str(error), "確認 assets.csv 格式與完整倉庫。")
    return report


def run_tests(root: Path, mode: str) -> list[dict]:
    results = []
    for key, title, relative, args, timeout, action in TESTS:
        selected = mode == "full" or (mode == "quick" and key in {"generated", "structure"})
        row = {"id": key, "title": title, "command": f"python {relative}" + (" " + " ".join(args) if args else ""),
               "state": "not_run", "returncode": None, "log": "", "action": action}
        if selected:
            script = safe_repo_path(root, relative)
            if script is None or not script.is_file():
                row.update(state="blocked", log="找不到檢查程式；須使用完整倉庫。")
            else:
                try:
                    proc = subprocess.run([sys.executable, str(script), *args], cwd=root,
                                          capture_output=True, encoding="utf-8", errors="replace",
                                          env={**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"},
                                          timeout=timeout, check=False)
                    combined = "\n".join([proc.stdout, proc.stderr]).strip()
                    # A suite explicitly reporting SKIP is not unqualified success.
                    state = ("failed" if proc.returncode else "passed_with_skips" if re.search(r"\bSKIP\b", combined) else "passed")
                    row.update(state=state, returncode=proc.returncode, log=combined[-7000:])
                except subprocess.TimeoutExpired:
                    row.update(state="blocked", log=f"檢查超過 {timeout} 秒，未確認結果。")
                except OSError as error:
                    row.update(state="blocked", log=str(error))
        results.append(row)
    return results


ESCAPE = lambda value: html.escape(str(value), quote=True)
LABELS = {"not_run": "未執行", "blocked": "未能執行", "failed": "失敗",
          "passed": "通過", "passed_with_skips": "通過／部分略過",
          "pending": "待實作或核准", "partial": "部分接入", "connected": "標為已接入", "unclassified": "未分類／待核對"}


def render(report: dict) -> str:
    e = ESCAPE
    s, a = report["source"], report["assets"]
    issues, tests = report["issues"], report["tests"]
    fail = sum(x["state"] == "failed" for x in tests)
    block = sum(x["state"] in {"blocked", "passed_with_skips"} for x in tests)
    ok = sum(x["state"] == "passed" for x in tests)
    cards = [
        ("原稿章節", s.get("chapters", "未知"), "序章／正文依現行資料源"),
        ("段落", s.get("blocks", "未知"), "含演出、對話及選項"),
        ("選項組／旗標", f'{s.get("menus", "?")} / {s.get("flags", "?")}', "不是原生完整路線測試"),
        ("演出 cue", sum(report["cue_states"].values()), "以演出表狀態為準"),
        ("演出核准素材綁定", report["bindings"]["mapped_cues"], "生成演出表中的綁定數；不等於原生聲畫通過"),
        ("素材清單", a.get("total", "未知"), "涵蓋整個倉庫，不限第一部"),
        ("引擎已完成且在本機", f'{a.get("engine_present_complete", "?")} / {a.get("engine_registered", "?")}', "只核對清單／檔案存在，非發行核准"),
    ]
    card_html = "".join(f'<article><small>{e(k)}</small><strong>{e(v)}</strong><span>{e(note)}</span></article>'
                        for k, v, note in cards)
    def table(headers, rows):
        return '<div class="scroll"><table><thead><tr>' + "".join(f"<th>{e(col)}</th>" for col in headers) + '</tr></thead><tbody>' + "".join(
            "<tr>" + "".join(f"<td>{e(v)}</td>" for v in row) + "</tr>" for row in rows
        ) + "</tbody></table></div>"
    status = ("本機有待修正問題" if issues or fail else "部分核對尚未完成" if block or ok == 0 else "已執行的靜態檢查通過")
    issue_table = table(("位置", "問題", "建議處理"), [(x["where"],x["detail"],x["action"]) for x in issues]) if issues else '<p>未發現本報告能辨識的結構／路徑問題，不代表所有回歸已驗收。</p>'
    test_html = "".join(
        f'<div class="test"><b>{e(x["title"])}</b> <span class="badge {e(x["state"])}">{e(LABELS[x["state"]])}</span><code>{e(x["command"])}</code><p>{e(x["action"])}</p><details><summary>檢查輸出／結束碼 {e(x["returncode"] if x["returncode"] is not None else "—")}</summary><pre>{e(x["log"] or "尚無輸出。")}</pre></details></div>'
        for x in tests)
    chapters = table(("章節", "段落", "選項", "演出", "核准綁定*", "標為接入", "部分接入", "待處理", "未知"), [
        (x["title"], x["blocks"], x["menus"], x["cues"],x["mapped"],x["connected"],x["partial"],x["pending"],x["unclassified"]) for x in report["chapters"]])
    cue_states = table(("原演出表狀態", "數量"), report["cue_states"].items())
    assets = table(("審核狀態", "數量"), a.get("states",{}).items())
    approval = table(("素材 ID", "類別", "審核", "用途", "場景或事件", "路徑"), [
        (x["id"],x["category"],x["state"],x["use"],x["scene"],x["relative"] or "尚無檔案") for x in report["approval_rows"]
    ])
    inputs = table(("輸入", "SHA-256"), report["inputs"].items())
    return f"""<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>IWT｜第一部本機品質檢查</title><style>
:root{{color-scheme:dark;--bg:#182027;--card:#212b34;--line:#394957;--text:#e7ebef;--sub:#abbcc9;--ok:#95dda9;--warn:#f0c887;--bad:#ffc3ba}}
*{{box-sizing:border-box}}body{{font:16px/1.6 system-ui,"Microsoft JhengHei",sans-serif;margin:0;background:var(--bg);color:var(--text)}}
main{{width:min(1160px,95%);margin:2.25rem auto 4rem}}header{{border-bottom:1px solid var(--line);padding-bottom:1rem}} h1{{line-height:1.2;font-size:clamp(1.65rem,5vw,2.6rem)}}h2{{margin:2rem 0 .8rem}}p,small,article span{{color:var(--sub)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}}article,.test{{background:var(--card);border:1px solid var(--line);padding:1rem;border-radius:10px}}article strong{{display:block;font-size:1.65rem;margin:.25rem 0}}article span{{font-size:.85rem}}
.badge{{display:inline-block;border-radius:6px;border:1px solid currentColor;padding:.1rem .45rem;font-size:.88rem;color:var(--sub)}} .passed{{color:var(--ok)}}.blocked,.passed_with_skips{{color:var(--warn)}}.failed{{color:var(--bad)}}
.scroll{{overflow:auto;max-height:32rem;border:1px solid var(--line);border-radius:8px}}table{{border-collapse:collapse;width:100%;min-width:470px}}td,th{{padding:.6rem .75rem;text-align:left;border-bottom:1px solid var(--line);overflow-wrap:anywhere}}th{{background:#26343f;position:sticky;top:0}}.test{{margin:.5rem 0}}code{{display:block;margin:.5rem 0;white-space:pre-wrap}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}details{{margin:.8rem 0}}summary{{cursor:pointer;font-weight:600}}a{{color:var(--ok)}}:focus-visible{{outline:2px solid white}}
</style></head><body><main><header><small>遊戲技術開發部｜離線報告</small><h1>第一部 · Narrow Islands</h1>
<h2>本機品質總覽：{e(status)}</h2>
<p>報告時間：{e(report["generated_at"])}　｜　原稿修訂：{e(s.get("revision","未知"))}</p>
<p>這是本機資料快照，不代表發行審核。重新雙擊 IWT-Quality.cmd（Windows）或執行 sh IWT-Quality.sh（macOS／Linux）可更新快照與兩項靜態測試。報告不連網、不安裝套件、不修改原稿。</p>
</header><h2>進度摘要</h2><div class="grid">{card_html}</div>
<h2>需要修正的技術問題（{len(issues)}）</h2>{issue_table}
<h2>本次實際檢查</h2><p>通過 {ok} 項 ／ 失敗 {fail} 項 ／ 未完整執行 {block} 項。未執行項目不是失敗，也不是通過。靜態檢查不代替原生 Ren’Py、實際音畫、真人試讀或跨平台驗收。</p>{test_html}
<h2>演出綁定核對</h2><p>版本：{e(report["bindings"]["version"] or "未安裝")} ／ 見證：{e(report["bindings"]["witnesses"])} 份 ／ 驗證：{e(report["bindings"]["validation"])}。v1 不具跨白名單版本的素材內容見證；v2 核對 SHA-256。不自動建立、升級或重新套用綁定。</p>
<h2>第一部各章</h2><p>「標為已接入」只反映演出表；部分接入與未核准演出不可當成軟體故障。*核准綁定是接入狀態的子集，不另計入總數；檔案存在及映射格式不代表影像、動畫或聲音已完成實機審查。</p>{chapters}
<details><summary>演出表原始狀態及統計</summary>{cue_states}</details>
<h2>總監／A 組待處理</h2><p>這些素材未核准或未接入、未製作或需要修正。整個清單並非第一部缺件清單，請勿僅按數量追加素材。</p>{assets}
<details><summary>待審、需修正、未製作或待接入（{len(report["approval_rows"])} 筆）</summary>{approval}</details>
<p>劇本及設定衝突、正式音畫審核仍以作者與 docs/part1-reading.md 為準，本工具不裁定原作。</p>
<h2>追蹤與下一步</h2><p>靜態快照：<code>python tools/part1_quality.py</code>執行生成檔與結構回歸：<code>python tools/part1_quality.py --run</code>額外執行素材及整庫回歸：<code>python tools/part1_quality.py --full</code>開啟目前報告可加 --open；較耗時的整庫檢查不會自動執行。</p>
<details><summary>資料指紋</summary><p>SHA-256：{e(report["input_digest"])}（下列核心輸入，不含全部素材內容）</p>{inputs}</details>
<p><a href="part1-quality.json" download>下載同批 JSON 檢查紀錄</a></p>
</main></body></html>"""


def atomic_file(path: Path, text: str):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"拒絕覆寫不安全的報告路徑：{path}")
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(text)
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main(argv=None, root: Path = ROOT) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--run", action="store_true", help="實際執行兩項第一部快速靜態檢查")
    group.add_argument("--full", action="store_true", help="另跑素材及整倉庫檢查（可能需要 Node）")
    parser.add_argument("--open", action="store_true", help="以預設瀏覽器開啟報告")
    args = parser.parse_args(argv)
    # Take a single current snapshot after checks. No mutation of source files.
    tests = run_tests(root, "full" if args.full else "quick" if args.run else "none")
    report = collect(root)
    report["generated_at"] = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    report["tests"] = tests
    destination = root / "local"
    if destination.is_symlink() or destination.resolve() != root.resolve() / "local":
        parser.error("local 報告目錄必須位於倉庫內，且不得為符號連結")
    destination.mkdir(exist_ok=True)
    html_path, json_path = destination / "part1-quality.html", destination / "part1-quality.json"
    for path in (html_path, json_path):
        if path.is_symlink() or (path.exists() and not path.is_file()):
            parser.error(f"不安全的報告路徑：{path.name}")
    try:
        atomic_file(json_path, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        atomic_file(html_path, render(report))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"IWT 品質報告：{html_path}")
    if args.open and not webbrowser.open(html_path.resolve().as_uri()):
        print("請直接以瀏覽器開啟以上 HTML 路徑。")
    return 1 if report["issues"] or any(x["state"] in {"failed", "blocked"} for x in report["tests"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
