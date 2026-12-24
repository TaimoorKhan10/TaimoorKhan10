# MCP Recheck

**Which recorded calls would a new MCP server reject?** Validate the same argument objects against old and candidate tool catalogs. A schema difference becomes a concrete regression only when an observed call passes the old contract and fails the new one.

Use Python 3.10+ in a fresh virtual environment. No server connection or model key is required.

```sh
python -m pip install -r requirements.txt
python mcp_recheck.py --demo --report-only
```

| Input | Old contract | Candidate | Result |
| --- | --- | --- | --- |
| Search with a query | Accepted | Limit now required | Regression |
| Search with query and limit | Additional property | Accepted | Recovered |
| Check status | Accepted | Tool removed | Regression |
| Numeric query | Wrong type | Wrong type | Already invalid |

## CI check

```sh
python mcp_recheck.py examples/old.json examples/new.json examples/calls.jsonl --json
```

The bundled example exits 1 intentionally. In CI, replace the snapshots and recorded calls with reviewed fixtures. The report returns line numbers, outcomes and the first failing validator keyword on each side. Standard reports omit tool names, values, keys, prompts and server replies.

- **Catalogs** are saved `tools/list` results or full result envelopes. Combine all pages, use unique tool names and provide object input schemas. An empty candidate catalog represents removal of all tools.
- **Calls** use one JSON object per line. Supply either `{"name":"search","arguments":{"q":"index"}}` or the corresponding JSON-RPC `tools/call` request. Omitted arguments mean an empty object.
- **Exit codes** are 0 for no new failures, 1 for a newly invalid call and 2 for invalid or unevaluable input. Report-only mode suppresses exit 1.
- **Scope** covers JSON Schema Draft 2020-12 argument validation. The checker treats `format` as annotation, supports local fragments, and does not fetch external references. Use trusted schemas. Expensive patterns can consume significant resources. A passing sample does not prove compatibility for unobserved calls or server behavior.

```sh
python -m unittest -v
```

[Fixtures](examples/) · [Implementation](mcp_recheck.py) · [Tests](test_mcp_recheck.py)
