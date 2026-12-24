"""Test old MCP calls against two local tools/list snapshots, without execution."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from jsonschema import Draft202012Validator, SchemaError
from referencing import Registry
from referencing.exceptions import Unresolvable


def decode(s):
    def reject(_):
        raise ValueError("non-finite number")

    def unique(items):
        obj = dict(items)
        if len(obj) != len(items):
            raise ValueError("duplicate JSON key")
        return obj

    return json.loads(s, object_pairs_hook=unique, parse_constant=reject, parse_float=number)


def number(s):
    import math

    value = float(s)
    if not math.isfinite(value):
        raise ValueError("non-finite number")
    return value


def validators(data):
    if not isinstance(data, dict):
        raise ValueError("expected tools/list result")
    payload = data.get("result", data)
    if not isinstance(payload, dict) or not isinstance(payload.get("tools"), list):
        raise ValueError("missing tools list")
    if payload.get("nextCursor"):
        raise ValueError("combine paginated tools/list responses first")
    out = {}
    for tool in payload["tools"]:
        if not isinstance(tool, dict):
            raise ValueError("invalid tool entry")
        name = tool.get("name")
        if not isinstance(name, str) or not name.strip() or name in out:
            raise ValueError("expected unique tool names")
        schema = tool.get("inputSchema")
        if not isinstance(schema, dict) or schema.get("type") != "object":
            raise ValueError("expected an object inputSchema")
        if schema.get("$schema", Draft202012Validator.META_SCHEMA["$id"]) != Draft202012Validator.META_SCHEMA["$id"]:
            raise ValueError("only JSON Schema Draft 2020-12 is supported")
        Draft202012Validator.check_schema(schema)
        # The registry has no retriever. Local fragments work, remote resources do not.
        out[name] = Draft202012Validator(schema, registry=Registry())
    return out


def unpack(row):
    if not isinstance(row, dict):
        raise ValueError("expected a JSON object")
    if "method" in row:
        if row["method"] != "tools/call":
            raise ValueError("expected tools/call")
        row = row.get("params")
    if not isinstance(row, dict) or not isinstance(row.get("name"), str) or not row["name"].strip():
        raise ValueError("missing tool name")
    args = row.get("arguments", {})
    if not isinstance(args, dict):
        raise ValueError("tool arguments must be an object")
    return row["name"], args


def verdict(tools, name, args):
    if name not in tools:
        return "absent"
    error = next(tools[name].iter_errors(args), None)
    if error is None:
        return "accepted"
    return str(error.validator or "invalid")


def check(old, new, lines):
    before, after = validators(old), validators(new)
    rows = []
    stats = Counter(stable=0, regression=0, recovered=0, invalid_before_and_after=0)
    for line_number, raw in enumerate(lines, 1):
        if not raw.strip():
            continue
        try:
            name, args = unpack(decode(raw))
            a, b = verdict(before, name, args), verdict(after, name, args)
        except (ValueError, Unresolvable, RecursionError) as exc:
            raise ValueError(f"cannot evaluate call on line {line_number}") from exc
        outcome = {
            (True, True): "stable", (True, False): "regression",
            (False, True): "recovered", (False, False): "invalid_before_and_after",
        }[a == "accepted", b == "accepted"]
        stats[outcome] += 1
        rows.append(dict(line=line_number, before=a, after=b, outcome=outcome))
    if not rows:
        raise ValueError("no recorded calls")
    return {"counts": dict(stats), "calls": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="*", type=Path, help="OLD.json NEW.json CALLS.jsonl")
    p.add_argument("--demo", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--report-only", action="store_true", help="do not exit 1 on new failures")
    args = p.parse_args(argv)
    if args.demo and not args.files:
        paths = [Path(__file__).with_name("examples") / f for f in ("old.json","new.json","calls.jsonl")]
    elif len(args.files) == 3 and not args.demo:
        paths = args.files
    else:
        p.error("provide --demo or OLD.json NEW.json CALLS.jsonl")
    try:
        old, new = (decode(path.read_text(encoding="utf-8-sig")) for path in paths[:2])
        with paths[2].open(encoding="utf-8-sig") as stream:
            report = check(old, new, stream)
    except (SchemaError, RecursionError, Unresolvable, OSError, UnicodeError):
        p.error("unreadable input, invalid schema or unresolved reference")
    except ValueError as exc:
        if str(exc).startswith("cannot evaluate call on line "):
            p.error(str(exc))
        p.error("invalid JSON, tool catalog or call input")
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(" · ".join(f"{n} {key}" for key, n in report["counts"].items()))
        for row in report["calls"]:
            if row["outcome"] != "stable":
                print(f"line {row['line']}  {row['outcome']}  {row['before']} -> {row['after']}")
    return int(report["counts"]["regression"] > 0 and not args.report_only)


if __name__ == "__main__":
    raise SystemExit(main())
