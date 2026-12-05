import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import soul8_grok_review as g  # noqa: E402


def good():
    with open(os.path.join(g.HERE, "fixtures", "mock_review.json"), encoding="utf-8") as f:
        return json.load(f)


class DemoTest(unittest.TestCase):
    def test_fixture_is_valid(self):
        self.assertEqual(g.validate_review(good()), [])

    def test_extract_json_from_prose(self):
        obj = g.extract_json('Sure {not json} here: {"verdict": "APPROVE"} done')
        self.assertEqual(obj, {"verdict": "APPROVE"})

    def test_rejects_bad_severity_and_dangling_reference(self):
        r = good()
        r["missed_requirements"][0]["severity"] = "urgent"
        r["suggested_changes"][0]["addresses"] = ["ZZ"]
        problems = g.validate_review(r)
        self.assertTrue(any("severity" in p for p in problems))
        self.assertTrue(any("addresses" in p for p in problems))

    def test_approve_with_findings_is_rejected(self):
        r = good()
        r["verdict"] = "APPROVE"
        self.assertTrue(g.validate_review(r))

    def test_decision_rules(self):
        d = g.decide(good())
        self.assertEqual(d["outcome"], "REVISED_HIGH_RISK_FINDINGS")
        by = {c["change"]: c["decision"] for c in d["changes"]}
        self.assertEqual(by["S1"], "accepted")   # addresses a high finding
        self.assertEqual(by["S2"], "accepted")   # medium
        self.assertEqual(by["S3"], "deferred")   # low only
        self.assertEqual(by["S4"], "accepted")   # high + medium

    def test_mock_outputs_are_stamped(self):
        with tempfile.TemporaryDirectory() as t:
            meta, _, _ = g.run(os.path.join(g.HERE, "examples", "plan.md"), t, "mock", "x")
            self.assertTrue(meta["mock"])
            for name in ("review.md", "final.md"):
                with open(os.path.join(t, name), encoding="utf-8") as f:
                    self.assertIn("MOCK RUN", f.read())
            with open(os.path.join(t, "review.json"), encoding="utf-8") as f:
                self.assertTrue(json.load(f)["_meta"]["mock"])

    def test_grok_cli_call_is_tool_free_and_read_only(self):
        argv = g.grok_cli_argv("/x/grok", "PLAN-TEXT", "m")
        self.assertIn("--tools", argv)
        self.assertEqual(argv[argv.index("--tools") + 1], "")
        self.assertIn("--disable-web-search", argv)
        self.assertIn("--no-subagents", argv)
        self.assertIn("PLAN-TEXT", argv[2])

    def test_live_backend_never_falls_back_to_mock(self):
        old = os.environ.pop("XAI_API_KEY", None)
        try:
            with self.assertRaises(g.BackendError):
                g.call_xai_api("plan", "m")
        finally:
            if old is not None:
                os.environ["XAI_API_KEY"] = old

    def test_malformed_live_output_is_rejected(self):
        orig = g.BACKENDS["mock"]
        g.BACKENDS["mock"] = lambda plan, model: "no json here"
        try:
            with tempfile.TemporaryDirectory() as t:
                with self.assertRaises(g.BackendError):
                    g.run(os.path.join(g.HERE, "examples", "plan.md"), t, "mock", "x")
        finally:
            g.BACKENDS["mock"] = orig


if __name__ == "__main__":
    unittest.main()
