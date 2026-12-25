# Taimoor Khan

I build tools for evaluating search systems and tracing AI agents. At [Throne](https://usethrone.dev), I work on MCP compatibility across clients.

[Engineering notes](https://github.com/TaimoorKhan10/TaimoorKhan10/blob/main/SYSTEMS.md) · [LinkedIn](https://linkedin.com/in/taimoor-khan-87501226a) · [Email](mailto:hello@usethrone.dev)

### [RepoMetro](https://github.com/TaimoorKhan10/repometro)

I turned Flask’s 220 source distribution paths into eight subway lines. Pick a station to browse the files or turn your own repo into a poster.

[![Flask as a subway map](https://raw.githubusercontent.com/TaimoorKhan10/repometro/main/flask.svg)](https://repometro.publicmug1.chatgpt.site/)

[Map your repo](https://repometro.publicmug1.chatgpt.site/) · [React at night](https://repometro.publicmug1.chatgpt.site/?repo=facebook/react&theme=Night) · [Put a map in your README](https://github.com/TaimoorKhan10/repometro#add-a-map-to-your-readme)

### [GitSpool](https://github.com/TaimoorKhan10/gitspool)

[Replay 40 Flask commits](https://gitspool.publicmug1.chatgpt.site/) and jump to the changes that linked two files. [Generate a standalone HTML replay](https://github.com/TaimoorKhan10/gitspool#make-your-own) for any local Git repo.

### [BEIR · Pull request #241](https://github.com/beir-cellar/beir/pull/241)

An [issue about custom metrics](https://github.com/beir-cellar/beir/issues/239) led me to test BEIR’s standard evaluator. Asking for rank one twice changed all four scores. Two queries hid the error completely.

I ran **897 synthetic cases** before and after my proposed fix. All 7,176 patched scores matched the expected values within rounding.

[Explore the results](https://runspan.publicmug1.chatgpt.site/cutoff.html) · [Reproduce the experiment](https://github.com/TaimoorKhan10/TaimoorKhan10/tree/main/contributions/beir-241) · [Test your evaluator with Rankprobe](https://github.com/TaimoorKhan10/rankprobe)

### Tools

| Project | What you can try |
| --- | --- |
| [Rankprobe](https://github.com/TaimoorKhan10/rankprobe) | Run 48 consistency checks against a Python retrieval evaluator. |
| [Runspan](https://github.com/TaimoorKhan10/agentops-control-tower/tree/master/runspan) | [Inspect a session](https://runspan.publicmug1.chatgpt.site/) and separate time spent waiting on one tool from time shared across calls. |
| [Rankshift](https://github.com/TaimoorKhan10/Enterprise-RAG-Framework/tree/master/rankshift) | [Find lost evidence](https://runspan.publicmug1.chatgpt.site/rankshift.html) in a search update whose average scores stayed flat. |
| [replayd](https://github.com/TaimoorKhan10/replayd) | [Trace a duplicate write](https://runspan.publicmug1.chatgpt.site/flight.html) behind two identical success messages. |
| [Throne MCP Gate](https://github.com/usethrone/throne-ci) | Test servers in disposable Firecracker microVMs against recorded Claude Code and Cursor interactions. | [Marketplace](https://github.com/marketplace/actions/throne-mcp-gate) |
| [MLOps Forge](https://github.com/TaimoorKhan10/MLOps-Forge) | Check for split leakage and conflicting evaluation labels. Reproduced a [reported ceiling](https://github.com/openai/evals/issues/1865) of 361 matches in 419 rows on a public fixture. | [Reproduction](https://github.com/TaimoorKhan10/MLOps-Forge/actions/runs/51679204538) |

[More Python tools](https://github.com/TaimoorKhan10/TaimoorKhan10/tree/main/projects) for MCP tool selection, schema changes and citation drift.

## Engineering notes

[When an evaluation silently skips data](https://github.com/TaimoorKhan10/TaimoorKhan10/tree/main/contributions/evals-1881) reproduces an OpenAI Evals issue where a reader loads one of three examples from nested folders. The [regression check](https://github.com/TaimoorKhan10/TaimoorKhan10/actions/runs/51673268716) demonstrates the failure and tests the proposed fix.

[How to evaluate a coding agent](https://github.com/TaimoorKhan10/TaimoorKhan10/blob/main/SYSTEMS.md) covers six experiments, from testing a retry after a lost response to finding out whether a grader notices a skipped test.
