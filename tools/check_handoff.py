"""Check the current Ren'Py version and its human-written handoff."""
from datetime import date
import re
import subprocess


def parse_handoff(text):
    headings = re.findall(r"^## 目前版本[ \t]+(\S+)[ \t]*$", text, re.M)
    if len(headings) != 1:
        raise ValueError("HANDOFF.md 須有一個「## 目前版本 版號」標題")
    block = re.split(r"^## 目前版本[ \t]+", text, maxsplit=1, flags=re.M)[1]
    block = re.split(r"^## ", block, maxsplit=1, flags=re.M)[0]
    fields = {}
    for key in ("更新日期", "本版變更", "測試結果", "未完成", "下一步"):
        rows = re.findall(r"^- " + key + r"：([^\n]*)$", block, re.M)
        if len(rows) != 1 or rows[0].strip() in ("", "TODO", "TBD", "待填"):
            raise ValueError("HANDOFF.md 請填寫一筆「" + key + "」")
        fields[key] = rows[0].strip()
    try:
        date.fromisoformat(fields["更新日期"])
    except ValueError:
        raise ValueError("HANDOFF.md 更新日期請使用 YYYY-MM-DD") from None
    return headings[0], fields


def check_handoff(script, text, previous=None):
    versions = re.findall(
        r"""^[ \t]*define\s+config\.version\s*=\s*(['"])([^'"\n]+)\1[ \t]*(?:#.*)?$""",
        script, re.M,
    )
    if len(versions) != 1:
        raise ValueError("請確認 game/script.rpy 有唯一的 config.version 字串")
    version, current = parse_handoff(text)
    if version != versions[0][1]:
        raise ValueError(f"HANDOFF.md 為 {version}，請同步更新至 {versions[0][1]}")
    if previous is not None:
        old, fields = parse_handoff(previous)
        if old != version and current["本版變更"] == fields["本版變更"]:
            raise ValueError("升版時須改寫 HANDOFF.md 的本版變更，不能只改版號")
    return version


def verify_handoff(root, base=None):
    previous = None
    if base:
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=root, encoding="utf-8")
        # A base predating the first handoff has no version summary to compare.
        sha = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip()
        if git("ls-tree", "--name-only", sha, "--", "HANDOFF.md").strip():
            previous = git("show", sha + ":HANDOFF.md")
    version = check_handoff(
        (root / "game/script.rpy").read_text(encoding="utf-8"),
        (root / "HANDOFF.md").read_text(encoding="utf-8"),
        previous,
    )
    print("OK HANDOFF.md", version)
