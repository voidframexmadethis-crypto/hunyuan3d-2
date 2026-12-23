import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from freecad_adapter import FREECAD_MACRO, generate_freecad_assembly


class FreeCADAdapterTests(unittest.TestCase):
    def test_macro_builds_parametric_solid_types_and_exports_step(self):
        self.assertIn("Part.makeBox", FREECAD_MACRO)
        self.assertIn("Part.makeCylinder", FREECAD_MACRO)
        self.assertIn("Part.makeSphere", FREECAD_MACRO)
        self.assertIn("Part.export", FREECAD_MACRO)

    def test_adapter_invokes_macro_and_returns_step(self):
        with tempfile.TemporaryDirectory() as folder:
            def fake_run(command, **kwargs):
                output_path = Path(kwargs["env"]["FOUNDRY_OUTPUT_PATH"])
                output_path.write_text("ISO-10303-21;", encoding="utf-8")
                return type("Completed", (), {"returncode": 0, "stderr": "", "stdout": ""})()
            with patch("freecad_adapter.subprocess.run", side_effect=fake_run) as run:
                output = generate_freecad_assembly({"objects": []}, "/usr/bin/freecadcmd", Path(folder))
            self.assertTrue(output.is_file())
            self.assertIn("FOUNDRY_SPEC_PATH", run.call_args.kwargs["env"])
            self.assertEqual(run.call_args.kwargs["timeout"], 180)


if __name__ == "__main__":
    unittest.main()
