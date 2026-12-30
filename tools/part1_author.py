"""Author-only first-part workbench: deterministic HTML generation and safe revision staging.

No network, no original manuscript overwrite, no arbitrary commands from imported files.
"""
import argparse
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys

from build_part1 import render, cue_inventory, menu_parts, DIALOGUE, ACTORS, DIRECTION_LINE

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "writing/part1-source.json"
SHELL = ROOT / "editor/part1-author-shell.html"
APP = ROOT / "editor/part1-author.js"
HTML = ROOT / "editor/part1-author.html"
MAX_BYTES = 8 * 1024 * 1024
PROSE = {"narration", "dialogue", "inner", "system"}
PROTECTED = ("project", "schema", "source", "sourceLower", "originalPrologue", "appendix")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def digest(value):
    return sha256(value).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("JSON 含重複欄位：" + key)
        result[key] = value
    return result


def loads(text):
    return json.loads(text, object_pairs_hook=unique_object)


class ManuscriptScript(HTMLParser):
    """Only reads inert JSON; does not evaluate HTML, fetch resources, or execute JS."""
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.matches = 0
        self.inside = False
        self.data = []

    def handle_starttag(self, tag, attrs):
        if tag == "script" and ("id", "manuscript") in attrs:
            self.matches += 1
            if len(dict(attrs)) != len(attrs) or dict(attrs).get("type") != "application/json":
                raise ValueError("HTML 的 manuscript 不是唯一惰性 JSON 原稿")
            self.inside = True

    def handle_endtag(self, tag):
        if tag == "script":
            self.inside = False

    def handle_data(self, data):
        if self.inside:
            self.data.append(data)


def read_revision(path):
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("修訂稿超過 8 MiB")
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json":
        return loads(text)
    if path.suffix.lower() in {".html", ".htm"}:
        parser = ManuscriptScript()
        parser.feed(text)
        parser.close()
        if parser.matches != 1 or parser.inside or not parser.data:
            raise ValueError("HTML 未包含唯一完整的 manuscript JSON")
        return loads("".join(parser.data))
    raise ValueError("請選擇工作台下載的 .html 或 .json")


def protected_spine(chapter, validate_text=False):
    """Stable direction text + ordered flag identities; prose edits do not re-anchor cues."""
    if not isinstance(chapter.get("blocks"), list) or not 1 <= len(chapter["blocks"]) <= 10000:
        raise ValueError("無效段落清單：" + chapter["id"])
    result = []
    for index, block in enumerate(chapter["blocks"], 1):
        where = f'{chapter["id"]} 第 {index} 段'
        if not isinstance(block, dict) or set(block) != {"kind", "text"}:
            raise ValueError(where + "：不是合法文字段落")
        kind, text = block["kind"], block["text"]
        if not isinstance(text, str):
            raise ValueError(where + "：段落不是文字")
        if kind in ("direction", "recall", "shot"):
            result.append((kind, text))
        elif kind == "menu":
            parts = menu_parts(text)
            branches = []
            for letter, prompt, flag, responses in parts:
                if validate_text:
                    check_text(prompt, "narration", where + f" 選項 {letter}")
                    for row in responses:
                        if not DIRECTION_LINE.match(row):
                            check_text(row, "narration", where + f" 選項 {letter} 回應")
                    if not any(r.strip() and not DIRECTION_LINE.match(r) for r in responses):
                        raise ValueError(where + f" 選項 {letter} 沒有可讀回應")
                branches.append((letter, flag, tuple(r for r in responses if DIRECTION_LINE.match(r))))
            result.append(("menu", tuple(branches)))
        elif kind in PROSE:
            if validate_text:
                check_text(text, kind, where)
        else:
            raise ValueError(where + "：不明段落類型")
    return tuple(result)


def check_text(text, kind, where):
    if not text.strip() or len(text) > 20000 or "\n" in text or CONTROL.search(text):
        raise ValueError(where + "：請用非空單段文字、勿含控制字元；換段可新增段落")
    # The existing generator intentionally treats direction-leading input as a cue, even in
    # narration. Restrict text revisions so they cannot create or mutate an execution anchor.
    if DIRECTION_LINE.match(text) or re.match(r"^\s*(?:\$|▸ 選項)", text):
        raise ValueError(where + "：正文不能冒充演出指令或旗標")
    if kind == "dialogue":
        match = DIALOGUE.match(text)
        if not match or match[1].split("［")[0] not in ACTORS:
            raise ValueError(where + "：對話需已知角色名、空格及全形引號")


def active_opening():
    # The director chose the historic 72-page opening. It is a separate,
    # verified presentation source, not a silent replacement of the Word file.
    path = ROOT / "writing/dos-010-opening.json"
    if not path.is_file():
        return None
    from dos_010 import load_opening
    return load_opening(ROOT)


