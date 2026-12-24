"""Audit exact quotes against a revised corpus and relocate unambiguous spans."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path


def decode(text):
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("duplicate JSON key")
        return obj

    return json.loads(text, object_pairs_hook=unique)


def corpus(data):
    if not isinstance(data, dict) or not all(
        doc.strip() and isinstance(content, str) for doc, content in data.items()
    ):
        raise ValueError("expected a document ID to text mapping")
    return data


def audit(original, revision, lines):
    """Offsets are half-open Python string indices. No normalization is applied."""
    old, new = corpus(original), corpus(revision)
    records, changes = [], []
    ids = set()
    cache = {}
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = decode(line)
            if not isinstance(row, dict) or set(row) != {"id","doc","start","end","quote"}:
                raise ValueError
            key, doc, quote = row["id"], row["doc"], row["quote"]
            start, end = row["start"], row["end"]
            if not all(isinstance(x,str) and x.strip() for x in (key,doc,quote)):
                raise ValueError
            if key in ids or doc not in old or type(start) is not int or type(end) is not int:
                raise ValueError
            if not 0 <= start < end <= len(old[doc]) or old[doc][start:end] != quote:
                raise ValueError
            ids.add(key)
        except ValueError:
            raise ValueError(f"invalid citation or original span at line {n}") from None

        match = {"line":n, "before":[start,end]}
        if doc not in new:
            state = "document_missing"
        else:
            if (doc, quote) not in cache:
                text = new[doc]
                pos = text.find(quote)
                multiple = pos >= 0 and text.find(quote, pos + 1) >= 0
                cache[doc, quote] = pos, multiple
            pos, multiple = cache[doc, quote]
            if pos < 0:
                state = "quote_missing"
            elif multiple:
                state = "ambiguous"
            else:
                state = "stable" if pos == start else "moved"
                match["after"] = [pos, pos + len(quote)]
                row["start"], row["end"] = match["after"]
        match["state"] = state
        records.append(match)
        changes.append(row)

    if not records:
        raise ValueError("empty citation input")
    counts = Counter(r["state"] for r in records)
    return {"counts":dict(counts),"citations":records}, changes


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="*", type=Path, help="OLD.json NEW.json CITATIONS.jsonl")
    p.add_argument("--demo", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--repair", type=Path, help="create a new JSONL file only if all spans are unique")
    args = p.parse_args(argv)
    if args.demo and not args.files:
        files = [Path(__file__).with_name("examples")/f for f in ("old.json","new.json","citations.jsonl")]
    elif len(args.files)==3 and not args.demo:
        files = args.files
    else:
        p.error("provide --demo or OLD.json NEW.json CITATIONS.jsonl")
    try:
        original, revision = (decode(f.read_text(encoding="utf-8-sig")) for f in files[:2])
        with files[2].open(encoding="utf-8-sig") as data:
            report, rows = audit(original, revision, data)
        unresolved = any("after" not in entry for entry in report["citations"])
        if args.repair and not unresolved:
            output = "".join(json.dumps(row,ensure_ascii=True)+"\n" for row in rows)
            with args.repair.open("x",encoding="utf-8") as f:
                f.write(output)
    except (OSError,ValueError,RecursionError) as error:
        p.error(str(error))
    if args.json:
        print(json.dumps(report,indent=2))
    else:
        for entry in report["citations"]:
            result = " -> "+str(entry["after"]) if "after" in entry else ""
            print(f"line {entry['line']}  {entry['state']:<17} {entry['before']}{result}")
        if unresolved and args.repair:
            print("No file created. Resolve missing or ambiguous quotes first.")
    return int(unresolved or ("moved" in report["counts"] and not args.repair))


if __name__ == "__main__":
    raise SystemExit(main())
