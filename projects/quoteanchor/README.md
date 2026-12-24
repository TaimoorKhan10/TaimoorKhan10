# QuoteAnchor

**Keep exact RAG citations attached to revised documents.** Check every original span first. Relocate a quotation only when it still occurs exactly once in the same document. A deleted source, changed quote or ambiguous match blocks the entire repair.

Python 3.10+ with no dependencies. No text leaves the machine.

```sh
python quoteanchor.py --demo
```

The synthetic API guide changes its timeout from 30 to 60 seconds. The next sentence moves eight characters. One citation can be relocated and another needs review. The demo exits 1 by design.

```text
line 1  stable            [0, 9] -> [0, 9]
line 2  moved             [26, 37] -> [34, 45]
line 3  quote_missing     [10, 25]
line 4  ambiguous         [0, 17]
line 5  document_missing  [0, 11]
```

## Repair and verify

Run with two corpus snapshots and the subset of citations that can be repaired. The second command validates the new offsets against the new corpus.

```sh
python quoteanchor.py examples/old.json examples/new.json examples/unique.jsonl --repair updated.jsonl
python quoteanchor.py examples/new.json examples/new.json updated.jsonl --json
```

Each corpus is a JSON object mapping stable document IDs to strings. Each citation occupies one JSONL line with exactly these fields.

```json
{"id":"ref-1","doc":"api","start":0,"end":9,"quote":"Use POST."}
```

Offsets count Unicode code points, with an inclusive start and exclusive end. Convert UTF-16 editor positions before use. The matcher preserves case, whitespace and Unicode normalization. Repeated occurrences, even overlapping ones, are ambiguous. The original quote must match its supplied span exactly.

Reports contain line numbers and offsets. Repaired JSONL contains the original quotes and identifiers. Keep it private for sensitive corpora. Existing outputs are never replaced. Exact agreement verifies text presence only. A surrounding paragraph can reverse a claim while leaving the quoted fragment intact.

Exit 0 means every citation was stable or a requested repair succeeded. Exit 1 signals drift or unresolved evidence. Invalid input or an output error exits 2.

```sh
python -m unittest -v
```

[Fixtures](examples/) · [Implementation](quoteanchor.py) · [Tests](test_quoteanchor.py)
