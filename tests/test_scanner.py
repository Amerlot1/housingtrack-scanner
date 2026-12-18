"""Offline tests for the housing scanner's pure classification helpers.

All fixtures are synthetic. These tests must not contact property websites.
"""
import unittest

from scanner import classify, eligibility, extract_signals, normalize_results


def empty_signals():
    return {
        "availability_signals": [],
        "waitlist_signals": [],
        "bedroom_types": [],
        "rents": [],
        "sqft": [],
        "features": [],
        "program_signals": [],
    }


class NormalizeResultsTests(unittest.TestCase):
    def test_list_is_returned_as_list(self):
        rows = [{"property": "Example A"}]
        self.assertEqual(normalize_results(rows), rows)

    def test_legacy_results_dictionary_becomes_values(self):
        rows = {"results": {"a": {"name": "A"}, "b": {"name": "B"}}}
        self.assertEqual(normalize_results(rows), [{"name": "A"}, {"name": "B"}])

    def test_results_list_is_supported(self):
        rows = {"results": [{"name": "A"}]}
        self.assertEqual(normalize_results(rows), [{"name": "A"}])

    def test_unrecognized_shape_returns_empty_list(self):
        self.assertEqual(normalize_results(None), [])
        self.assertEqual(normalize_results({"unexpected": True}), [])


class ExtractSignalsTests(unittest.TestCase):
    def test_extracts_bedrooms_rent_area_and_program_signals(self):
        result = extract_signals(
            "2 bedroom available now, $2,400 monthly, 1,105 sq ft, MFTE"
        )
        self.assertIn("2br", result["bedroom_types"])
        self.assertTrue(result["availability_signals"])
        self.assertIn(2400.0, result["rents"])
        self.assertIn(1105.0, result["sqft"])
        self.assertIn("mfte", result["program_signals"])

    def test_waitlist_language_is_not_availability_language(self):
        result = extract_signals("No units available; join the wait list")
        self.assertTrue(result["waitlist_signals"])
        self.assertFalse(result["availability_signals"])


class EligibilityTests(unittest.TestCase):
    def test_qualifying_program_is_included(self):
        self.assertEqual(eligibility({"programs": ["MFTE"]}), ("included", None))

    def test_unconfirmed_program_is_review(self):
        self.assertEqual(eligibility({"programs": []}), ("review", None))

    def test_explicit_exclusion_takes_precedence(self):
        status, reason = eligibility(
            {"programs": ["ARCH"], "senior_only": True}
        )
        self.assertEqual(status, "excluded")
        self.assertEqual(reason, "senior/age-restricted")


class ClassificationTests(unittest.TestCase):
    def test_fetch_error_wins_over_text_signals(self):
        record = {"programs": ["MFTE"]}
        signals = empty_signals()
        signals["availability_signals"] = ["available\\s+now"]
        self.assertEqual(classify(record, signals, error="timeout"), "error")

    def test_excluded_property_is_not_classified_available(self):
        record = {"programs": ["MFTE"], "ha_owned": True}
        signals = empty_signals()
        signals["availability_signals"] = ["available\\s+now"]
        self.assertEqual(classify(record, signals), "excluded")

    def test_availability_signal_is_a_lead(self):
        signals = empty_signals()
        signals["availability_signals"] = ["available\\s+now"]
        self.assertEqual(classify({"programs": ["MFTE"]}, signals), "available")

    def test_waitlist_signal_is_classified_separately(self):
        signals = empty_signals()
        signals["waitlist_signals"] = ["join\\s+(?:the\\s+)?wait\\s*list"]
        self.assertEqual(classify({"programs": ["MFTE"]}, signals), "waitlist_or_limited")

    def test_missing_signal_is_unknown(self):
        self.assertEqual(classify({"programs": ["MFTE"]}, empty_signals()), "unknown")


if __name__ == "__main__":
    unittest.main()
