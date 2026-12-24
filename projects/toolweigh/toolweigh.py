"""Choose an MCP tool subset that covers the most observed calls per byte budget."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def read(path):
    with path.open(encoding="utf-8-sig") as stream:
        return json.load(stream, parse_constant=invalid, object_pairs_hook=unique)


def invalid(_):
    raise ValueError("non-finite JSON value")


def unique(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError("duplicate JSON key")
    return d


def catalog(data):
    if not isinstance(data, dict):
        raise ValueError("expected tools/list object")
    obj = data.get("result", data)
    if not isinstance(obj, dict) or not isinstance(obj.get("tools"), list) or not obj["tools"]:
        raise ValueError("expected a nonempty tools array")
    if obj.get("nextCursor"):
        raise ValueError("combine all pages of tools/list before measuring")
    costs = {}
    for tool in obj["tools"]:
        name = tool.get("name") if isinstance(tool, dict) else None
        if not isinstance(name, str) or not name.strip() or not name.isprintable() or name in costs:
            raise ValueError("expected unique printable tool names")
        if not isinstance(tool.get("inputSchema"), dict):
            raise ValueError("every tool needs an inputSchema object")
        encoded = json.dumps(tool, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        costs[name] = len(encoded.encode("utf-8"))
    return costs


def plan(costs, counts, budget, pin=()):
    """Exact sparse 0/1 knapsack. Discard states dominated by cheaper solutions."""
    if not isinstance(counts, dict) or not counts or any(
        type(v) is not int or v < 0 for v in counts.values()
    ) or not sum(counts.values()):
        raise ValueError("provide nonnegative integer counts with at least one call")
    if type(budget) is not int or budget <= 0:
        raise ValueError("budget must be a positive integer")
    pinned = sorted(set(pin))
    if set(pinned) - costs.keys():
        raise ValueError("pinned tool absent from catalog")
    reserved = sum(costs[t] for t in pinned)
    if reserved > budget:
        raise ValueError(f"pinned tools require {reserved} bytes")
    states = {0: (0, ())}
    for name, size in sorted(costs.items()):
        benefit = counts.get(name, 0)
        if not benefit or name in pinned or size + reserved > budget:
            continue
        candidates = states.copy()
        for used, (value, selected) in states.items():
            total = used + size
            if total + reserved > budget:
                break
            candidate = value + benefit
            if total not in candidates or candidate > candidates[total][0]:
                candidates[total] = candidate, selected + (name,)
        states = {}
        best = -1
        for cost, entry in sorted(candidates.items()):
            if entry[0] > best:
                states[cost] = entry
                best = entry[0]
        if len(states) > 50000:
            raise ValueError("optimization frontier too large, reduce catalog or budget")
    used = max(states)
    kept = set(pinned).union(states[used][1])
    hit = sum(counts.get(t, 0) for t in kept)
    total = sum(counts.values())
    return {
        "budget_bytes": budget, "catalog_bytes": sum(costs.values()),
        "selected_bytes": used + reserved, "calls": total, "covered_calls": hit,
        "coverage": hit / total, "unknown_calls": sum(counts[t] for t in counts.keys() - costs.keys()),
        "tools": [{"name": name, "bytes": costs[name], "calls": counts.get(name, 0),
                   "status": "pinned" if name in pinned else "keep" if name in kept else "defer"}
                  for name in sorted(costs, key=lambda n: (-costs[n], n))],
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="*", type=Path, help="TOOLS.json COUNTS.json")
    p.add_argument("--demo", action="store_true")
    p.add_argument("--budget", type=int, help="sum of serialized tool bytes")
    p.add_argument("--pin", action="append", default=[], help="always include this tool")
    p.add_argument("--min-coverage", type=float, default=0, help="fraction between 0 and 1")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    if args.demo and not args.paths:
        base = Path(__file__).with_name("examples")
        paths = [base / "tools.json", base / "counts.json"]
    elif len(args.paths) == 2 and not args.demo:
        paths = args.paths
    else:
        p.error("provide --demo or TOOLS.json COUNTS.json")
    if not 0 <= args.min_coverage <= 1:
        p.error("minimum coverage must be in [0, 1]")
    budget = args.budget if args.budget is not None else (300 if args.demo else None)
    try:
        result = plan(catalog(read(paths[0])), read(paths[1]), budget, args.pin)
    except (ValueError, OSError, RecursionError) as exc:
        p.error(str(exc))
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{result['selected_bytes']} / {budget} bytes · {result['covered_calls']} / "
              f"{result['calls']} observed calls covered · {result['unknown_calls']} unknown")
        for row in result["tools"]:
            print(f"{row['status']:6} {row['bytes']:6} B {row['calls']:6} calls  {row['name']}")
    return int(result["coverage"] < args.min_coverage)


if __name__ == "__main__":
    raise SystemExit(main())
