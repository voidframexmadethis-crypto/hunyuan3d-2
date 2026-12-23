"""Cross-checks for the three open-source engine adapters."""
import unittest
from blender_adapter import BLENDER_JOB_SCRIPT
from freecad_adapter import FREECAD_MACRO
from openscad_adapter import build_scad


class OpenEngineAdapterTests(unittest.TestCase):
    def test_blender_and_freecad_export_interchangeable_scene_formats(self):
        self.assertIn('export_format="GLB"', BLENDER_JOB_SCRIPT)
        self.assertIn("Part.export", FREECAD_MACRO)
        self.assertIn("Part.makeCompound", FREECAD_MACRO)

    def test_openscad_builds_safe_structured_solid_code(self):
        result = build_scad({"objects": [{
            "type": "sphere", "location": [0, 0, 0],
            "dimensions": [2, 2, 2], "color": "#abcdef"
        }]})
        self.assertIn('sphere(r=2.000000)', result)
        self.assertIn('color("#abcdef")', result)


if __name__ == "__main__":
    unittest.main()
