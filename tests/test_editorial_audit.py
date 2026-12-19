import copy
from datetime import date
import unittest

from bot.editorial_audit import audit, format_markdown, review_issue


class TestEditorialAudit(unittest.TestCase):
    def setUp(self):
        self.day = date(2026, 12, 18)
        self.tools = [
            {
                "id": "alpha", "name": "Alpha", "url": "https://alpha.example/",
                "category": "Category", "summary": "A tool", "status": "approved",
                "editorial_reviewed": "2026-12-18", "editorial_source": "https://alpha.example/docs",
                "use_case": "A task", "evaluation_tip": "Try a sample",
                "features": ["A feature"], "best_for": ["An audience"], "score": None,
            },
            {
                "id": "beta", "name": "Beta", "url": "https://beta.example/",
                "category": "Category", "summary": "A tool", "status": "approved",
                "editorial_reviewed": "2026-11-01", "score": 8,
            },
            {
                "id": "pending", "name": "Pending", "url": "https://pending.example/",
                "category": "Category", "summary": "A tool", "status": "pending",
            },
        ]
        self.guides = [
            {"id": "overview", "category": "Category"},
            {"id": "focused", "category": "Category", "tool_ids": ["alpha", "beta"],
             "reviewed": "2026-12-18",
             "sources": [{"label": "Alpha docs", "url": "https://alpha.example/docs"}]},
            {"id": "unpublished", "category": "Category", "tool_ids": ["alpha", "pending"]},
        ]
        self.affiliates = [
            {"id": "alpha", "status": "approved", "url": "https://ref.example/alpha",
             "verified_host": "ref.example", "program_url": "https://alpha.example/partner",
             "approved_on": "2026-12-17"},
            {"id": "beta", "status": "disabled"},
        ]

    def test_read_only_review_counts_and_flags(self):
        inputs = (self.tools, self.guides, self.affiliates,
                  [{"status": "pending"}, {"status": "reviewed"}],
                  [{"review_status": "pending"}, {"review_status": "approved"}])
        original = copy.deepcopy(inputs)
        result = audit(*inputs, self.day)
        self.assertEqual(result["counts"], {
            "approved_tools": 2, "archived_listings": 0, "publishable_guides": 2, "affiliate_listings": 1,
            "pending_release_announcements": 1, "pending_enrichment_suggestions": 1,
        })
        self.assertEqual(set(result["tool_issues"]), {"beta"})
        self.assertIn("review is 47 days old", result["tool_issues"]["beta"])
        self.assertIn("missing features", result["tool_issues"]["beta"])
        self.assertIn("verify benchmark evidence before retaining score", result["tool_issues"]["beta"])
        self.assertEqual(set(result["guide_issues"]), {"overview"})
        self.assertEqual(result["no_focused_guide"], [])
        self.assertEqual(inputs, original)
        rendered = format_markdown(result)
        self.assertIn("not new tools", rendered)
        self.assertNotIn("ref.example", rendered)

    def test_review_dates_and_threshold(self):
        self.assertIsNone(review_issue("2026-12-18", self.day, 30))
        self.assertIsNone(review_issue("2026-11-19", self.day, 30))
        self.assertEqual(review_issue("2026-11-18", self.day, 30), "review is 30 days old")
        self.assertEqual(review_issue("2026-12-19", self.day, 30), "future review date")
        self.assertEqual(review_issue("n/a", self.day, 30), "invalid review date")
        self.assertEqual(review_issue(None, self.day, 30), "missing review date")
        with self.assertRaises(ValueError):
            audit(self.tools, self.guides, self.affiliates, [], [], self.day, 0)

    def test_missing_focused_guide_and_invalid_reference(self):
        self.guides[1]["sources"][0]["url"] = "javascript:alert(1)"
        result = audit(self.tools, self.guides, self.affiliates, [], [], self.day)
        self.assertIn("add direct official reference links", result["guide_issues"]["focused"])
        result = audit(self.tools, self.guides[:1], self.affiliates, [], [], self.day)
        self.assertEqual(result["no_focused_guide"], ["alpha", "beta"])
