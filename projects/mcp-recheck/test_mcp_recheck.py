from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
import unittest
from unittest.mock import patch

from mcp_recheck import check, decode, main, validators


def tools(**schema):
    return {"tools":[{"name":"secret-tool","inputSchema":{"type":"object",**schema}}]}


SAMPLE = '{"name":"secret-tool","arguments":{"secret-field":"secret-text"}}'


class SchemaTests(unittest.TestCase):
    def test_all_transitions(self):
        outputs = StringIO()
        with redirect_stdout(outputs):
            self.assertEqual(main(["--demo","--json"]),1)
        self.assertEqual(json.loads(outputs.getvalue())["counts"],
                         dict(stable=0, regression=2, recovered=1, invalid_before_and_after=1))
        with redirect_stdout(StringIO()):
            self.assertEqual(main(["--demo","--report-only"]),0)

    def test_unobserved_optional_change(self):
        r = check(tools(), tools(properties={"new":{"type":"number"}}), [SAMPLE])
        self.assertEqual(r["counts"]["stable"],1)

    def test_redaction_and_line_number(self):
        r = check(tools(),tools(required=["customer"]),["",SAMPLE])
        self.assertEqual(r["calls"][0]["line"],2)
        self.assertNotIn("secret",json.dumps(r))
        self.assertNotIn("customer",json.dumps(r))

    def test_ref_is_local(self):
        s = tools(**{"$defs":{"arg":{"type":"number"}},
                     "properties":{"secret-field":{"$ref":"#/$defs/arg"}}})
        self.assertEqual(check(tools(),s,[SAMPLE])["calls"][0]["after"],"type")

    def test_no_remote_reference_fetch(self):
        with patch("socket.socket.connect",side_effect=AssertionError("unexpected connection")):
            with self.assertRaisesRegex(ValueError,"line 1"):
                check(tools(),tools(**{"$ref":"https://example.invalid/s"}),[SAMPLE])

    def test_unknown_call_is_not_a_regression(self):
        r = check(tools(),tools(),['{"name":"unused"}'])
        self.assertEqual(r["counts"]["invalid_before_and_after"],1)

    def test_catalog_errors(self):
        for obj in [{"tools":[],"nextCursor":"more"},{"tools":tools()["tools"]*2},[],
                    tools(**{"$schema":"http://json-schema.org/draft-07/schema#"})]:
            with self.assertRaises(ValueError):
                validators(obj)

    def test_invalid_calls(self):
        for line in ["","[]",'{"name":"x","arguments":null}','{"method":"ping"}','{"name":"x","name":"x"}']:
            with self.assertRaises(ValueError):
                check(tools(),tools(),[line])

    def test_cli_requires_inputs(self):
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as err:
            main([])
        self.assertEqual(err.exception.code,2)

    def test_nonfinite_json(self):
        for data in ("NaN","1e999"):
            with self.assertRaises(ValueError):
                decode(data)
