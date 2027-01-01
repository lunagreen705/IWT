"""List identical tracked blobs in a Git commit. Never modify the checkout."""
import argparse
import csv
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def scan(commit):
    groups = defaultdict(list)
    for row in git("ls-tree", "-rlz", commit).split(b"\0"):
        if not row:
            continue
        meta, path = row.split(b"\t", 1)
        mode, kind, oid, size = meta.split()
        if kind == b"blob" and mode.startswith(b"100"):
            groups[oid.decode(), int(size)].append(path.decode("utf-8"))
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision", nargs="?", default="HEAD")
    args = parser.parse_args()
    commit = git("rev-parse", "--verify", "--end-of-options",
                 args.revision + "^{commit}").decode().strip()
    groups = scan(commit)
    duplicates = [(size * (len(paths) - 1), oid, size, paths)
                  for (oid, size), paths in groups.items() if len(paths) > 1]
    writer = csv.writer(sys.stdout)
    writer.writerow(["提交", "Git blob", "單檔位元組", "路徑數", "額外邏輯位元組", "全部路徑（每行一個）"])
    for extra, oid, size, paths in sorted(duplicates, reverse=True):
        writer.writerow([commit, oid, size, len(paths), extra, "\n".join(paths)])
    count = sum(map(len, groups.values()))
    print(f"{commit[:8]} 共 {count} 檔，{len(duplicates)} 組重複，"
          f"{count - len(groups)} 個額外路徑，"
          f"{sum(row[0] for row in duplicates)} 額外邏輯位元組", file=sys.stderr)


if __name__ == "__main__":
    main()
