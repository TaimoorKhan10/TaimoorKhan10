# How a perfect ranking scored 0.2

[Interactive measurements](https://runspan.publicmug1.chatgpt.site/cutoff.html) · [BEIR pull request 241](https://github.com/beir-cellar/beir/pull/241) · [Rankprobe](../../projects/rankprobe)

[Issue 239](https://github.com/beir-cellar/beir/issues/239) describes a repeated cutoff in custom metrics. [PR 240](https://github.com/beir-cellar/beir/pull/240) addresses that path. I checked the separate standard evaluator and found that it also accumulates and averages twice. Two queries hide the error because doubling the sum and dividing by two again cancel each other.

| Perfect queries | NDCG@1 with [1, 2] | With [1, 2, 1] | With patch |
|---:|---:|---:|---:|
| 1 | 1 | 2 | 1 |
| 2 | 1 | 1 | 1 |
| 3 | 1 | 0.66667 | 1 |
| 10 | 1 | 0.2 | 1 |

## Reproduce in a fresh environment

Run these commands from this directory with Python 3.12, Git, and an empty working directory named beir-source or no directory by that name. Only the retrieval modules and their scoring dependency are needed.

```sh
python -m pip install pytrec-eval-terrier==0.5.11 pytest
git clone https://github.com/beir-cellar/beir.git beir-source
git -C beir-source checkout --detach ef83d29307061c65d04b035b4f4e7c18bd8374af
export PYTHONPATH="$PWD/beir-source"
python experiment.py > before.json
git -C beir-source apply ../standard.patch
python experiment.py > after.json
python verify.py
python -m pytest -q beir-source/tests/test_repeated_cutoffs.py
```

For lighter environments, copy the three modules beir/retrieval/evaluation.py, beir/retrieval/custom_metrics.py and beir/retrieval/search/base.py at the pinned revision into the same paths under beir-source. This is the layout used for the local verification.

Of 897 pairs, 396 changed. All unique-cutoff runs and all scores at rank two were unchanged. The proposed fix matched all 7,176 expected metric values within five-decimal rounding. Each query has one judged relevant document and one returned document, so all four rank-one metrics equal the hit rate. At rank two, precision is half that rate. These fixtures test arithmetic, not retrieval quality on real data.

Download measured JSON for [before](https://runspan.publicmug1.chatgpt.site/before.json) and [after](https://runspan.publicmug1.chatgpt.site/after.json). Code and tests prepared with Codex assistance.
