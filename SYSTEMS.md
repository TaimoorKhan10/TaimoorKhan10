# How to evaluate a coding agent

A reading list of 28 open-source projects and public repositories, organized around six experiments. Each experiment changes one variable and names the evidence to keep.

Start with a disposable checkout and a fixed task. A useful first task is to fix a parser that mishandles timestamps with explicit UTC offsets. Write the acceptance tests first. Keep the model, initial commit, task text and available tools fixed unless one of them is the variable under test.

## 1. Does the agent find the right file?

Run the task once with a short list of relevant files and once with only the failing test. Record the first correct file read, the number of unrelated files touched and the final test result. Count failed runs too.

| Project | What to examine |
| --- | --- |
| [Aider](https://github.com/Aider-AI/aider) | How a repository map helps select context for an edit |
| [Codex](https://github.com/openai/codex) | How a terminal agent moves between inspecting code, editing and running commands |
| [Claude Code](https://github.com/anthropics/claude-code) | How project instructions shape the tools a session uses |
| [OpenHands](https://github.com/OpenHands/OpenHands) | Which actions and observations cross the boundary between agent and runtime |
| [SWE-agent](https://github.com/SWE-agent/SWE-agent) | How the interface for navigating a repository changes the search path |

For a timing check, [Runspan](https://github.com/TaimoorKhan10/agentops-control-tower/tree/master/runspan) can show how much recorded tool time overlaps in supported Codex and Claude Code logs. Check the file choices separately in your local transcript.

## 2. Can a run resume safely?

Use a fake issue tracker. Have it save a comment, then simulate a lost response. Resume the task and count how many copies of the comment exist. A final answer saying “done” cannot establish that the operation happened exactly once.

| Project | What to examine |
| --- | --- |
| [LangGraph](https://github.com/langchain-ai/langgraph) | Which state survives an interruption at a checkpoint |
| [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) | How the next agent receives context during a handoff |
| [Pydantic AI](https://github.com/pydantic/pydantic-ai) | What validation failures send back to the model before a retry |

Save the original failing sequence as a [replayd regression test](https://github.com/TaimoorKhan10/replayd#test-a-policy-by-replaying-a-run). For exactly-once behavior, also assert the number of writes in the fake tracker.

## 3. Will two clients agree about the same tool?

Define an optional parameter on a local Model Context Protocol server. Send three requests with the parameter omitted, explicitly null and set to a valid value. Capture discovery, validation and the final result separately.

| Project | What to examine |
| --- | --- |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | The input schema a typed Python function exposes |
| [MCP TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk) | How a second client serializes and validates the same request |
| [MCP Inspector](https://github.com/modelcontextprotocol/inspector) | The tool list, advertised schema and direct invocation result |

[Throne MCP Gate](https://github.com/usethrone/throne-ci) brings server compatibility checks into a GitHub Actions workflow.

## 4. Did retrieval lose evidence?

Create a tiny corpus with two near-identical API guides for different versions. Repeat the same queries after changing the version filter. Keep ranked document IDs for every query so an improvement on one cannot hide a regression on another.

| Project | What to examine |
| --- | --- |
| [Faiss](https://github.com/facebookresearch/faiss) | Exact nearest-neighbor search as a reference ranking |
| [Qdrant](https://github.com/qdrant/qdrant) | How a metadata filter changes eligible neighbors |
| [Weaviate](https://github.com/weaviate/weaviate) | Ranking when keyword and vector search are combined |
| [LlamaIndex](https://github.com/run-llama/llama_index) | Which retrieved chunks reach the final response stage |

Try the [four-query comparison](https://github.com/TaimoorKhan10/Enterprise-RAG-Framework#reproduce-a-hidden-regression) where recall, MRR and nDCG all stay flat while one query loses its relevant document.

## 5. What changed the latency?

Hold the model, input tokens, output limit and hardware fixed. Compare one request with a small concurrent batch. Record time to first token and total time separately, and separate cold starts from warmed runs. If two runtimes require different weights or precision, document that difference.

| Project | What to examine |
| --- | --- |
| [Transformers](https://github.com/huggingface/transformers) | Tokenization, chat templates and generation parameters |
| [vLLM](https://github.com/vllm-project/vllm) | Request scheduling under concurrent load |
| [SGLang](https://github.com/sgl-project/sglang) | Prefix reuse across requests with shared instructions |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Local inference with different quantization levels |
| [MLX](https://github.com/ml-explore/mlx) | Where to force evaluation when timing lazy computation on Apple silicon |

## 6. Would the evaluation catch a bad release?

Make a controlled failure in a sandbox. Leave the final answer unchanged but remove the test command from the action sequence. Compare a grader that sees only the answer with one that can inspect the actions. Keep both verdicts and the observed test result.

| Project | What to examine |
| --- | --- |
| [OpenTelemetry Python](https://github.com/open-telemetry/opentelemetry-python) | Parent and child spans across application boundaries |
| [Langfuse](https://github.com/langfuse/langfuse) | Linking a trace to a dataset item and its score |
| [Phoenix](https://github.com/Arize-ai/phoenix) | Locating the failed step in a trace |
| [Promptfoo](https://github.com/promptfoo/promptfoo) | Repeatable assertions across prompt and model variants |
| [Scenario](https://github.com/langwatch/scenario) | Multi-turn behavior under a simulated user |
| [OpenAI Evals](https://github.com/openai/evals) | How an evaluation defines samples and grading |
| [LM Evaluation Harness](https://github.com/EleutherAI/lm-evaluation-harness) | Task definitions and reproducible model comparisons |
| [DSPy](https://github.com/stanfordnlp/dspy) | How changing the optimization metric changes the selected program |

## What to keep with a result

Record the starting commit, tool versions, model identifier, task, changed variable, trial count, failures and acceptance criteria. Keep raw transcripts private. Publish a minimal synthetic reproduction when the original contains code or prompts you cannot share.

These are experiment designs and reading references. Inclusion makes no claim of affiliation or benchmark results.

[Back to Taimoor Khan](https://github.com/TaimoorKhan10)
