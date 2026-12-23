"""Regression tests for host engine discovery and routing."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from unittest.mock import patch
from engine_runtime import ENGINES, discover_engines, recommend_engine


class EngineRuntimeTests(unittest.TestCase):
    def test_registry_has_unique_ids(self):
        ids = [engine.id for engine in ENGINES]
        self.assertEqual(len(ids), len(set(ids)))

    def test_discovery_is_honest_when_nothing_is_installed(self):
        with patch("engine_runtime._resolve", return_value=None):
            result = discover_engines()
        self.assertEqual(result["discovery"], "host_executable_detection_only")
        self.assertTrue(all(item["status"] == "not_installed" for item in result["engines"]))

    def test_commercial_license_is_never_assumed(self):
        with patch("engine_runtime._resolve", return_value="/opt/mock/engine"):
            result = discover_engines()
        commercial = [item for item in result["engines"] if item["family"] == "commercial"]
        self.assertTrue(all(item["license_check"] == "not_verified" for item in commercial))

    def test_router_only_returns_detected_engines(self):
        with patch("engine_runtime._resolve", side_effect=lambda engine: "/usr/bin/blender" if engine.id == "blender" else None):
            result = recommend_engine(["modeling", "sculpting", "rendering"])
        self.assertEqual([item["engine_id"] for item in result], ["blender"])
        self.assertEqual(result[0]["coverage_count"], 3)


if __name__ == "__main__":
    unittest.main()
