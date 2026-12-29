"""Offline first-part release-readiness evidence. Never publishes or approves a release."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import struct
import sys
import tarfile
import tempfile
import zipfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
DECISIONS = "docs/part1-director-decisions.json"
PINNED_SDK = "7a687929dc1db3672c92f2f2d950629ea0651dd72677d2e2fd1b59bfdbec7406"
REVIEW_KEYS = {
    "author_text": "總監審定完整正文／分支／結尾",
    "art_audio_direction": "A 組及總監逐幕核對完整畫面、差分、CG、音效、混音、特效、必要沉默",
    "w17_visual": "W-17 成對實際圖稿符合舊圖多窗格設定與文本連戲",
    "distribution_rights": "全部封包內圖像、字型、音訊、引擎及原始素材之發行權利",
    "human_readthrough": "Windows x64 真機真人初讀／重讀、手動存讀、字級與動作可用性",
    "director_release": "總監親自核定此確切封包為可正式發行之版本",
}
STEPS = ("source", "catalog", "stage", "lint", "route_a", "route_b", "save_route", "reopen_route",
         "ui_rc", "dos_vfx", "environment_vfx", "extended_vfx", "extended_vfx_reopen", "performance_w17", "package", "package_audit", "binary_lint", "binary_route_a", "binary_route_b",
         "binary_save_route", "binary_reopen_route", "binary_ui_rc", "binary_dos_vfx", "binary_environment_vfx", "binary_extended_vfx", "binary_extended_vfx_reopen", "binary_performance_w17", "unchanged")
NATIVE_TESTS = ("route_a", "route_b", "save_route", "reopen_route",
                "binary_route_a", "binary_route_b", "binary_save_route", "binary_reopen_route",
                "ui_rc", "dos_vfx", "environment_vfx", "extended_vfx", "extended_vfx_reopen", "performance_w17", "binary_ui_rc", "binary_dos_vfx", "binary_environment_vfx", "binary_extended_vfx", "binary_extended_vfx_reopen", "binary_performance_w17")
HEX = re.compile(r"[0-9a-f]{64}")


def file_hash(path):
    with Path(path).open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def object_hash(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def read_json(path, limit=16*1024*1024):
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
        raise ValueError("無法讀取受信任的 JSON 記錄：" + str(path))
    def distinct(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError("重複 JSON 欄位：" + k)
            out[k] = v
        return out
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=distinct)


def old_diagram_decided(record):
    if not isinstance(record, dict) or not isinstance(record.get("decisions"), dict):
        return False
    d = record["decisions"].get("w17_extra_window")
    return (isinstance(d, dict) and record.get("schema") == 1 and record.get("project") == "IWT"
            and record.get("part") == "Narrow Islands" and d.get("status") == "approved"
            and d.get("value") == "old_diagram" and d.get("authority") == "director"
            and bool(d.get("decided_at")) and bool(d.get("source")) and bool(d.get("scope")))


def review_template(source_sha, package_sha):
    return {"kind": "iwt-part1-human-review", "schema": 1, "source_sha256": source_sha,
            "package_sha256": package_sha,
            "reviews": {k: {"approved": False, "reviewer": "", "evidence": ""} for k in REVIEW_KEYS},
            "intentional_cue_exceptions": {}}


def read_reviews(review, source_sha, package_sha, required):
    if not isinstance(review, dict):
        raise ValueError("審核文件不是 JSON object")
    if (set(review) != {"kind", "schema", "source_sha256", "package_sha256", "reviews", "intentional_cue_exceptions"}
            or review["kind"] != "iwt-part1-human-review" or review["schema"] != 1
            or review["source_sha256"] != source_sha or review["package_sha256"] != package_sha
            or not isinstance(package_sha, str) or not HEX.fullmatch(package_sha)):
        raise ValueError("人工審核不是此確切來源及封包；禁止沿用舊版核准。")
    if not isinstance(review["reviews"], dict) or set(review["reviews"]) != set(REVIEW_KEYS):
        raise ValueError("人工審核項目不完整。")
    def approved(row):
        return (isinstance(row, dict) and set(row) == {"approved", "reviewer", "evidence"}
                and row["approved"] is True and isinstance(row["reviewer"], str) and bool(row["reviewer"].strip())
                and isinstance(row["evidence"], str) and bool(row["evidence"].strip()))
    passes = {k for k,v in review["reviews"].items() if approved(v)}
    exceptions = review["intentional_cue_exceptions"]
    if not isinstance(exceptions, dict) or not set(exceptions).issubset(required):
        raise ValueError("例外 cue 不在此版未綁定的原稿清單。")
    if any(not approved(row) for row in exceptions.values()):
        raise ValueError("刻意暗底／靜音例外必須逐條有明確人工核准與理由。")
    return passes, set(exceptions)


def snapshot(root=ROOT):
    from part1_offline import resources, source_inputs, project_inventory, inventory
    from part1_bindings import reference, validate, empty
    assets = resources()
    fingerprints = inventory(root, project_inventory(assets) | source_inputs(False))
    extra = {DECISIONS, "docs/narrative-v6.md", "tools/part1_release.py", "docs/part1-approved-media.json"}
    extra.update(p for p in ("tools/part1_performance.py",) if (root / p).is_file())
    present = {p for p in extra if (root / p).is_file()}
    joined = dict(fingerprints)
    joined.update(inventory(root, present))
    recorded = read_json(root / DECISIONS) if DECISIONS in present else {}
    data = read_json(root / "writing/part1-source.json")
    ref = reference(data, root, verify_files=True)
    map_path = root / "writing/part1-bindings.json"
    mapping = read_json(map_path) if map_path.is_file() else empty(ref)
    compiled = validate(mapping, ref, root, verify_files=True)
    unbound = {r["id"]: {k:r[k] for k in ("chapter", "block", "kind", "text", "branch")}
               for r in ref["rows"] if r["kind"] and r["id"] not in compiled}
    sheet_ids = {"sheet_w17_old", "sheet_w17_new"}
    # Canonical engine pack whitelist proves the pair is present, not that its geometry is approved.
    from build_catalog import mappings
    catalog = mappings(root)[0]
    sheet_pair = {k for k in sheet_ids if k in catalog and "game/" + catalog[k] in assets} == sheet_ids
    return {"source_sha256": object_hash(joined), "source_files": joined, "build_files": fingerprints,
            "assets": assets, "w17_setting": old_diagram_decided(recorded), "w17_pair": sheet_pair,
            "cue_revision": ref["sourceRevision"], "catalog_revision": ref["catalogRevision"],
            "cue_count": len(ref["rows"]), "bindable_count": sum(bool(r["kind"]) for r in ref["rows"]),
            "bound_count": len(compiled), "map_version": mapping["version"], "unbound": unbound}


def pe_x64(stream):
    header = stream.read(64)
    if len(header) != 64 or header[:2] != b"MZ":
        return False
    offset = struct.unpack_from("<I", header, 60)[0]
    if not 64 <= offset <= 1024*1024:
        return False
    remaining = stream.read(offset-64)
    return len(remaining) == offset-64 and stream.read(6) == b"PE\0\0\x64\x86"


def x64_runtime(archive):
    from part1_offline import validate_zip_names
    with zipfile.ZipFile(archive) as zf:
        entries = validate_zip_names(zf)
        paths = [p for p in entries if p.startswith("lib/py3-windows-x86_64/") and p.lower().endswith(".exe")]
        for p in paths:
            with zf.open(entries[p]) as stream:
                if pe_x64(stream):
                    return p
    raise ValueError("PC ZIP 缺少可辨識 Windows AMD64 Ren’Py runtime EXE。")


def check_native_report(report, build_files):
    if (not isinstance(report, dict) or report.get("kind") != "iwt-part1-offline-v1"
            or report.get("mode") != "build" or report.get("platform") != "win32"
            or report.get("status") != "passed" or report.get("formal_release_approved") is not False
            or "revision" in report or report.get("source_fingerprints") != build_files):
        raise ValueError("必須是現行定稿的 Windows 原生離線建置報告（來源 SHA 全等，不接受修訂／Linux／舊報告）。")
    for key in STEPS:
        if report.get("steps", {}).get(key, {}).get("status") != "passed":
            raise ValueError("未通過必要原生／封包驗收步驟：" + key)
    staging = report.get("staged_fingerprints")
    if not isinstance(staging, dict) or not all(isinstance(v,str) and HEX.fullmatch(v) for v in staging.values()):
        raise ValueError("缺少隔離副本雜湊。")
    return staging


def native_qa_png(stream):
    """Inspect the native 1280×720 PNG header without loading external decoders."""
    header = stream.read(24)
    return (len(header) == 24 and header[:8] == b"\x89PNG\r\n\x1a\n"
            and header[8:16] == b"\x00\x00\x00\rIHDR"
            and struct.unpack(">II", header[16:24]) == (1280, 720))


def audit_native_report(report_path, snap):
    from part1_offline import audit_package, no_links, project_inventory, change_save_namespace, verify_inventory
    report_path = Path(report_path).resolve()
    report = read_json(report_path)
    staging = check_native_report(report, snap["build_files"])
    required = project_inventory(snap["assets"])
    if set(staging) != required:
        raise ValueError("隔離檔案白名單不符。")
    # Reuse the exact trusted staging rule; do not duplicate the save namespace algorithm.
    with tempfile.TemporaryDirectory(prefix="iwt-rc-stage-check-") as td:
        project = Path(td)
        (project/"game").mkdir()
        for rel in ("game/script.rpy", "game/part1_reading.rpy"):
            (project/rel).write_bytes(no_links(ROOT, rel).read_bytes())
        change_save_namespace(project)
        expected_script = file_hash(project/"game/script.rpy")
    for rel in required:
        expected = expected_script if rel == "game/script.rpy" else snap["build_files"][rel]
        if staging[rel] != expected:
            raise ValueError("隔離檔案與此確切版本不符：" + rel)
    logs = {}
    for step in NATIVE_TESTS:
        p = no_links(report_path.parent, step + "-renpy.log")
        if p.stat().st_size > 64*1024*1024 or "[rpytest] Status: PASSED" not in p.read_text(encoding="utf-8", errors="replace"):
            raise ValueError("缺少實際原生測試紀錄：" + step)
        logs[step] = file_hash(p)
    shots = report.get("qa_screenshots", {})
    required_shots = {"part1_rc_approved_background.png", "part1_rc_approved_upper_body.png",
                      "part1_rc_approved_upper_body_large.png", "part1_rc_choices.png"}
    needed = {f"screenshots/{group}/{name}" for group in ("ui_rc", "binary_ui_rc") for name in required_shots}
    needed |= {f"screenshots/{group}/part1_w17_highlight_{branch}.png"
               for group in ("performance_w17", "binary_performance_w17") for branch in (0, 1)}
    needed |= {f"screenshots/{group}/part1_dos_{name}.png"
               for group in ("dos_vfx", "binary_dos_vfx")
               for name in ("terminal", "rise", "seek", "seek_reduced", "ordinary_dialogue", "amber", "reset")}
    needed |= {f"screenshots/{group}/part1_env_{name}.png"
               for group in ("environment_vfx", "binary_environment_vfx")
               for name in ("grain", "window_light", "rain", "reduced", "clear", "paper_dust", "outward", "violet", "reciprocal", "inward", "spirit_clear")}
    needed |= {f"screenshots/{group}/part1_extended_{name}.png"
               for group in ("extended_vfx", "binary_extended_vfx")
               for name in ("observe", "anomaly", "trace_echo", "recipient", "recipient_a", "recipient_reset", "snow_study", "study_echo", "aurelia_attic", "vera", "laurent")}
    needed |= {f"screenshots/{group}/part1_extended_reopen.png"
               for group in ("extended_vfx_reopen", "binary_extended_vfx_reopen")}
    if not isinstance(shots, dict) or not needed.issubset(shots):
        raise ValueError("缺少實際 UI/UX／DOS 0.10／場景特效／反向影響／W-17 原生與解壓版截圖證據。")
    for rel in sorted(needed):
        shot = no_links(report_path.parent, rel)
        if file_hash(shot) != shots[rel] or shot.stat().st_size > 16 * 1024 * 1024:
            raise ValueError("UI/UX 截圖證據已更改：" + rel)
        with shot.open("rb") as fp:
            if not native_qa_png(fp):
                raise ValueError("非 1280×720 原生 PNG 截圖：" + rel)
    artifact = report.get("artifact", {})
    name = artifact.get("file", "")
    if not isinstance(name, str) or not name.endswith("-pc.zip") or name != PurePosixPath(name).name or "\\" in name or ":" in name:
        raise ValueError("報告封包檔名錯誤。")
    archive = no_links(report_path.parent, name)
    audited = audit_package(archive, {p: staging[p] for p in snap["assets"]})
    if any(audited[k] != artifact.get(k) for k in ("file", "bytes", "sha256")):
        raise ValueError("PC ZIP 已改變／不是原生驗收的確切 ZIP。")
    runtime = x64_runtime(archive)
    verify_inventory(ROOT, snap["source_files"])
    return {"file": name, "sha256": audited["sha256"], "bytes": audited["bytes"], "runtime": runtime,
            "native_report_sha256": file_hash(report_path), "native_logs": logs,
            "qa_screenshots": {rel: shots[rel] for rel in sorted(needed)}}


def prior_sdk_evidence(prior, snap, candidate):
    if (not isinstance(prior, dict) or prior.get("kind") != "iwt-part1-release-readiness"
            or prior.get("schema") != 1 or prior.get("source_sha256") != snap["source_sha256"]
            or not candidate or prior.get("candidate") != candidate
            or prior.get("formal_release_approved") is not False or prior.get("published") is not False
            or prior.get("sdk_archive_sha256") != PINNED_SDK):
        raise ValueError("先前 SDK 見證不屬於同一來源與驗收包；不可沿用。")
    return PINNED_SDK


def readiness(snap, candidate, review=None, sdk_evidence=None):
    reasons = []
    package_sha = candidate.get("sha256") if candidate else None
    passes, exceptions = set(), set()
    if review is not None:
        try:
            passes, exceptions = read_reviews(review, snap["source_sha256"], package_sha, set(snap["unbound"]))
        except (ValueError, TypeError) as exc:
            reasons.append(str(exc))
    if not candidate:
        reasons.append("尚無此版 Windows x64 原生及解壓版私人驗收包。")
    if sdk_evidence != PINNED_SDK:
        reasons.append("尚無此次建置從固定 SHA-256 官方 Ren’Py 8.6.2 SDK 壓縮檔解出並使用的工具鏈見證。")
    if not snap["w17_setting"]:
        reasons.append("尚無 W-17 舊圖多窗格正式決議。")
    if not snap["w17_pair"]:
        reasons.append("W-17 成對圖稿尚未進核准的引擎封包。")
    if snap["map_version"] != 2:
        reasons.append("尚無有效 v2 素材 SHA-256 見證映射。")
    unresolved = set(snap["unbound"]) - exceptions
    if unresolved:
        reasons.append(f"{len(unresolved)} 條可綁媒體 cue 尚未綁核准檔或經逐條人工核准例外。")
    reasons.extend("未審核：" + REVIEW_KEYS[key] for key in REVIEW_KEYS if key not in passes)
    return {"kind": "iwt-part1-release-readiness", "schema": 1, "source_sha256": snap["source_sha256"],
            "source_files": snap["source_files"], "candidate": candidate, "sdk_archive_sha256": sdk_evidence,
            "w17_setting_old_diagram": snap["w17_setting"], "w17_approved_pair_present": snap["w17_pair"],
            "cue_count":snap["cue_count"], "bindable_count":snap["bindable_count"], "bound_count":snap["bound_count"],
            "unresolved_media_cues": {k:snap["unbound"][k] for k in sorted(unresolved)},
            "reviewed_exception_ids": sorted(exceptions), "human_reviews_passed": sorted(passes),
            "blockers": reasons, "all_recorded_gates_passed": not reasons,
            "formal_release_approved": False, "published": False}


def trusted_sdk(archive, destination):
    # No downloader; source archive must exactly match the project CI pin.
    archive = Path(archive).resolve()
    if file_hash(archive) != PINNED_SDK:
        raise ValueError("官方 SDK 壓縮檔 SHA-256 與現行 8.6.2 CI 固定值不符。")
    if not hasattr(tarfile, "data_filter"):
        raise ValueError("SDK 壓縮檔解壓需最新版 Python 3.11+（tarfile.data_filter）。")
    destination.mkdir()
    with tarfile.open(archive, "r:bz2") as tf:
        tf.extractall(destination, filter="data")
    if file_hash(archive) != PINNED_SDK:
        raise ValueError("SDK 壓縮檔中途改變。")
    sdk = destination / "renpy-8.6.2-sdk"
    if not (sdk/"renpy.exe").is_file():
        raise ValueError("SDK 壓縮檔未解出 Windows 啟動器。")
    return sdk


def write_report(output, result):
    (output/"IWT-Part1-release-readiness.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    (output/"IWT-Part1-review-template.json").write_text(json.dumps(review_template(result["source_sha256"],
        result["candidate"]["sha256"] if result["candidate"] else None), ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    summary = ["IWT 第一部｜正式發行前門檻（私人）",
               "已有逐步驗收的 Windows x64 私人候選：" + ("是" if result["candidate"] else "否"),
               "全部記錄門檻通過：" + ("是" if result["all_recorded_gates_passed"] else "否"),
               "正式發布／核定：此工具永不執行",
               f"已綁定可綁 cue：{result['bound_count']}/{result['bindable_count']}",
               "W-17 舊圖多窗格敘事決議：" + ("已記錄" if result["w17_setting_old_diagram"] else "缺"),
               "", *("- "+x for x in result["blockers"])]
    (output/"IWT-Part1-release-readiness.txt").write_text("\n".join(summary)+"\n", encoding="utf-8-sig")
    print("\n".join(summary))


def main(argv=None):
    from part1_offline import Workflow, REPORT_NAME, validate_output, verify_inventory
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("inspect", "build"))
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--native-report", type=Path)
    p.add_argument("--review", type=Path)
    p.add_argument("--prior-readiness", type=Path, help="同一封包先前由本工具產出的 pinned SDK 見證")
    p.add_argument("--sdk", type=Path)
    p.add_argument("--sdk-archive", type=Path, help="已取得官方固定 SHA 的 8.6.2 sdk.tar.bz2；不下載")
    p.add_argument("--require-ready", action="store_true")
    a = p.parse_args(argv)
    if a.mode == "build" and (sys.platform != "win32" or bool(a.sdk) == bool(a.sdk_archive) or a.native_report or a.prior_readiness):
        p.error("build 限 Windows；選 --sdk 或 --sdk-archive 其一，不指定舊驗收報告。")
    if a.mode == "inspect" and (a.sdk or a.sdk_archive):
        p.error("inspect 不啟動 SDK；僅檢查既有報告。")
    try:
        out = validate_output(a.output)
        snap = snapshot()
        out.mkdir()
        sdk_evidence, candidate = None, None
        if a.mode == "build":
            with tempfile.TemporaryDirectory(prefix="iwt-rc-sdk-") as td:
                sdk = trusted_sdk(a.sdk_archive, Path(td)/"sdk") if a.sdk_archive else a.sdk
                result = Workflow("build", out/"native-qa", sdk).run()
                if result.get("status") != "passed":
                    raise ValueError("Windows 原生建置失敗；保留 native-qa 報告，未標示私人候選。")
                if a.sdk_archive:
                    sdk_evidence = PINNED_SDK
            candidate = audit_native_report(out/"native-qa"/REPORT_NAME, snap)
        elif a.native_report:
            candidate = audit_native_report(a.native_report, snap)
        if a.prior_readiness:
            sdk_evidence = prior_sdk_evidence(read_json(a.prior_readiness), snap, candidate)
        review = read_json(a.review) if a.review else None
        verify_inventory(ROOT, snap["source_files"])
        result = readiness(snap, candidate, review, sdk_evidence)
        write_report(out, result)
        return 2 if a.require_ready and not result["all_recorded_gates_passed"] else 0
    except (ValueError, OSError, KeyError, TypeError, RuntimeError, zipfile.BadZipFile, tarfile.TarError) as exc:
        print("FAIL: "+str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

