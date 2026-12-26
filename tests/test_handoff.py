import json
from pathlib import Path
import tempfile
import unittest

from evidence_test_workbench.cli import demo_contract, write_outputs
from evidence_test_workbench.handoff import handoff, review_page
from evidence_test_workbench.module_generation import compile_module


class HandoffTests(unittest.TestCase):
    def test_exports_stable_draft_with_sources_and_explicit_deferred_work(self):
        contract = demo_contract()
        result = compile_module(contract)
        draft = handoff(result)
        result["summary"]["elapsed_seconds"] += 1
        self.assertEqual(draft, handoff(result))
        self.assertEqual("draft", draft["status"])
        self.assertEqual(4, len(draft["cases"]))
        self.assertEqual(["O-SYNC"], [row["id"] for row in draft["deferred"]])
        self.assertEqual({key for case in draft["cases"] for key in case["claim_ids"]},
                         {row["id"] for row in draft["claims"]})
        archive = next(row for row in draft["cases"] if "CL-ARCHIVE" in row["claim_ids"])
        self.assertEqual("TASK-e62daab2a5e6f8a8", archive["id"])
        self.assertIn("absent from the default list", archive["steps"][-1]["expected"])
        self.assertIn("present in the archive", archive["steps"][-1]["expected"])
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "out"
            write_outputs(output, contract, result)
            self.assertEqual(draft, json.loads((output / "handoff.json").read_text(encoding="utf-8")))
            self.assertIn("O-SYNC", (output / "review.html").read_text(encoding="utf-8"))

    def test_unsupported_claims_do_not_silently_become_a_complete_handoff(self):
        c = demo_contract()
        c["model"]["source_claims"][0]["semantic_status"] = "unknown"
        draft = handoff(compile_module(c))
        self.assertTrue(draft["generation_issues"] or draft["gaps"])
        self.assertTrue(all("CL-FILTER" not in row["claim_ids"] for row in draft["cases"]))

    def test_review_page_renders_requirements_as_text_and_preserves_unicode(self):
        data = handoff(compile_module(demo_contract()))
        data["cases"][0]["title"] = "审阅 <script>bad()</script>"
        data["claims"][0]["quote"] = '<img src="example">'
        html = review_page(data)
        self.assertNotIn("<script", html)
        self.assertNotIn("<img", html)
        self.assertIn("审阅 &lt;script&gt;", html)
        self.assertIn("&lt;img", html)
        self.assertIn("Unapproved", html)
