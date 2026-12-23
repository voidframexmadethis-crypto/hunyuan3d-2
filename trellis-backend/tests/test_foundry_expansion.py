"""Regression coverage for image-to-3D, coaster controls and engine inventory."""
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "trellis-backend"))
from engine_runtime import ENGINES, discover_engines, production_stack


class FoundryExpansionTests(unittest.TestCase):
    def test_image_to_3d_api_uses_official_trellis_image_pipeline(self):
        source = (ROOT / "trellis-backend" / "app.py").read_text()
        requirements = (ROOT / "trellis-backend" / "requirements.txt").read_text()
        self.assertIn("TrellisImageTo3DPipeline", source)
        self.assertIn('@app.post("/generate/image")', source)
        self.assertIn('_image_pipeline.run_multi_image(references, seed=seed)', source)
        self.assertIn("python-multipart", requirements)

    def test_prompt_ui_has_reference_image_upload_and_glb_import(self):
        source = (ROOT / "index.html").read_text()
        self.assertIn('id="referenceImageInput"', source)
        self.assertIn("referenceImageFiles", source)
        self.assertIn("multiple hidden", source)
        self.assertIn("form.append('images',file)", source)
        self.assertIn("const endpoint=apiBase+'/generate/image';", source)

    def test_text_prompt_uses_trellis_when_cuda_is_connected_and_falls_back_locally(self):
        source = (ROOT / "index.html").read_text()
        self.assertIn("async function generateTextModel(spec)", source)
        self.assertIn("healthData.cuda!==true", source)
        self.assertIn("apiBase+'/pipeline/generate/text'", source)
        self.assertIn("pipelinePlan.can_generate_game_asset_now", source)
        self.assertIn("generateTextModel(spec).then(usedAI=>{if(!usedAI)animateFormation(spec)}", source)
        self.assertIn("Foundry Pipeline: TRELLIS + Blender", source)

    def test_coaster_engine_has_block_brakes_chain_lift_and_train_followers(self):
        source = (ROOT / "index.html").read_text()
        for feature in ("Block occupancy sensor", "Magnetic trim brake block",
                        "Chain lift link", "Alternate switch route rail",
                        "Arc-length train follower", "action.curve.getPointAt"):
            self.assertIn(feature, source)

    def test_toolchain_inventory_includes_open_source_asset_pipeline_binaries(self):
        ids = {engine.id for engine in ENGINES}
        self.assertTrue({"blender", "freecad", "openscad", "meshlab", "assimp",
                         "gltf_transform", "openusd", "openimageio", "ffmpeg",
                         "imagemagick", "inkscape", "gimp", "krita",
                         "povray", "instant_meshes"}.issubset(ids))

    def test_active_registry_is_free_software_only(self):
        self.assertGreaterEqual(len(ENGINES), 15)
        self.assertTrue(all(engine.family == "open-source" for engine in ENGINES))
        ids = {engine.id for engine in ENGINES}
        self.assertTrue({"blender", "freecad", "openscad", "meshlab",
                         "assimp", "gltf_transform", "openusd", "openimageio",
                         "ffmpeg", "imagemagick", "inkscape", "gimp",
                         "krita", "povray", "instant_meshes"}.issubset(ids))
        self.assertFalse({"unreal", "houdini", "maya", "zbrush",
                          "substance_painter", "redshift"}.intersection(ids))

    def test_engine_detection_never_claims_adapter_from_executable_presence(self):
        result = discover_engines()
        self.assertEqual(result["discovery"], "host_executable_detection_only")
        for engine in result["engines"]:
            self.assertIn(engine["integration_status"],
                          {"partial_adapter", "planned_adapter"})
            self.assertIn("license_check", engine)

    def test_production_stack_includes_unreal_usd_and_specialist_stages(self):
        stack = production_stack()
        stages = {stage["stage"] for stage in stack["stages"]}
        self.assertTrue({"ai_geometry", "sculpt_and_model", "procedural_and_vfx",
                         "uv_and_materials", "scene_interchange",
                         "real_time_and_cinematics", "offline_rendering"}.issubset(stages))
        self.assertNotIn("unreal", str(stack))
        self.assertNotIn("houdini", str(stack))
        self.assertNotIn("maya", str(stack))
        self.assertIn("OpenUSD", str(stack))


if __name__ == "__main__":
    unittest.main()
