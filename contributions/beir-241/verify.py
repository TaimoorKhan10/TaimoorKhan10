"""Check the paired JSON files produced by experiment.py."""
import json
from pathlib import Path

def load(name):
    rows = json.loads(Path(name).read_text())
    indexed = {(r["n"], r["hits"], r["repeats"]): r["scores"] for r in rows}
    assert len(rows) == len(indexed) == 897
    return indexed

before, after = load("before.json"), load("after.json")
assert before.keys() == after.keys()
changes = 0
for n in range(1, 101):
    for hits in {0, n // 2, n}:
        for repeats in (1, 2, 3):
            key = n, hits, repeats
            old, new = before[key], after[key]
            assert set(old) == set(new) == {f"{m}@{k}" for k in (1, 2) for m in ("NDCG", "Recall", "P", "MAP")}
            for metric, value in new.items():
                expected = hits / n / (2 if metric == "P@2" else 1)
                assert abs(value - expected) <= 0.0000051, (key, metric)
                if repeats == 1 or metric.endswith("@2"):
                    assert old[metric] == value
            changes += old != new
assert changes == 396
print("897 paired configurations verified. 396 changed.")
