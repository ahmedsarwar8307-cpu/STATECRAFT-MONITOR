import unittest

from src.topic_classifier import REGRESSION_TESTS, classify_topic


class TopicClassifierRegressionTests(unittest.TestCase):
    def test_embedded_regression_cases(self):
        for test in REGRESSION_TESTS:
            with self.subTest(headline=test["headline"]):
                result = classify_topic(test["headline"])
                detected = set() if result == "Uncategorized" else set(result.split(", "))
                self.assertTrue(
                    set(test["must_have"]).issubset(detected),
                    f"Missing {set(test['must_have']) - detected}; got {result}",
                )
                self.assertTrue(
                    set(test["must_not_have"]).isdisjoint(detected),
                    f"Unexpected {set(test['must_not_have']) & detected}; got {result}",
                )

    def test_labour_strike_is_not_classified_as_military_conflict(self):
        result = set(classify_topic("Workers and unions call for nationwide strike").split(", "))
        self.assertTrue({"Politics", "Society"}.issubset(result))
        self.assertTrue({"Military", "Conflict"}.isdisjoint(result))


if __name__ == "__main__":
    unittest.main()
