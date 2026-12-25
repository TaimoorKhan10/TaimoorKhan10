import unittest
from rankprobe import audit, normalize


def accuracy(qrels, run, cutoffs):
    return {f"hit@{k}": sum(any(d in qrels[q] for d in sorted(ds, key=ds.get, reverse=True)[:k])
                            for q, ds in run.items()) / len(qrels) for k in cutoffs}


class TestAudit(unittest.TestCase):
    def test_correct(self):
        self.assertEqual(audit(accuracy), {"checks": 48, "failed": 0, "failures": {}})

    def test_duplicate(self):
        def bug(q, r, ks):
            return {k: v * len(ks) for k, v in accuracy(q, r, ks).items()}
        self.assertEqual(list(audit(bug)["failures"]), ["repeat_cutoff"])

    def test_insertion_order(self):
        report = audit(lambda q, r, k: {"hit": float(next(iter(r["q0"])) == "d0")})
        self.assertEqual(report["failed"], 8)
        self.assertIn("reverse_documents", report["failures"])

    def test_aggregate_instead_of_mean(self):
        self.assertIn("replicate_queries", audit(lambda q, r, k: {"total": len(q)})["failures"])

    def test_input_isolation(self):
        def destructive(q, r, ks):
            result = accuracy(q, r, ks)
            r.clear()
            return result
        self.assertEqual(audit(destructive)["failed"], 0)

    def test_invalid(self):
        for output in ({}, {"x": float("nan")}, [{"x": 1}, {"x": 2}]):
            with self.assertRaises(ValueError):
                normalize(output)

    def test_exceptions(self):
        def reject(q, r, ks):
            if len(set(ks)) < len(ks):
                raise ValueError()
            return accuracy(q, r, ks)
        self.assertEqual(audit(reject)["failed"], 8)
