#!/usr/bin/env python3
"""检查 decisions.md：每行 7 列、编号不重复、状态是四种之一。

用法：python3 check-decisions.py docs/decisions.md
有问题时逐条打印「第 N 行：…」并以 1 退出；没问题打印「通过」并以 0 退出。
只看以「| D数字 |」开头的行；表头、说明文字不管。
状态允许：有效、待确认、已放弃、已被 Dxxx 取代（后面可带括号说明，但不能写进度）。
"""
import re
import sys

ROW = re.compile(r"^\|\s*(D\d+)\s*\|")
STATUS = re.compile(r"^(有效|待确认|已放弃|已被\s*D\d+\s*取代)(（[^）]*）)?$")


def check(text):
    problems, seen = [], {}
    for n, line in enumerate(text.splitlines(), 1):
        m = ROW.match(line.strip())
        if not m:
            continue
        num = m.group(1)
        cells = line.strip().strip("|").split("|")
        if len(cells) != 7:
            problems.append(f"第 {n} 行：{num} 有 {len(cells)} 列，应为 7 列（内容里不能有竖线）")
        else:
            status = cells[6].strip()
            if not STATUS.match(status):
                problems.append(f"第 {n} 行：{num} 状态「{status[:30]}」不是 有效 / 待确认 / 已被 Dxxx 取代 / 已放弃")
        if num in seen:
            problems.append(f"第 {n} 行：{num} 和第 {seen[num]} 行撞号，后来的那条改号并注明「原记作 {num}」")
        else:
            seen[num] = n
    return problems


def main():
    if len(sys.argv) != 2:
        print(__doc__.strip().splitlines()[2])
        return 2
    with open(sys.argv[1], encoding="utf-8") as f:
        problems = check(f.read())
    for p in problems:
        print(p)
    if not problems:
        print("通过")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
