#!/usr/bin/env python3
"""Validate Surge .conf rule lists (metadata headers, counts, and duplicates)."""
from __future__ import annotations

import pathlib
import re
import sys

SIZE_RE = re.compile(r"^#\s*Size:\s*(.+)$")
UPDATED_RE = re.compile(r"^#\s*Last Updated:\s*(.+)$")
ISO_HOUR_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:00:00Z$")


def check_file(path: pathlib.Path, root: pathlib.Path) -> list[str]:
    rel = path.relative_to(root) if path.is_relative_to(root) else path
    errors: list[str] = []
    lines = path.read_text(encoding="utf-8").splitlines()

    size_vals: list[str] = []
    updated_vals: list[str] = []
    seen_rules: dict[str, int] = {}
    rule_count = 0

    for lineno, line in enumerate(lines, start=1):
        if m := SIZE_RE.match(line):
            size_vals.append(m.group(1).strip())
            continue
        if m := UPDATED_RE.match(line):
            updated_vals.append(m.group(1).strip())
            continue
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        rule_count += 1
        if line in seen_rules:
            errors.append(
                f"{rel}:{lineno}: duplicate rule {line!r} (first seen at line {seen_rules[line]})"
            )
        else:
            seen_rules[line] = lineno

    if bool(size_vals) != bool(updated_vals):
        errors.append(
            f"{rel}: '# Size:' and '# Last Updated:' must appear together when metadata is used"
        )

    if len(size_vals) > 1:
        errors.append(f"{rel}: multiple '# Size:' headers found")
    elif size_vals:
        if not size_vals[0].isdigit() or int(size_vals[0]) != rule_count:
            errors.append(
                f"{rel}: '# Size: {size_vals[0]}' does not match actual non-empty non-comment rule count ({rule_count})"
            )

    if len(updated_vals) > 1:
        errors.append(f"{rel}: multiple '# Last Updated:' headers found")
    elif updated_vals and not ISO_HOUR_UTC_RE.match(updated_vals[0]):
        errors.append(
            f"{rel}: '# Last Updated: {updated_vals[0]}' must be UTC hour ISO 8601 (YYYY-MM-DDTHH:00:00Z)"
        )

    return errors


def main(argv: list[str]) -> int:
    root = pathlib.Path(__file__).resolve().parent.parent
    if argv:
        targets = [pathlib.Path(arg).resolve() for arg in argv]
    else:
        targets = sorted(
            p for p in root.rglob("*.conf") if ".git" not in p.parts
        )

    all_errors: list[str] = []
    for target in targets:
        all_errors.extend(check_file(target, root))

    if all_errors:
        for err in all_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(f"OK: validated {len(targets)} rule list(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
