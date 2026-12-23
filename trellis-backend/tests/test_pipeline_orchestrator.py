"""Tests for Foundry's honest AI Director planning contract."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "trellis-backend"))

from pipeline_orchestrator import build_pipeline_plan, classify_asset


class PipelineOrchestratorTests(unittest.TestCase):
    def test_classifies_game_asset_prompts(self):
        self.assertEqual(classify_asset("A realistic monster truck with giant tires"), "vehicle")
        self.assertEqual(classify_asset("A detailed medieval castle"), "environment")
        self.assertEqual(classify_asset("A friendly dragon character"), "character")

    def test_plan_marks_gpu_generation_blocked_without_live_model(self):
        plan = build_pipeline_plan(
            "A realistic red monster truck for my game",
            {"engines": []},
            ai_ready=False,
        )
        self.assertEqual(plan["asset_type"], "vehicle")
        self.assertEqual(plan["target"]["format"], "glb")
        self.assertFalse(plan["can_generate_ai_geometry_now"])
        stages = {stage["id"]: stage for stage in plan["stages"]}
        self.assertEqual(stages["ai_geometry"]["status"], "blocked")
        self.assertIsNone(plan["next_executable_route"])
        self.assertEqual(plan["execution_mode"], "plan_only")

    def test_plan_only_marks_blender_available_when_host_and_executable_are_detected(self):
        plan = build_pipeline_plan(
            "A game-ready wooden treasure chest",
            {"engines": [{
                "id": "blender",
                "status": "available",
                "detected_executable": "/usr/bin/blender",
            }]},
            ai_ready=True,
        )
        stages = {stage["id"]: stage for stage in plan["stages"]}
        self.assertEqual(stages["ai_geometry"]["status"], "ready")
        self.assertEqual(stages["blender_refine"]["status"], "available")
        self.assertEqual(stages["blender_refine"]["integration"], "mesh_finishing_adapter")
        self.assertTrue(plan["can_generate_game_asset_now"])
        self.assertEqual(plan["next_executable_route"], "/pipeline/generate/text")
        self.assertTrue(plan["can_generate_ai_geometry_now"])

    def test_rejects_unsupported_export_format(self):
        with self.assertRaises(ValueError):
            build_pipeline_plan("A detailed game character", {}, requested_format="blend")

    def test_text_generation_frontend_calls_director_before_trellis(self):
        source = (ROOT / "index.html").read_text()
        self.assertIn("apiBase+'/pipeline/plan'", source)
        self.assertIn("pipelinePlan.can_generate_game_asset_now", source)
        self.assertIn("/pipeline/generate/text", source)
        self.assertIn("pipelinePlan,createdAt", source)

    def test_blender_mesh_finisher_is_real_adapter(self):
        from blender_adapter import BLENDER_MESH_FINISH_SCRIPT
        self.assertIn("bpy.ops.import_scene.gltf", BLENDER_MESH_FINISH_SCRIPT)
        self.assertIn("DECIMATE", BLENDER_MESH_FINISH_SCRIPT)
        self.assertIn("normals_make_consistent", BLENDER_MESH_FINISH_SCRIPT)
        self.assertIn("export_scene.gltf", BLENDER_MESH_FINISH_SCRIPT)

    def test_gpu_api_exposes_combined_generation_and_finishing_route(self):
        source = (ROOT / "trellis-backend" / "app.py").read_text()
        self.assertIn('@app.post("/pipeline/generate/text")', source)
        self.assertIn("finish_generated_glb(", source)
        self.assertIn('"X-Foundry-Pipeline": "TRELLIS+Blender"', source)

    def test_blender_mesh_finisher_script_compiles(self):
        from blender_adapter import BLENDER_MESH_FINISH_SCRIPT
        compile(BLENDER_MESH_FINISH_SCRIPT, "<blender-mesh-finisher>", "exec")

    def test_rejects_short_prompt(self):
        with self.assertRaises(ValueError):
            build_pipeline_plan("hi", {})


if __name__ == "__main__":
    unittest.main()
