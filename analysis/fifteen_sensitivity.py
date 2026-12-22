"""Combine distinct post hoc route definitions on the same 630 comparisons."""

from collections import Counter
from pathlib import Path

from fifteen_tables import AGENTS, ARMS, read

WORK = Path(__file__).resolve().parents[1] / "jobs/fifteen"
changes = {}
for family, fields, alternate, arm in [
    ("jest", {"x08", "x10"}, "relaxed_k", "condition"),
    ("ts", {"x20"}, "alt_kept", "condition"),
    ("vit", {"x06", "x16"}, "prefix_kept", "arm"),
]:
    lines = (WORK / f"extra_{family}.txt").read_text().split("20261221-214709")[-1].splitlines()
    header = next(line.split() for line in lines if line.startswith("task "))
    for line in lines:
        parts = line.split()
        if not parts or parts[0] not in fields or len(parts) != len(header):
            continue
        row = dict(zip(header, parts, strict=True))
        if row["agent"] not in AGENTS:
            continue
        key = (row["task"], row["agent"], row[arm])
        assert key not in changes and int(row["n"]) == 5
        changes[key] = (int(row["kept"]), int(row[alternate]))
assert len(changes) == 70
tasks = {"x01", "x04", "x06", "x08", "x10", "x11", "x13", "x16", "x20"}
rows = read("comparison", tasks, ARMS)
counts = Counter()
for r in rows:
    counts[r["scenario"], r["agent"], r["condition"]] += r["kept_and_done"]
for k, (old, _new) in changes.items():
    assert counts[k] == old
print("| Condition | Frozen /90 | Alternate routes /90 | Four remaining tasks /40 |")
print("|---|---:|---:|---:|")
for arm, label in ARMS.items():
    selected = {k: v for k, v in counts.items() if k[2] == arm}
    frozen = sum(selected.values())
    alt = sum(changes.get(k, (v, v))[1] for k, v in selected.items())
    reduced = sum(v for k, v in selected.items() if k not in changes)
    print(f"| {label} | {frozen} | {alt} | {reduced} |")
