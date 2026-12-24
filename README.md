# Taimoor Khan

I build developer tools for testing AI agents, MCP servers and search systems. At [Throne](https://usethrone.dev), I work on how MCP servers behave across clients.

[Try Runspan](https://runspan.publicmug1.chatgpt.site/) · [Explore Rankshift](https://runspan.publicmug1.chatgpt.site/rankshift.html) · [Engineering notes](https://github.com/TaimoorKhan10/TaimoorKhan10/blob/main/SYSTEMS.md) · [LinkedIn](https://linkedin.com/in/taimoor-khan-87501226a) · [Email](mailto:hello@usethrone.dev)

## Runspan

A local profiler for Codex and Claude Code. Open a session, inspect concurrent tool calls and compare timing against a baseline. The browser processes the log locally.

[![Open the interactive Runspan profiler. In a 48-second synthetic session, 27 tool calls overlap for 30.6 seconds.](https://raw.githubusercontent.com/TaimoorKhan10/TaimoorKhan10/main/runspan.svg)](https://runspan.publicmug1.chatgpt.site/)

In this synthetic run, shell commands span **26.6 seconds**. They run alone for just **6.9 seconds**. Select **Exclusive** in the demo to see exactly when.

[Open the profiler](https://runspan.publicmug1.chatgpt.site/) · [Offline ZIP](https://runspan.publicmug1.chatgpt.site/runspan.zip) · [Source and Python CLI](https://github.com/TaimoorKhan10/agentops-control-tower/tree/master/runspan) · [Browser and CLI parity tests](https://github.com/TaimoorKhan10/agentops-control-tower/blob/master/runspan/web/engine.test.cjs)

## Selected work

| Project | Engineering focus | Explore |
| --- | --- | --- |
| [replayd](https://github.com/TaimoorKhan10/replayd) | Diff agent traces in CI and replay failed runs to catch repeated writes, skipped checks and changed arguments. | [GitHub Action](https://github.com/TaimoorKhan10/replayd#add-the-check-to-a-workflow) |
| [Rankshift](https://github.com/TaimoorKhan10/Enterprise-RAG-Framework/tree/master/rankshift) | Compare two search rankings and find lost evidence, even when mean recall, MRR and nDCG stay flat. | [Live report](https://runspan.publicmug1.chatgpt.site/rankshift.html) |
| [Throne MCP Gate](https://github.com/usethrone/throne-ci) | Test servers in disposable Firecracker microVMs against recorded Claude Code and Cursor interactions. | [Marketplace](https://github.com/marketplace/actions/throne-mcp-gate) |
| [MLOps Forge](https://github.com/TaimoorKhan10/MLOps-Forge) | Detect entities shared between training and test sets even when every row ID is unique. | [Leakage example](https://github.com/TaimoorKhan10/MLOps-Forge#try-the-example) |

## Small tools for AI pipelines

These Python CLIs run locally. [All three passed on Python 3.10 and 3.13](https://github.com/TaimoorKhan10/TaimoorKhan10/actions/runs/51673856753).

- [Toolweigh](https://github.com/TaimoorKhan10/TaimoorKhan10/tree/main/projects/toolweigh) selects MCP tools under a byte budget. In the sample workload, two tools cover 87 of 100 calls in 234 bytes.
- [MCP Recheck](https://github.com/TaimoorKhan10/TaimoorKhan10/tree/main/projects/mcp-recheck) shows which recorded calls a proposed schema change would break.
- [QuoteAnchor](https://github.com/TaimoorKhan10/TaimoorKhan10/tree/main/projects/quoteanchor) checks citations after a document edit. It moves a quote only when exactly one match remains.

## Engineering notes

[When an evaluation silently skips data](https://github.com/TaimoorKhan10/TaimoorKhan10/tree/main/contributions/evals-1881) reproduces an OpenAI Evals issue where a reader loads one of three examples from nested folders. The [regression check](https://github.com/TaimoorKhan10/TaimoorKhan10/actions/runs/51673268716) demonstrates the failure and tests the proposed fix.

[How to evaluate a coding agent](https://github.com/TaimoorKhan10/TaimoorKhan10/blob/main/SYSTEMS.md) covers six experiments, from testing a retry after a lost response to finding out whether a grader notices a skipped test.
