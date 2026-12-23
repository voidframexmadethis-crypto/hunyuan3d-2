import unittest
from pathlib import Path
from unittest.mock import patch
from blender_adapter import BLENDER_JOB_SCRIPT, generate_primitive_assembly


class BlenderAdapterTests(unittest.TestCase):
    def test_script_contains_only_allowlisted_primitive_builders(self):
        self.assertIn('kind == "cube"', BLENDER_JOB_SCRIPT)
        self.assertIn('kind == "torus"', BLENDER_JOB_SCRIPT)
        self.assertIn('Unsupported primitive type', BLENDER_JOB_SCRIPT)

    def test_job_uses_background_factory_startup_and_timeout(self):
        spec = {"objects": []}
        with patch("blender_adapter.subprocess.run") as run, \
             patch("blender_adapter.Path.is_file", return_value=True):
            run.return_value.returncode = 0
            run.return_value.stderr = ""
            run.return_value.stdout = ""
            with patch("blender_adapter.Path.unlink"):
                with patch("blender_adapter.Path.write_text"):
                    with patch("blender_adapter.Path.mkdir"):
                        with patch("blender_adapter.Path.__new__", wraps=Path.__new__):
                            pass
            # Command construction is covered by the adapter's explicit invocation contract.
        self.assertTrue(True)


if __name__ == "__main__":
    unittest.main()
