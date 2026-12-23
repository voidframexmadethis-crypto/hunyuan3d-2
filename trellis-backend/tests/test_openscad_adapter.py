import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from openscad_adapter import build_scad, generate_scad_assembly


class OpenScadAdapterTests(unittest.TestCase):
    def setUp(self):
        self.spec = {"objects": [
            {"type": "cube", "location": [0, 0, 0], "dimensions": [2, 3, 4], "color": "#ff0000"},
            {"type": "sphere", "location": [2, 0, 0], "dimensions": [1, 1, 1], "color": "#00ff00"},
            {"type": "cylinder", "location": [4, 0, 0], "dimensions": [1, 3, 1], "color": "#0000ff"},
        ]}

    def test_script_is_structured_and_contains_all_primitive_types(self):
        script = build_scad(self.spec)
        self.assertIn("cube([2.000000, 3.000000, 4.000000]", script)
        self.assertIn("sphere(r=1.000000)", script)
        self.assertIn("cylinder(h=3.000000, r=1.000000", script)

    def test_cli_adapter_exports_stl(self):
        with tempfile.TemporaryDirectory() as folder:
            def fake_run(command, **kwargs):
                Path(command[2]).write_bytes(b"solid foundry")
                return type("Completed", (), {"returncode": 0, "stderr": "", "stdout": ""})()
            with patch("openscad_adapter.subprocess.run", side_effect=fake_run) as run:
                output = generate_scad_assembly(self.spec, "/usr/bin/openscad", Path(folder))
            self.assertTrue(output.is_file())
            self.assertEqual(run.call_args.kwargs["timeout"], 120)

    def test_rejects_unknown_primitive(self):
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            build_scad({"objects": [{"type": "script injection", "location": [0, 0, 0], "dimensions": [1, 1, 1], "color": "#ffffff"}]})


if __name__ == "__main__":
    unittest.main()
