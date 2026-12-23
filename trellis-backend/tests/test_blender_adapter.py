import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from blender_adapter import BLENDER_JOB_SCRIPT, generate_primitive_assembly


class BlenderAdapterTests(unittest.TestCase):
    def test_script_uses_allowlisted_primitive_builders(self):
        for kind in ("cube", "uv_sphere", "cylinder", "cone", "torus"):
            self.assertIn(f'kind == "{kind}"', BLENDER_JOB_SCRIPT)
        self.assertIn("Unsupported primitive type", BLENDER_JOB_SCRIPT)
        self.assertIn('export_format="GLB"', BLENDER_JOB_SCRIPT)

    def test_job_invokes_background_blender_and_returns_glb(self):
        with tempfile.TemporaryDirectory() as folder:
            def fake_run(command, **kwargs):
                output_path = Path(command[command.index("--output") + 1])
                output_path.write_bytes(b"glTF")
                return type("Completed", (), {"returncode": 0, "stderr": "", "stdout": ""})()
            with patch("blender_adapter.subprocess.run", side_effect=fake_run) as run:
                output = generate_primitive_assembly({"objects": []}, "/usr/bin/blender", Path(folder))
            self.assertEqual(output.read_bytes(), b"glTF")
            command = run.call_args.args[0]
            self.assertIn("--background", command)
            self.assertIn("--factory-startup", command)
            self.assertEqual(run.call_args.kwargs["timeout"], 180)

    def test_job_rejects_failed_blender_process(self):
        with tempfile.TemporaryDirectory() as folder:
            failed = type("Completed", (), {"returncode": 1, "stderr": "failure", "stdout": ""})()
            with patch("blender_adapter.subprocess.run", return_value=failed):
                with self.assertRaisesRegex(RuntimeError, "Blender job failed"):
                    generate_primitive_assembly({"objects": []}, "/usr/bin/blender", Path(folder))


if __name__ == "__main__":
    unittest.main()
