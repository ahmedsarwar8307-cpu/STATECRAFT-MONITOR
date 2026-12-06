import copy
import unittest

from backend.main import validate_ai_assessment


def valid_assessment():
    return {
        "executive_overview": [
            "Coverage of the country was recorded across several publishers.",
            "The available dataset is limited to the selected collection period.",
        ],
        "major_developments": [
            "Diplomatic engagement appeared in multiple collected headlines.",
            "Technology reporting represented a smaller share of the coverage.",
        ],
        "analytical_observations": [
            "The reporting sample is concentrated in a narrow time window.",
            "Publisher overlap indicates attention, not independent verification.",
        ],
        "potential_implications": [
            "If the pattern continues, diplomatic coverage may remain prominent.",
            "Further reporting could clarify whether the technology issue persists.",
        ],
        "uncertainties_information_gaps": [
            "The collected headlines do not establish the full policy context.",
            "The dataset cannot establish whether reported developments were implemented.",
        ],
    }


class AIAssessmentValidationTests(unittest.TestCase):
    def test_valid_assessment_is_accepted(self):
        result = validate_ai_assessment(valid_assessment())
        self.assertEqual(len(result), 5)
        self.assertEqual(len(result["executive_overview"]), 2)

    def test_missing_section_is_rejected(self):
        payload = valid_assessment()
        payload.pop("uncertainties_information_gaps")
        with self.assertRaises(ValueError):
            validate_ai_assessment(payload)

    def test_extra_section_is_rejected(self):
        payload = valid_assessment()
        payload["unsupported_claims"] = ["An unsupported claim.", "Another claim."]
        with self.assertRaises(ValueError):
            validate_ai_assessment(payload)

    def test_sections_must_have_two_to_four_items(self):
        payload = valid_assessment()
        payload["executive_overview"] = ["Only one statement."]
        with self.assertRaises(ValueError):
            validate_ai_assessment(payload)

        payload = valid_assessment()
        payload["executive_overview"].append("A fifth statement.")
        payload["executive_overview"].append("A sixth statement.")
        payload["executive_overview"].append("A seventh statement.")
        with self.assertRaises(ValueError):
            validate_ai_assessment(payload)

    def test_duplicate_statement_across_sections_is_rejected(self):
        payload = valid_assessment()
        payload["major_developments"][0] = payload["executive_overview"][0]
        with self.assertRaises(ValueError):
            validate_ai_assessment(payload)

    def test_database_article_id_marker_is_rejected(self):
        payload = valid_assessment()
        payload["major_developments"][0] += " [Article ID: 109]"
        with self.assertRaises(ValueError):
            validate_ai_assessment(payload)

    def test_non_string_items_are_rejected(self):
        payload = valid_assessment()
        payload["executive_overview"][0] = {"claim": "not a string"}
        with self.assertRaises(ValueError):
            validate_ai_assessment(payload)


if __name__ == "__main__":
    unittest.main()
