import unittest

from flames import FlamesCalculator, Person, sibling_label, validate_age, validate_country, validate_name
from scenarios import CATEGORIES, DISCLAIMER, ScenarioGenerator


class FlamesTests(unittest.TestCase):
    def setUp(self):
        self.calculator = FlamesCalculator()

    def person(self, name, gender="Other", age=22, country="India"):
        return Person(name=name, gender=gender, age=age, country=country)

    def test_elimination_count_one(self):
        letter, removed = self.calculator.eliminate(1)
        self.assertEqual(letter, "S")
        self.assertEqual(removed, ("F", "L", "A", "M", "E"))

    def test_identical_names_use_one_full_lap(self):
        result = self.calculator.calculate(self.person("Alex"), self.person("Alex", "Boy"))
        self.assertEqual(result.remaining_count, 0)
        self.assertEqual(result.counting_number, 6)
        self.assertEqual(result.letter, "M")

    def test_gender_specific_sibling_labels(self):
        self.assertEqual(sibling_label("Boy", "Boy"), "Brothers")
        self.assertEqual(sibling_label("Girl", "Girl"), "Sisters")
        self.assertEqual(sibling_label("Boy", "Girl"), "Siblings")
        result = self.calculator.calculate(self.person("A", "Boy"), self.person("AA", "Boy"))
        self.assertEqual(result.letter, "S")
        self.assertEqual(result.relationship, "Brothers")

    def test_name_and_age_validation(self):
        self.assertEqual(validate_name("  alex  morgan "), "Alex Morgan")
        self.assertEqual(validate_age("120"), 120)
        with self.assertRaises(ValueError):
            validate_age("0")
        with self.assertRaises(ValueError):
            validate_name("123")

    def test_country_is_canonicalized(self):
        self.assertEqual(validate_country("india"), "India")

    def test_all_ten_scenarios_are_generated_and_disclaimed(self):
        p1, p2 = self.person("Alex"), self.person("Morgan", "Girl", 21, "Canada")
        result = self.calculator.calculate(p1, p2)
        scenarios = ScenarioGenerator().generate(p1, p2, result)
        self.assertEqual([item.key for item in scenarios], [key for key, _ in CATEGORIES])
        self.assertEqual(len(scenarios), 10)
        self.assertIn("NOT real predictions", DISCLAIMER)
        self.assertTrue(all(item.text.strip() for item in scenarios))

    def test_regeneration_avoids_previous_template_per_category(self):
        p1, p2 = self.person("Alex"), self.person("Morgan", "Girl", 21, "Canada")
        result = self.calculator.calculate(p1, p2)
        generator = ScenarioGenerator()
        first = generator.generate(p1, p2, result)
        second = generator.generate(p1, p2, result)
        self.assertTrue(all(a.text != b.text for a, b in zip(first, second)))


if __name__ == "__main__":
    unittest.main()
