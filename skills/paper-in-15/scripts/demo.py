"""Compute observed totals for the bundled fictional exercise only."""
from pathlib import Path
import csv

with (Path(__file__).resolve().parents[1]/"examples"/"library.csv").open(encoding="utf-8-sig") as fh:
    rows = list(csv.DictReader(fh))
if [r["day"] for r in rows] != "Mon Tue Wed Thu Fri".split():
    raise ValueError("Expected one row per weekday in the example")
def total(key):
    vals = [int(r[key]) for r in rows]
    if min(vals) < 0:
        raise ValueError("Negative counts")
    return sum(vals)
a, b, c = map(total, ["before_18_22", "after_18_22", "after_22_23"])
print("模拟练习 · 各五个工作日 · 入馆人次")
print(f"18—22 时    {a} → {b}    {b-a:+d}")
print(f"22—23 时    闭馆 → {c}")
print(f"整晚合计    {a} → {b+c}    {b+c-a:+d}")
print("未去重，不能判断谁改变了到馆时间。")
