"""Measure the effect of repeated cutoffs on BEIR's standard evaluator."""
import json
import logging
from beir.retrieval.evaluation import EvaluateRetrieval

def run(n, hits, repeats):
    qrels = {str(i): {"target": 1} for i in range(n)}
    results = {str(i): {"target" if i < hits else "miss": 1.0} for i in range(n)}
    cutoffs = [1, 2] + [1] * (repeats - 1)
    scores = EvaluateRetrieval.evaluate(qrels, results, cutoffs)
    return {key: value for group in scores for key, value in group.items()}

def experiment():
    logging.disable(logging.INFO)
    rows = []
    for n in range(1, 101):
        for hits in sorted({0, n // 2, n}):
            for repeats in (1, 2, 3):
                scores = run(n, hits, repeats)
                rows.append(dict(n=n, hits=hits, repeats=repeats, scores=scores))
    return rows

if __name__ == "__main__":
    print(json.dumps(experiment(), separators=(",", ":")))
