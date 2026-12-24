# Local tools for AI engineering

Each directory is an independent Python project with its own tests, synthetic fixtures and workflow. Start in the directory for the tool you want to run.

| Question | Project | Reproduce |
| --- | --- | --- |
| Which MCP definitions cover the most observed calls within a fixed budget? | [Toolweigh](toolweigh/) | `python toolweigh.py --demo` |
| Which recorded arguments would a new schema reject? | [MCP Recheck](mcp-recheck/) | Install `requirements.txt`, then run `python mcp_recheck.py --demo --report-only`. |
| Can an exact citation survive a source revision? | [QuoteAnchor](quoteanchor/) | `python quoteanchor.py --demo` exits 1 to flag drift. |

Use Python 3.10 or newer. The examples run locally without an API key. [Continuous integration](../.github/workflows/project-checks.yml) exercises the tools in separate jobs.
