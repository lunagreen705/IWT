"""Check the current Ren'Py version and its human-written handoff."""
from datetime import date
import re
import subprocess


def missing(value):
    return value.strip().upper() in {"", "TODO", "TBD", "待填", "未填", "待定", "-", "—", "...", "…"}


def parse_handoff(text):
    headings = re.findall(r"^## 目前版本[ \t]+(\S+)[ \t]*$", text, re.M)
    if len(headings) != 1:
        raise ValueError("HANDOFF.md 須有一個「## 目前版本 版號」標題")
    block = re.split(r"^## 目前版本[ \t]+", text, maxsplit=1, flags=re.M)[1]
    block = re.split(r"^## ", block, maxsplit=1, flags=re.M)[0]
    fields = {}
    for key in ("更新日期", "本版變更", "測試結果", "未完成", "下一步"):
        rows = re.findall(r"^- " + key + r"：([^\n]*)$", block, re.M)
        if len(rows) != 1 or missing(rows[0]):
            raise ValueError("HANDOFF.md 請填寫一筆「" + key + "」")
        fields[key] = rows[0].strip()
    try:
        date.fromisoformat(fields["更新日期"])
    except ValueError:
        raise ValueError("HANDOFF.md 更新日期請使用 YYYY-MM-DD") from None
    return headings[0], fields


def check_tasks(text):
    sections = re.split(r"^## 雙組並行任務[ \t]*$", text, flags=re.M)
    if len(sections) != 2:
        raise ValueError("HANDOFF.md 須有一個「## 雙組並行任務」段落")
    block = re.split(r"^## ", sections[1], maxsplit=1, flags=re.M)[0]
    rows = [[cell.strip() for cell in row.split("|")]
            for row in re.findall(r"^\|(.+)\|[ \t]*$", block, re.M)]
    header = ["團隊", "狀態", "當前任務", "交付物", "驗收條件"]
    if (len(rows) < 2 or rows[0] != header or len(rows[1]) != len(header)
            or not all(re.fullmatch(r":?-+:?", cell) for cell in rows[1])):
        raise ValueError("HANDOFF.md 請使用任務表格，依序列出" + "、".join(header))

    teams, tasks = set(), set()
    for row in rows[2:]:
        if len(row) != len(header) or any(missing(cell) for cell in row):
            raise ValueError("HANDOFF.md 請完整填寫每項任務的五個欄位")
        team, status, task, _, _ = row
        if status == "進行中":
            teams.add(team)
            tasks.add(task)
    if len(teams) < 2 or len(tasks) < 2:
        raise ValueError("HANDOFF.md 至少兩組須各有不同的「進行中」任務")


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
    check_tasks(text)
    if previous is not None:
        # A historical version may predate the task table.
        _, fields = parse_handoff(previous)
        if current["本版變更"].split() == fields["本版變更"].split():
            raise ValueError("本次交付有變動，請同步改寫 HANDOFF.md 的「本版變更」")
    return version


def verify_handoff(root, base=None):
    previous = None
    if base:
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=root, encoding="utf-8")
        # A base predating the first handoff has no version summary to compare.
        sha = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip()
        changed = (git("diff", "--name-only", sha, "--")
                   or git("ls-files", "--others", "--exclude-standard"))
        if changed and git("ls-tree", "--name-only", sha, "--", "HANDOFF.md").strip():
            previous = git("show", sha + ":HANDOFF.md")
    version = check_handoff(
        (root / "game/script.rpy").read_text(encoding="utf-8"),
        (root / "HANDOFF.md").read_text(encoding="utf-8"),
        previous,
    )
    print("OK HANDOFF.md", version, "雙組並行任務")
