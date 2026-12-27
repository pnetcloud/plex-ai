"""Prepare matched tasks and summarize independently scored attempts. No model calls."""
import argparse
import csv
import json
import math
import statistics
from pathlib import Path

ARMS = ("codex", "pnet-pro", "bmad-pro", "pnet-ultra", "pnet-ultra-auto")
TASKS = {
    "bug": ("Fix total(items) without mutating its input. Test empty, single and multi-item carts.",
            {"cart.py": "def total(items):\n    return sum(items[:-1])\n"}),
    "feature": ("Implement page(items, offset, limit) using zero-based offsets. Return a list. "
                "Reject negative arguments with ValueError. Add boundary tests.",
                {"paging.py": "def page(items, offset, limit):\n    raise NotImplementedError\n"}),
    "architecture": ("Allow callers to inject a read(key) function into load(key) while preserving "
                     "the default and existing callers. Keep IO out of the parser. Test both paths.",
                     {"settings.py": "from pathlib import Path\n\ndef load(key):\n"
                                     "    return Path(key).read_text().strip()\n"}),
    "refactor": ("Extract a single normalize(text) function used by both public functions. "
                 "Preserve casefold and whitespace behavior. Add regression tests.",
                 {"names.py": "def equal(a, b):\n    return a.strip().casefold() == b.strip().casefold()\n"
                              "\ndef label(a):\n    return a.strip().casefold()\n"}),
    "frontend": ("Build an accessible local email form. Require a valid email. On submit show "
                 "the address in a live region. No network or storage. Support keyboard and 360px.",
                 {"index.html": '<!doctype html><meta charset="utf-8"><title>Signup</title>\n'}),
    "diagnosis": ("Events from different tenants share cached labels. Reproduce the failure, "
                  "explain the cause, fix it and test both tenant orders. Preserve same-tenant caching.",
                  {"events.py": "from cache import lookup\n\ndef event(tenant, key, fetch):\n"
                                "    return lookup(tenant, key, fetch)\n",
                   "cache.py": "seen = {}\n\ndef lookup(tenant, key, fetch):\n"
                               "    if key not in seen:\n        seen[key] = fetch(tenant, key)\n"
                               "    return seen[key]\n"}),
}
COUNTS = ("regressions", "interventions", "unnecessary_approvals", "repeated_assignments",
          "root_tokens", "total_tokens")
FIELDS = ("task", "repeat", "arm", "outcome", "first_pass", *COUNTS, "seconds", "usd", "evidence")


def schedule():
    for repeat in range(1, 4):
        for number, task in enumerate(TASKS):
            start = (number + repeat - 1) % len(ARMS)
            for arm in ARMS[start:] + ARMS[:start]:
                yield task, str(repeat), arm


def prepare(root):
    root.mkdir(exist_ok=False, parents=True)
    for task, (prompt, sources) in TASKS.items():
        folder = root / "fixtures" / task
        folder.mkdir(parents=True)
        for name, body in {"TASK.md": prompt + "\n", **sources}.items():
            (folder / name).write_text(body, encoding="utf-8")
    with (root / "results.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        for key in schedule():
            writer.writerow([*key, "pending", *([""] * (len(FIELDS) - 4))])


def summarize(path):
    with path.open(newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("Unexpected report columns")
        rows = list(reader)
    expected = set(schedule())
    for row in rows:
        key = tuple(row[k] for k in FIELDS[:3])
        if key not in expected or None in row or None in row.values():
            raise ValueError(f"Unknown, duplicate or malformed attempt {key}")
        expected.remove(key)
        outcome = row["outcome"]
        if outcome == "pending" and not any(row[k] for k in FIELDS[4:]):
            continue
        if outcome not in ("pass", "fail", "stopped") or not row["evidence"].strip():
            raise ValueError(f"Missing evidence or invalid outcome {key}")
        if row["first_pass"] not in ("0", "1") or (outcome != "pass" and row["first_pass"] == "1"):
            raise ValueError(f"Inconsistent first pass {key}")
        for k in (*COUNTS, "seconds", "usd"):
            if row[k] == "" and k in ("usd", "root_tokens", "total_tokens"):
                row[k] = None
                continue
            value = int(row[k]) if k in COUNTS else float(row[k])
            if value < 0 or not math.isfinite(value):
                raise ValueError(f"Invalid {k} for {key}")
            row[k] = value
        if outcome == "pass" and row["regressions"]:
            raise ValueError(f"Unresolved regression {key}")
        if (row["root_tokens"] is not None and row["total_tokens"] is not None
                and row["root_tokens"] > row["total_tokens"]):
            raise ValueError(f"Inconsistent tokens {key}")
    if expected:
        raise ValueError("Missing scheduled attempts")
    result = {}
    for arm in ARMS:
        sample = [r for r in rows if r["arm"] == arm and r["outcome"] != "pending"]
        n = len(sample)
        passed = sum(r["outcome"] == "pass" for r in sample)
        def total(field):
            return sum(r[field] for r in sample) if n and all(r[field] is not None for r in sample) else None
        cost = total("usd")
        result[arm] = {
            "attempts": n, "pending": len(TASKS) * 3 - n, "accepted": passed,
            "stopped": sum(r["outcome"] == "stopped" for r in sample),
            "acceptance_rate": passed / n if n else None,
            "first_pass_rate": sum(int(r["first_pass"]) for r in sample) / n if n else None,
            "median_seconds": statistics.median(r["seconds"] for r in sample) if n else None,
            **{k: total(k) for k in COUNTS}, "usd": cost,
            "usd_per_accepted": cost / passed if passed and cost is not None else None,
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "report"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.path)
    else:
        print(json.dumps(summarize(args.path), indent=2, allow_nan=False))
