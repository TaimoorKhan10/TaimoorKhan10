# Rankprobe

Would your evaluator give the same ranking a different score if the documents arrived in another order? Rankprobe calls your Python evaluator on controlled inputs, changes one property at a time and reports the first differences alongside every failing case.

[Interactive BEIR experiment](https://runspan.publicmug1.chatgpt.site/cutoff.html) · [Upstream PR 241](https://github.com/beir-cellar/beir/pull/241) · [Before](before.json) · [With the proposed patch](after.json)

## Run locally

From this directory, use Python 3.10 or newer. The checker uses the standard library. Install the evaluator you want to check separately.

```sh
python -m unittest
python rankprobe.py beir.retrieval.evaluation:EvaluateRetrieval.evaluate
python rankprobe.py beir.retrieval.custom_metrics:mrr
```

The target is imported and executed locally, so use trusted modules only. A function takes three positional arguments, qrels, scored documents by query and a list of cutoffs. Return one metric dictionary or a sequence of dictionaries with unique metric names. Exit 0 means no differences, 1 means a transformation changed the output or raised, and 2 means setup or baseline failure.

## What changes?

| Transformation | Assumption |
|---|---|
| Repeat a cutoff | Results are keyed by metric and cutoff |
| Reverse cutoff order | Each cutoff is independent |
| Reverse the query order | The aggregate is order independent |
| Reverse document insertion order | Scores determine rank, with no ties |
| Apply a positive affine score transform | Only rank matters |
| Duplicate every query under a fresh ID | The metric is a mean over queries |

Each transformation runs on eight fixtures, including perfect and mixed rankings with 1, 2, 3 and 10 queries. Each query has one relevant document among three scored results. The one-query mixed fixture is also perfect. Inputs are copied before every call. Absolute tolerance is 0.00001.

A difference is a prompt for investigation. A calibrated score, a total, or an API that explicitly rejects duplicates can violate these assumptions by design. A constant evaluator passes every consistency check. Use independent expected values too.

On [BEIR ef83d29](https://github.com/beir-cellar/beir/tree/ef83d29307061c65d04b035b4f4e7c18bd8374af), the standard evaluator failed six of 48 comparisons. Both two-query fixtures masked the error. The [patched version](https://github.com/TaimoorKhan10/beir/commit/b941e036247e45c0e116e09c1c61fe0ad95dc79a) passed all 48. The separate [897-case experiment](../../contributions/beir-241) checks numerical correctness on its fixtures.
