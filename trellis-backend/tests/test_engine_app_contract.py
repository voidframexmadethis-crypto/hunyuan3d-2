"""Static contract tests for the standalone engine API."""
import unittest
from pathlib import Path


class EngineAppContractTests(unittest.TestCase):
    def test_standalone_api_exposes_discovery_and_real_adapters(self):
        source = (Path(__file__).resolve().parents[1] / "engine_app.py").read_text()
        for route in (
            '"/engines"',
            '"/engines/recommend"',
            '"/engines/blender/generate"',
            '"/engines/openscad/generate"',
        ):
            self.assertIn(route, source)
        self.assertNotIn("import torch", source)
        self.assertNotIn("trellis.pipelines", source)


if __name__ == "__main__":
    unittest.main()
