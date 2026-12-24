# Taimoor Khan

I build developer tools for testing AI agents, MCP servers and search systems. At [Throne](https://usethrone.dev), I work on how MCP servers behave across clients.

[Flight recorder](https://runspan.publicmug1.chatgpt.site/flight.html) · [Release benchmark](https://runspan.publicmug1.chatgpt.site/releases.html) · [Runspan](https://runspan.publicmug1.chatgpt.site/) · [Engineering notes](https://github.com/TaimoorKhan10/TaimoorKhan10/blob/main/SYSTEMS.md) · [LinkedIn](https://linkedin.com/in/taimoor-khan-87501226a) · [Email](mailto:hello@usethrone.dev)

## Would you ship the build an agent tested?

I use [replayd](https://github.com/TaimoorKhan10/replayd) to record the decisions behind an agent’s answer. In [one example](https://runspan.publicmug1.chatgpt.site/flight.html), two controllers both report success. One has posted twice. Replaying either path makes zero additional writes.

I tested five ways to check [120 scripted releases](https://runspan.publicmug1.chatgpt.site/releases.html). Accepting any passing test let **54 of 84 invalid releases** through. Matching the tested build to a production receipt cut that to **9**, but blocked **15 of 36 valid releases** instead of 6.

[Inspect the dataset and reproduce the experiment](https://github.com/TaimoorKhan10/replayd/tree/main/benchmarks/release_checks) · [OpenAI Agents SDK example](https://github.com/TaimoorKhan10/replayd/blob/main/examples/agents_sdk.py) · [Verified run](https://github.com/TaimoorKhan10/replayd/actions/runs/51678793692)

## Runspan

A local profiler for Codex, Claude Code and replayd. Open a session, inspect concurrent tool calls and compare timing against a baseline. The browser processes the log locally.

[![Open the interactive Runspan profiler. In a 48-second synthetic session, 27 tool calls overlap for 30.6 seconds.](https://raw.githubusercontent.com/TaimoorKhan10/TaimoorKhan10/main/runspan.svg)](https://runspan.publicmug1.chatgpt.site/)

In this synthetic run, shell commands span **26.6 seconds**. They run alone for just **6.9 seconds**. Select **Exclusive** in the demo to see exactly when.

[Open the profiler](https://runspan.publicmug1.chatgpt.site/) · [Offline ZIP](https://runspan.publicmug1.chatgpt.site/runspan.zip) · [Source and Python CLI](https://github.com/TaimoorKhan10/agentops-control-tower/tree/master/runspan) · [Browser and CLI parity tests](https://github.com/TaimoorKhan10/agentops-control-tower/blob/master/runspan/web/engine.test.cjs)

## Selected work

| Project | Engineering focus | Explore |
| --- | --- | --- |
| [Rankshift](https://github.com/TaimoorKhan10/Enterprise-RAG-Framework/tree/master/rankshift) | Compare two search rankings and find lost evidence, even when mean recall, MRR and nDCG stay flat. | [Live report](https://runspan.publicmug1.chatgpt.site/rankshift.html) |
| [Throne MCP Gate](https://github.com/usethrone/throne-ci) | Test servers in disposable Firecracker microVMs against recorded Claude Code and Cursor interactions. | [Marketplace](https://github.com/marketplace/actions/throne-mcp-gate) |
| [MLOps Forge](https://github.com/TaimoorKhan10/MLOps-Forge) | Check for split leakage and conflicting evaluation labels. Reproduced a [reported ceiling](https://github.com/openai/evals/issues/1865) of 361 matches in 419 rows on a public fixture. | [Reproduction](https://github.com/TaimoorKhan10/MLOps-Forge/actions/runs/51679204538) |

[More Python tools](https://github.com/TaimoorKhan10/TaimoorKhan10/tree/main/projects) for MCP tool selection, schema changes and citation drift.

## Engineering notes

[When an evaluation silently skips data](https://github.com/TaimoorKhan10/TaimoorKhan10/tree/main/contributions/evals-1881) reproduces an OpenAI Evals issue where a reader loads one of three examples from nested folders. The [regression check](https://github.com/TaimoorKhan10/TaimoorKhan10/actions/runs/51673268716) demonstrates the failure and tests the proposed fix.

[How to evaluate a coding agent](https://github.com/TaimoorKhan10/TaimoorKhan10/blob/main/SYSTEMS.md) covers six experiments, from testing a retry after a lost response to finding out whether a grader notices a skipped test.
