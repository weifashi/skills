"""决策表检查：格式对的通过；少列、撞号、状态里写进度都报出来。"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "skills/project/scripts/check-decisions.py"
HEAD = "| 编号 | 日期 | 定了什么 | 为什么 | 没选什么 | 谁定的 | 状态 |\n|---|---|---|---|---|---|---|\n"


def run(rows):
    d = Path(tempfile.mkdtemp(prefix="wfs-dec-"))
    f = d / "decisions.md"
    f.write_text("# 决策记录\n\n" + HEAD + rows, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(TOOL), str(f)], capture_output=True, text=True)
    return r.returncode, r.stdout


class DecisionsTest(unittest.TestCase):
    def test_clean_passes(self):
        code, out = run(
            "| D001 | 2026-01-01 | 用 A | 便宜 | B | 用户 | 有效 |\n"
            "| D002 | 2026-01-02 | 用 C | 快 | D | Agent 按默认 | 待确认 |\n"
            "| D003 | 2026-01-03 | 改用 E | 更好 | A | Agent 提议，用户 01-03 同意 | 已被 D004 取代 |\n"
            "| D004 | 2026-01-04 | 不做 F | 没人 | F | 用户 | 已放弃（01-05 用户不再提） |\n"
        )
        self.assertEqual(code, 0, out)
        self.assertIn("通过", out)

    def test_missing_column(self):
        code, out = run("| D001 | 2026-01-01 | 用 A | 便宜 | 用户 | 有效 |\n")
        self.assertEqual(code, 1)
        self.assertIn("6 列", out)

    def test_duplicate_number(self):
        code, out = run(
            "| D001 | 2026-01-01 | 用 A | 便宜 | B | 用户 | 有效 |\n"
            "| D001 | 2026-01-02 | 用 C | 快 | D | 用户 | 有效 |\n"
        )
        self.assertEqual(code, 1)
        self.assertIn("撞号", out)

    def test_progress_in_status(self):
        code, out = run("| D001 | 2026-01-01 | 用 A | 便宜 | B | 用户 | 有效；12-08 已发正式环境 |\n")
        self.assertEqual(code, 1)
        self.assertIn("状态", out)


if __name__ == "__main__":
    unittest.main()
