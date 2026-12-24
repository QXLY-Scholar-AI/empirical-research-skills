"""Check completeness and ID consistency, without assessing evidence quality."""
import argparse
import csv
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("file")
args = parser.parse_args()
required = "method_id method result_id result source finding_id finding limit".split()
seen, issues = {}, []
with open(args.file, encoding="utf-8-sig", newline="") as fh:
    reader = csv.DictReader(fh, strict=True)
    if reader.fieldnames != required:
        sys.exit("Expected CSV header: " + ",".join(required))
    count = 0
    for row in reader:
        count += 1
        n = reader.line_num
        if None in row:
            issues.append(f"Line {n}: extra fields")
        for field in required:
            row[field] = (row[field] or "").strip()
            if row[field] in ("", "待补", "?", "NA", "N/A", "TBD"):
                issues.append(f"Line {n}: missing {field}")
        for field in ("method", "result", "finding"):
            key = (field, row[field + "_id"])
            if seen.setdefault(key, row[field]) != row[field]:
                issues.append(f"Line {n}: inconsistent {key}")
if not count:
    issues.append("No evidence rows")
if issues:
    sys.exit(chr(10).join(issues))
print(f"{count} rows passed structural checks only. Verify evidence separately.")
