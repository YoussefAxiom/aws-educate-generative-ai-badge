import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from verify_badge import check, load, summary  # noqa: E402


class BadgeRecordTests(unittest.TestCase):
    def setUp(self):
        self.record = load(ROOT / "badge" / "badge.json")

    def test_the_shipped_record_passes(self):
        self.assertEqual(check(self.record), [])

    def test_a_missing_field_is_reported(self):
        broken = copy.deepcopy(self.record)
        del broken["issuer"]
        self.assertTrue(any("missing field: issuer" in problem for problem in check(broken)))

    def test_a_url_that_is_not_a_credly_badge_is_reported(self):
        broken = copy.deepcopy(self.record)
        broken["credly_url"] = "https://www.credly.com/"
        self.assertTrue(any("not a Credly badge URL" in problem for problem in check(broken)))

    def test_a_future_date_is_reported(self):
        broken = copy.deepcopy(self.record)
        broken["issued_on"] = "2099-01-01"
        self.assertTrue(any("in the future" in problem for problem in check(broken)))

    def test_a_bad_date_is_reported(self):
        broken = copy.deepcopy(self.record)
        broken["issued_on"] = "29/12/2026"
        self.assertTrue(any("not an ISO date" in problem for problem in check(broken)))

    def test_two_skills_are_not_enough(self):
        broken = copy.deepcopy(self.record)
        broken["skills"] = ["AI", "AWS Cloud"]
        self.assertTrue(any("fewer than three skills" in problem for problem in check(broken)))

    def test_a_thin_earning_criteria_is_reported(self):
        broken = copy.deepcopy(self.record)
        broken["earning_criteria"] = "pass it"
        self.assertTrue(any("too short" in problem for problem in check(broken)))

    def test_the_summary_names_the_badge_and_the_recipient(self):
        text = summary(self.record)
        self.assertIn("AWS Educate", text)
        self.assertIn(self.record["issued_to"], text)


if __name__ == "__main__":
    unittest.main()