def validate_revision(base, revised):
    if not isinstance(revised, dict) or set(revised) != set(base):
        raise ValueError("不是 IWT 第一部修訂稿")
    for key in PROTECTED:
        if revised[key] != base[key]:
            raise ValueError("原件、來源或附錄已改動：" + key)
    if not isinstance(revised["revision"], str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", revised["revision"]):
        raise ValueError("修訂識別不合法")
    if not isinstance(revised["chapters"], list) or len(revised["chapters"]) != 14:
        raise ValueError("必須保留序章及十三章")
    if active_opening() is not None and revised["chapters"][0] != base["chapters"][0]:
        raise ValueError("序章已切換至核准的 DOS 0.10 原文；舊序章修訂仍可保存在舊工作台，但不能當作現行原稿生成。")
    for old, new in zip(base["chapters"], revised["chapters"]):
        if not isinstance(new, dict) or set(new) != set(old) or any(new[k] != old[k] for k in ("id", "heading", "title", "view")):
            raise ValueError("章節識別、順序、標題、視角不可更動：" + old["id"])
        if protected_spine(old) != protected_spine(new, validate_text=True):
            raise ValueError("演出備忘、選項旗標或順序已改動：" + old["id"])
    # The generator is authoritative for source grammar; rendering once also catches
    # malformed dialogue/menu before any output directory is touched.
    script = render(revised, opening=active_opening())
    cues = cue_inventory(revised, opening=active_opening())
    return script, cues


def revision_manifest(base, revised, script, cues, source_bytes, binding_info):
    chapters = []
    for old, new in zip(base["chapters"], revised["chapters"]):
        chapters.append({
            "id": old["id"], "title": old["title"],
            "before_blocks": len(old["blocks"]), "after_blocks": len(new["blocks"]),
            "changed": old["blocks"] != new["blocks"],
        })
    return {
        "kind": "IWT first-part author revision",
        "schema": 1,
        "official_source_sha256": digest(SOURCE.read_bytes()),
        "revision": revised["revision"],
        "formal_release_approved": False,
        "direction_and_menu_spine_unchanged": True,
        "bindings": binding_info,
        "changed_chapters": sum(c["changed"] for c in chapters),
        "chapters": chapters,
        "files": {
            "writing/part1-source.json": digest(source_bytes),
            "game/part1_reading.rpy": digest(script.encode("utf-8")),
            "docs/part1-cues.tsv": digest(cues.encode("utf-8")),
        },
    }


def prepare_revision(input_path, output_path):
    """Create an isolated revision bundle in a brand-new external directory.

    Callers may consume these files for private test builds. It is not a complete
    Ren'Py game, and does not approve the text as the official manuscript.
    """
    output = Path(output_path).expanduser().resolve()
    if output.exists() or output.is_relative_to(ROOT) or ROOT.is_relative_to(output):
        raise ValueError("輸出必須是正式倉庫之外尚不存在的新資料夾")
    if not output.parent.is_dir():
        raise ValueError("輸出資料夾的上層必須存在")
    base = loads(SOURCE.read_text(encoding="utf-8"))
    revised = read_revision(input_path)
    script, cues = validate_revision(base, revised)
    # Adopt only the explicitly saved repository mapping, against the revised cue
    # identity and current verified asset files. An existing stale map fails closed;
    # never silently swap a previous approved performance for an unbound script.
    mapping = ROOT / "writing/part1-bindings.json"
    binding_info = {"installed": False, "sha256": None}
    if mapping.is_file():
        from part1_bindings import reference, read_mapping, validate
        ref = reference(revised, root=ROOT)
        compiled = validate(read_mapping(mapping), ref, root=ROOT, verify_files=True)
        script = render(revised, bindings=compiled, opening=active_opening())
        cues = cue_inventory(revised, bindings=compiled, opening=active_opening())
        binding_info = {"installed": True, "sha256": digest(mapping.read_bytes())}
    source_bytes = json_bytes(revised)
    report = revision_manifest(base, revised, script, cues, source_bytes, binding_info)
    files = {
        "writing/part1-source.json": source_bytes,
        "game/part1_reading.rpy": script.encode("utf-8"),
        "docs/part1-cues.tsv": cues.encode("utf-8"),
        "revision-manifest.json": json_bytes(report),
    }
    output.mkdir(exist_ok=False)
    # Exclusive file creation avoids overwriting. If disk I/O fails, do not publish a
    # manifest claiming completeness; the caller receives the nonzero exit.
    for rel, content in files.items():
        destination = output / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as f:
            f.write(content)
    return report


def build_html(source=None):
    source = source if source is not None else loads(SOURCE.read_text(encoding="utf-8"))
    # Script content cannot close its own HTML script tag.
    payload = json.dumps(source, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    opening = active_opening()
    overlay = json.dumps(opening, ensure_ascii=False, separators=(",", ":"))
    overlay = overlay.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    shell = SHELL.read_text(encoding="utf-8")
    assert shell.count("__DATA__") == 1 and shell.count("__APP__") == 1 and shell.count("__DOS_OPENING__") == 1
    return shell.replace("__DATA__", payload).replace("__DOS_OPENING__", overlay).replace("__APP__", APP.read_text(encoding="utf-8")).encode("utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    b = commands.add_parser("build", help="建立（或核對）內嵌原稿的離線 HTML")
    b.add_argument("--check", action="store_true")
    r = commands.add_parser("revision", help="驗證作者下載的修訂稿並隔離生成 Ren'Py")
    r.add_argument("input", type=Path)
    r.add_argument("--output", required=True, type=Path)
    a = p.parse_args(argv)
    try:
        if a.command == "build":
            output = build_html()
            if a.check:
                if HTML.read_bytes() != output:
                    raise ValueError("生成工作台未更新：請執行 tools/part1_author.py build")
                print("Part1 author desk is current")
            else:
                HTML.write_bytes(output)
        else:
            report = prepare_revision(a.input, a.output)
            print(json.dumps(report, ensure_ascii=False, indent=2))
    except (OSError, ValueError, AssertionError, TypeError, RecursionError) as exc:
        print("無法處理修訂稿：" + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
