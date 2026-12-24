# Toolweigh

**Which MCP tools fit in a fixed context budget?** Given a saved tool catalog and historical call counts, Toolweigh picks the subset covering the most recorded calls. It uses exact 0/1 knapsack optimization with a sparse frontier of cost and coverage pairs.

No model calls, server connections or dependencies. Run with Python 3.10+ from this directory.

```sh
python toolweigh.py --demo
python toolweigh.py --demo --pin deploy
```

In the synthetic workload, `read` and `search` cover 87 of 100 calls in 234 bytes. Pinning the 286-byte `deploy` definition leaves too little room for either one at the same 300-byte budget. Increase the budget or keep deployment tools in a separate workflow.

## Bring your own catalog

```sh
python toolweigh.py examples/tools.json examples/counts.json --budget 400 --min-coverage 0.9 --json
```

Use the result of MCP `tools/list` (an object containing `tools`, optionally wrapped in `result`) and a JSON object mapping tool names to nonnegative integer counts. Merge all pages before running. Repeat `--pin NAME` for mandatory tools. A tool absent from the catalog cannot be selected. Its calls still count against coverage.

**Measurement.** Cost is the sum of compact UTF-8 JSON sizes of individual definitions. This excludes the enclosing array, separators between tools and provider-specific wrapping. Bytes are reproducible across runs. To estimate tokens or cost, measure the chosen definitions with the tokenizer and envelope your provider uses.

**Limits.** Historical call coverage weights every invocation equally. A low-frequency tool can still be essential for completing a workflow. Test the proposed subset on held-out tasks. No tool is disabled automatically. Large catalogs with over 50,000 nondominated states are refused.

The algorithm reserves mandatory tools first. For each remaining definition it considers keeping or deferring it. If an existing selection costs less and covers at least as many calls, the more expensive state can never win. Equal coverage favors fewer bytes, with deterministic name ordering for ties.

Exit 0 means the coverage target was met, 1 means it was missed and 2 means the input or budget is invalid. Output includes tool names. Review before sharing.

```sh
python -m unittest -v
```

The [tests](test_toolweigh.py) compare 180 seeded workloads with exhaustive enumeration, including an example where greedily selecting by frequency per byte misses the optimum.
