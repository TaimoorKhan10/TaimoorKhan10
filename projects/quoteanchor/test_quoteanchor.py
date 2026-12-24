from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from quoteanchor import audit, main


def cite(quote="abc", **params):
    obj = dict(id="1",doc="x",start=0,end=len(quote),quote=quote)
    return json.dumps({**obj, **params})


class QuoteTests(unittest.TestCase):
    def test_overlap_is_ambiguous(self):
        report,_ = audit({"x":"aaa"},{"x":"aaaa"},[cite("aaa")])
        self.assertEqual(report["counts"],{"ambiguous":1})

    def test_exact_match_only(self):
        report,_ = audit({"x":"café"},{"x":"cafe\u0301"},[cite("café")])
        self.assertEqual(report["counts"],{"quote_missing":1})

    def test_code_point_offsets(self):
        report, rows = audit({"x":"abc"},{"x":"🧭\nabc"},[cite()])
        self.assertEqual(report["citations"][0]["after"],[2,5])
        self.assertEqual(rows[0]["start"],2)

    def test_redaction(self):
        r,_=audit({"x":"secret"},{"x":"private secret"},[cite("secret",id="secret")])
        self.assertNotIn("secret",json.dumps(r))

    def test_invalid_source(self):
        for line in [cite(end=30),cite(start=False),cite(end=-2),cite("zzz"),'{"id":1,"id":1}',""]:
            with self.assertRaises(ValueError):
                audit({"x":"abc"},{"x":"abc"},[line])

    def test_no_cross_document_repair(self):
        r,_=audit({"x":"abc"},{"y":"abc"},[cite()])
        self.assertEqual(r["counts"],{"document_missing":1})

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            audit({"x":"abc"},{"x":"abc"},[cite(),cite()])

    def test_refuse_partial_repair(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(StringIO()):
            dest = Path(d)/"out"
            self.assertEqual(main(["--demo","--repair",str(dest)]),1)
            self.assertFalse(dest.exists())

    def test_round_trip_and_no_overwrite(self):
        base=Path(__file__).with_name("examples")
        paths = [str(base/f) for f in ("old.json","new.json","unique.jsonl")]
        with tempfile.TemporaryDirectory() as d, redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            dest=str(Path(d)/"out")
            self.assertEqual(main(paths),1)
            self.assertEqual(main(paths+["--repair",dest]),0)
            self.assertEqual(main([paths[1],paths[1],dest]),0)
            with self.assertRaises(SystemExit) as exc:
                main(paths+["--repair",dest])
            self.assertEqual(exc.exception.code,2)
