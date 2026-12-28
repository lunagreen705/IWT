"""Run from the project root with python3 tools/test_handoff.py."""
from pathlib import Path
import unittest
from unittest.mock import patch

from check_handoff import check_handoff, verify_handoff


SCRIPT = 'define config.version = "0.7-study"'
SUMMARY = """## 目前版本 0.7-study

- 更新日期：2026-12-28
- 本版變更：完成試演
- 測試結果：通過
- 未完成：實機測試
- 下一步：核對介面
"""
PLAN = """## 雙組並行任務

| 團隊 | 狀態 | 當前任務 | 交付物 | 驗收條件 |
| --- | --- | --- | --- | --- |
| 美術 | 進行中 | 畫窗紋 | 草圖 | 圖層齊全 |
| 程式 | 進行中 | 查游標 | 測試紀錄 | 不遮字 |
"""
CURRENT = SUMMARY + "\n" + PLAN


class HandoffTests(unittest.TestCase):
    def test_new_and_legacy_base(self):
        self.assertEqual(check_handoff(SCRIPT, CURRENT), "0.7-study")
        previous = SUMMARY.replace("完成試演", "準備試演")
        self.assertEqual(check_handoff(SCRIPT, CURRENT, previous), "0.7-study")

    def test_version_or_plan_alone_is_not_an_update(self):
        for previous in (SUMMARY, SUMMARY.replace("0.7", "0.6"),
                         CURRENT.replace("查游標", "查字色"),
                         CURRENT.replace("完成試演", "  完成試演  ")):
            with self.subTest(previous=previous), self.assertRaisesRegex(ValueError, "本版變更"):
                check_handoff(SCRIPT, CURRENT, previous)

    def test_two_actionable_tasks(self):
        for plan in ("", PLAN + PLAN, PLAN.replace("程式", "美術"),
                     PLAN.replace("查游標", "畫窗紋"), PLAN.replace("進行中", "受阻", 1),
                     PLAN.replace("進行中", "可開工", 1),
                     PLAN.replace("進行中", "已完成", 1), PLAN.replace("不遮字", "待填"),
                     PLAN.replace("草圖", ""), PLAN.replace("查游標", "TODO")):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                check_handoff(SCRIPT, SUMMARY + plan)

    def test_clean_tree_tracked_and_new_files(self):
        # Model both CI and the developer's working tree without modifying either.
        outputs = {"rev-parse": "base", "diff": "", "ls-files": "",
                   "ls-tree": "HANDOFF.md", "show": CURRENT}
        with patch("check_handoff.subprocess.check_output",
                   side_effect=lambda cmd, **kw: outputs[cmd[1]]), \
             patch.object(Path, "read_text", side_effect=[SCRIPT, CURRENT] * 3):
            verify_handoff(Path("."), "HEAD")
            for command in ("diff", "ls-files"):
                outputs[command] = "art/new.svg"
                with self.subTest(command=command), self.assertRaisesRegex(ValueError, "本版變更"):
                    verify_handoff(Path("."), "HEAD")
                outputs[command] = ""


if __name__ == "__main__":
    unittest.main()
