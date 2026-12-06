import unittest

from src.country_recognizer import find_countries


class CountryRecognitionRegressionTests(unittest.TestCase):
    def test_clear_city_name_identifies_its_country(self):
        self.assertIn("Georgia", find_countries("Officials meet in Tbilisi"))

    def test_shared_city_names_do_not_assign_multiple_countries(self):
        for city, possible_countries in (
            ("London", {"Canada", "United Kingdom"}),
            ("Hyderabad", {"India", "Pakistan"}),
            ("Tripoli", {"Lebanon", "Libya"}),
        ):
            with self.subTest(city=city):
                detected = set(find_countries(f"Officials meet in {city}"))
                self.assertTrue(possible_countries.isdisjoint(detected))

    def test_common_word_city_name_is_not_mistaken_for_a_country(self):
        self.assertNotIn("France", find_countries("Nice work by diplomats after talks"))

    def test_explicit_country_name_still_works_with_ambiguous_city(self):
        self.assertEqual(
            find_countries("Officials meet in London, United Kingdom"),
            ["United Kingdom"],
        )

    def test_demonym_still_identifies_country(self):
        self.assertIn("Turkey", find_countries("Turkish foreign minister announces talks"))

    def test_us_currency_is_not_mistaken_for_united_states(self):
        self.assertNotIn("United States", find_countries("Company agrees to pay US$250m"))

    def test_empty_input_is_safe(self):
        self.assertEqual(find_countries(None), [])
        self.assertEqual(find_countries("   "), [])


if __name__ == "__main__":
    unittest.main()
