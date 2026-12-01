"""Compliance payload regressions; no network calls."""
import unittest
from unittest.mock import patch

import case_generator as cg

SECTIONS = {"caselet": {"text": "The District Collector organised a camp. " * 20}}
META = {"word_target": 1500}


class ComplianceNormalizationTests(unittest.TestCase):
    def test_string_items_do_not_break_consumers(self):
        comp = cg.normalize_compliance({
            "findings": ["Plain string finding", {"original_text": ["a", "b"], "suggestion": None}],
            "abbreviations": ["DC"],
            "footnotes": ["Gram Sabha: village assembly", "Untitled note"],
            "references": [{"title": "Report"}],
            "word_count": "120",
        })
        for f in comp["findings"]:
            self.assertIsInstance(f["original_text"], str)
            self.assertIsInstance(f["suggestion"], str)
        self.assertEqual(comp["footnotes"][0], {"term": "Gram Sabha", "footnote_text": "village assembly"})
        self.assertEqual(comp["footnotes"][1]["footnote_text"], "Untitled note")
        self.assertIsInstance(comp["references"][0], str)
        self.assertEqual(comp["word_count"], 120)

    def test_full_pipeline_and_exports_with_string_ai_output(self):
        def fake(prompt, *a, **k):
            if "PROMPT 5" in prompt:
                return {"abbreviations": ["DC"], "footnotes": ["Collector: district head"],
                        "references": ["Ref A"]}
            return {"findings": ["loose string", {"original_text": "organised", "suggestion": "arranged",
                                                  "section": "Caselet", "severity": "Low"}]}
        with patch.object(cg, "_call_json", side_effect=fake):
            comp = cg.run_compliance_passes("caselet", SECTIONS, META, [])
        _, applied, _ = cg.apply_compliance_fixes("caselet", SECTIONS, comp["findings"],
                                                   range(len(comp["findings"])))
        self.assertGreaterEqual(applied, 1)
        legacy = {"footnotes": ["Collector: district head"], "references": ["Ref A"]}
        cg.build_case_docx("caselet", {"title": "T"}, SECTIONS, legacy)
        cg.build_case_pdf("caselet", {"title": "T"}, SECTIONS, legacy)


if __name__ == "__main__":
    unittest.main()
