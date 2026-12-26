from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from evidence_test_workbench.cli import demo_contract
from evidence_test_workbench.handoff import handoff, review_page
from evidence_test_workbench.impact import compare, page
from evidence_test_workbench.module_generation import compile_module

ROOT = Path(__file__).resolve().parents[1]


class ImpactTests(unittest.TestCase):
    def setUp(self):
        self.before = handoff(compile_module(demo_contract()))
        self.after = deepcopy(self.before)

    def test_companion_example_remains_compatible(self):
        # Updating this fixture requires a fresh review in the companion project.
        data = json.dumps(self.before, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
        self.assertEqual("e06196fff1aca794350b2475f2196ab7533c1c708e3f68b6d7ef77982747015c",
                         sha256(data).hexdigest())
        self.assertFalse(compare(self.before, self.after)["handoff_changed"])

    def test_revised_contract_changes_one_case_and_preserves_its_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            def run(*args, code=0):
                result = subprocess.run([sys.executable, "-B", "-X", "utf8", *args], cwd=ROOT,
                                        capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(code, result.returncode, result.stderr)
            work = Path(tmp)
            orig = work / "before.json"
            orig.write_text(json.dumps(self.before), encoding="utf-8")
            run("examples/revise_archive.py", "--output", work / "revised.json")
            run("-m", "evidence_test_workbench", "compile", work / "revised.json", "--output", work / "new")
            cmd = ("-m", "evidence_test_workbench", "compare", orig, work / "new/handoff.json",
                   "--output", work / "impact")
            run(*cmd)
            diff = json.loads((work / "impact/impact.json").read_text(encoding="utf-8"))
            self.assertEqual({"added": 0, "removed": 0, "changed": 1, "unchanged": 3}, diff["counts"])
            self.assertEqual([{"id": "TASK-e62daab2a5e6f8a8", "fields": ["steps"],
                               "changed_claims": ["CL-ARCHIVE"]}], diff["changed"])
            self.assertIn("Restorable", (work / "impact/changes.html").read_text(encoding="utf-8"))
            run(*cmd, code=2)

    def test_shared_evidence_change_flags_all_dependents(self):
        claim = next(c for c in self.after["claims"] if c["id"] == "CL-FILTER")
        claim["quote"] = "Changed source only."
        diff = compare(self.before, self.after)
        self.assertEqual(3, len(diff["changed"]))
        self.assertTrue(all(not item["fields"] for item in diff["changed"]))
        self.assertEqual(["TASK-e62daab2a5e6f8a8"], diff["unchanged"])

    def test_step_only_citations_are_visible_and_escaped(self):
        for data in (self.before, self.after):
            data["cases"][0]["steps"][0]["exact_text_claim_ids"] = ["CL-ARCHIVE"]
        claim = next(c for c in self.after["claims"] if c["id"] == "CL-ARCHIVE")
        claim["quote"] = "<script>test</script>"
        diff = compare(self.before, self.after)
        self.assertEqual(2, len(diff["changed"]))
        for source in (page(diff, self.before, self.after), review_page(self.after)):
            self.assertEqual(2, source.count("&lt;script&gt;test&lt;/script&gt;"))
            self.assertNotIn("<script>", source)

    def test_scope_changes_are_visible_even_when_case_text_stays_the_same(self):
        self.after["deferred"] = []
        diff = compare(self.before, self.after)
        self.assertEqual(["deferred"], diff["scope_changes"])
        self.assertEqual(4, len(diff["unchanged"]))
        self.after["target"]["release"] = "v2"
        self.assertEqual(4, len(compare(self.before, self.after)["changed"]))

    def test_renamed_case_is_a_removal_and_an_addition(self):
        self.after["cases"][0]["id"] = "TASK-new"
        diff = compare(self.before, self.after)
        self.assertEqual(["TASK-new"], diff["added"])
        self.assertEqual([self.before["cases"][0]["id"]], diff["removed"])

    def test_duplicate_keys_and_missing_sources_are_invalid(self):
        self.after["cases"].append(self.after["cases"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            compare(self.before, self.after)
        self.after["cases"].pop()
        self.after["claims"] = []
        with self.assertRaisesRegex(ValueError, "Unresolved"):
            compare(self.before, self.after)
