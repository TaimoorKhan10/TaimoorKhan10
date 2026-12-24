# Taimoor Khan

I build developer tools for testing AI agents and the systems they call. At [Throne](https://usethrone.dev), I work on MCP server compatibility. My open-source work covers execution traces, regression testing and retrieval quality.

[Throne MCP Gate](https://github.com/usethrone/throne-ci) · [Engineering notes](https://github.com/TaimoorKhan10/TaimoorKhan10/blob/main/SYSTEMS.md) · [LinkedIn](https://linkedin.com/in/taimoor-khan-87501226a) · [Email](mailto:hello@usethrone.dev)

## Runspan

An offline profiler for Codex and Claude Code. It pairs tool calls with results, measures concurrency and checks timing regressions in CI.

[![Synthetic Runspan timeline showing 10 seconds covered, 4 seconds of concurrency and a 2-second gap](https://raw.githubusercontent.com/TaimoorKhan10/agentops-control-tower/master/runspan/example.svg)](https://github.com/TaimoorKhan10/agentops-control-tower/tree/master/runspan)

In this synthetic session, six calls sum to 15 seconds. Counting overlapping intervals once puts tool activity at **10 of the 12 seconds**. The remaining two seconds have no recorded tool activity.

[Run it locally](https://github.com/TaimoorKhan10/agentops-control-tower/tree/master/runspan#try-it) · [Read the algorithm](https://github.com/TaimoorKhan10/agentops-control-tower/blob/master/runspan/core.py) · [Inspect the tests](https://github.com/TaimoorKhan10/agentops-control-tower/blob/master/tests/test_runspan.py)

## Selected work

| Project | What it checks |
| --- | --- |
| [Throne MCP Gate](https://github.com/usethrone/throne-ci) | Runs an MCP server in a disposable Firecracker microVM and tests its behavior against recorded Claude Code and Cursor interactions. |
| [replayd](https://github.com/TaimoorKhan10/replayd#choose-what-to-check) | Replays saved failures against a new agent and checks tool arguments, forbidden actions and call order. |
| [Retrieval evaluation](https://github.com/TaimoorKhan10/Enterprise-RAG-Framework#reproduce-a-hidden-regression) | Finds individual queries that lose relevant documents even when recall, MRR and nDCG stay flat. |
| [MLOps Forge](https://github.com/TaimoorKhan10/MLOps-Forge#try-the-example) | Detects entities shared between training and test data even when every row ID is unique. |

## Engineering notes

[How to evaluate a coding agent](https://github.com/TaimoorKhan10/TaimoorKhan10/blob/main/SYSTEMS.md) covers six experiments, from testing a retry after a lost response to finding out whether a grader notices a skipped test.
