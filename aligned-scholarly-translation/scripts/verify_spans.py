"""Check literal protected spans and numeric tokens in paired academic edits."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


NUMBER = re.compile(r"(?<![A-Za-z0-9.])[+\-−]?(?:\d+(?:[.,]\d+)*|[.]\d+)(?:[eE][+\-]?\d+)?(?:%|‰)?")


def audit(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Provide a nonempty array of before/after rows.")
    report = []
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Each paired edit must be an object.")
        key, before, after = (row.get(field) for field in ("id", "before", "after"))
        protected = row.get("protected")
        check_numbers = row.get("check_numbers", True)
        if (not all(isinstance(v, str) and v.strip() for v in (key, before, after))
                or not isinstance(protected, list)
                or not all(isinstance(v, str) and v for v in protected)
                or type(check_numbers) is not bool or key in seen):
            raise ValueError("Provide a unique id, before, after, and a protected string array.")
        seen.add(key)
        issues = []
        for token in dict.fromkeys(protected):
            original = before.count(token)
            edited = after.count(token)
            if not original:
                issues.append({"kind": "protected_span_missing_in_source", "span": token})
            elif original != edited:
                issues.append({"kind": "protected_span_count_changed", "span": token,
                               "before": original, "after": edited})
        if check_numbers:
            left, right = Counter(NUMBER.findall(before)), Counter(NUMBER.findall(after))
            if left != right:
                issues.append({"kind": "numeric_tokens_changed",
                               "removed": dict(left - right), "added": dict(right - left)})
        report.append({"id": key, "issues": issues})
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pairs", type=Path)
    args = p.parse_args()
    try:
        rows = json.loads(args.pairs.read_text(encoding="utf-8-sig"))
        report = audit(rows)
    except (OSError, ValueError) as error:
        p.exit(2, f"{error}\n")
    print(json.dumps(report, indent=2))
    return int(any(row["issues"] for row in report))


if __name__ == "__main__":
    raise SystemExit(main())
