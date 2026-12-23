"""Cross-adapter regression checks."""
import unittest
from blender_adapter import BLENDER_JOB_SCRIPT
from openscad_adapter import build_scad


class CrossAdapterTests(unittest.TestCase):
    def test_both_adapters_are_declared_without_raw_user_code(self):
        self.assertIn("bpy.ops.export_scene.gltf", BLENDER_JOB_SCRIPT)
        scad = build_scad({"objects": [{
            "type": "cube", "location": [0, 0, 0],
            "dimensions": [1, 1, 1], "color": "#abcdef"
        }]})
        self.assertIn('color("#abcdef")', scad)
        self.assertNotIn("exec(", scad)


if __name__ == "__main__":
    unittest.main()
