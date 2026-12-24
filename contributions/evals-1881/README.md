# Nested JSONL batches in OpenAI Evals

Local reproduction and proposed patch for [openai/evals#1881](https://github.com/openai/evals/issues/1881), based on [8eac7a7](https://github.com/openai/evals/commit/8eac7a7de5215c907fbddc30efdaf316913eccdd). This is an independent patch. It has not been merged upstream.

Both readers check for a `.jsonl` suffix **before** descending into a directory. A run over a folder containing one root file and two files in nested batches can silently evaluate only one of three examples.

The patch shares a path iterator between the streaming and eager readers. It descends into ordinary directories, excludes non-JSONL files during traversal, preserves explicit file inputs and skips nested local directory symlinks. The streaming limit still applies across the full input sequence. Listing order follows the storage backend.

## Check the change

[Workflow](../../.github/workflows/nested-jsonl.yml) · [Patch](evals-1881.patch)

In a clean checkout of the linked Evals revision with test dependencies installed, use the path to the downloaded patch.

```bash
git apply --check /path/to/evals-1881.patch
git apply /path/to/evals-1881.patch
python -m pytest evals/data_test.py -q
```

The automated check isolates the two relevant source files, applies the regression tests first, then the fix. It uses local files. Cloud object stores and performance on large directory trees remain untested. The repository maintainer can choose a different symlink policy. AI assistance was used for patch preparation and tests.
