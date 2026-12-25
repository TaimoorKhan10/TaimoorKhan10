"""Black-box consistency checks for retrieval evaluators. Python 3.10+."""
import argparse
import copy
import importlib
import json
import math
import sys


def normalize(output):
    groups = [output] if isinstance(output, dict) else list(output)
    scores = {}
    for group in groups:
        for key, value in group.items():
            if not isinstance(key, str) or key in scores or not math.isfinite(value):
                raise ValueError("expected distinct string keys and finite scalar metrics")
            scores[key] = float(value)
    if not scores:
        raise ValueError("no scores")
    return scores


def fixture(n, mixed):
    qrels, run = {}, {}
    for i in range(n):
        q = f"q{i}"
        qrels[q] = {f"d{i}": 1}
        rank = i % 3 if mixed else 0
        docs = [f"a{i}", f"b{i}"]
        docs.insert(rank, f"d{i}")
        run[q] = {doc: float(3 - j) for j, doc in enumerate(docs)}
    return qrels, run, [1, 2, 3]


def variants(qrels, run, cutoffs):
    yield "repeat_cutoff", (qrels, run, cutoffs + [1])
    yield "reverse_cutoffs", (qrels, run, cutoffs[::-1])
    yield "reverse_queries", (dict(reversed(list(qrels.items()))), dict(reversed(list(run.items()))), cutoffs)
    yield "reverse_documents", (qrels, {q: dict(reversed(list(ds.items()))) for q, ds in run.items()}, cutoffs)
    yield "rescale_scores", (qrels, {q: {d: 7 * s + 3 for d, s in ds.items()} for q, ds in run.items()}, cutoffs)
    yield "replicate_queries", (qrels | {"copy_" + q: ds for q, ds in qrels.items()},
                                run | {"copy_" + q: ds for q, ds in run.items()}, cutoffs)


def audit(evaluate):
    checks = 0
    failures = {}
    for n in (1, 2, 3, 10):
        for mixed in (False, True):
            base = fixture(n, mixed)
            expected = normalize(evaluate(*copy.deepcopy(base)))
            for name, args in variants(*base):
                checks += 1
                try:
                    actual = normalize(evaluate(*copy.deepcopy(args)))
                    diff = {k: [expected.get(k), actual.get(k)] for k in sorted(expected.keys() | actual.keys())
                            if k not in actual or k not in expected or
                            not math.isclose(expected[k], actual[k], rel_tol=0, abs_tol=1e-5)}
                except Exception as exc:
                    diff = {"exception": type(exc).__name__}
                if diff:
                    failures.setdefault(name, []).append({"queries": n, "mixed": mixed, "changes": diff})
    return {"checks": checks, "failed": sum(map(len, failures.values())), "failures": failures}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="Trusted installed callable, e.g. beir.retrieval.evaluation:EvaluateRetrieval.evaluate")
    args = parser.parse_args()
    try:
        module, path = args.target.split(":", 1)
        target = importlib.import_module(module)
        for part in path.split("."):
            target = getattr(target, part)
        report = audit(target)
    except Exception as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    return int(bool(report["failed"]))


if __name__ == "__main__":
    sys.exit(main())
