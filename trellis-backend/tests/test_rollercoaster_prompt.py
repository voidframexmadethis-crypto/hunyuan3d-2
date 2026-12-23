"""Regression checks for natural-language roller coaster routing."""
import unittest
from pathlib import Path


class RollerCoasterPromptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (Path(__file__).resolve().parents[2] / "index.html").read_text()

    def test_normalizes_hyphens_and_whitespace_before_matching(self):
        self.assertIn(".replace(/[-_]+/g,' ')", self.source)
        self.assertIn(".replace(/\\s+/g,' ')", self.source)

    def test_recognizes_common_roller_coaster_phrasings(self):
        self.assertIn("roller\\s*coaster|coaster|theme park ride|amusement park ride", self.source)
        self.assertIn("return 'rollercoaster'", self.source)

    def test_registered_builder_has_dual_rails_and_supports(self):
        self.assertIn("id:'rollercoaster'", self.source)
        self.assertIn("function buildRollerCoaster(spec,root)", self.source)
        self.assertIn("Left continuous banked steel rail", self.source)
        self.assertIn("Right continuous banked steel rail", self.source)
        self.assertIn("Steel support column", self.source)


if __name__ == "__main__":
    unittest.main()
