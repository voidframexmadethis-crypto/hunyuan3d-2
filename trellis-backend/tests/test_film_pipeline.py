import tempfile
import unittest
from pathlib import Path
from film_pipeline import create_film_manifest, read_film_manifest


class FilmPipelineTests(unittest.TestCase):
    def test_creates_contiguous_shot_frames_and_resumable_chunks(self):
        with tempfile.TemporaryDirectory() as folder:
            manifest = create_film_manifest({
                "title": "The Foundry Test",
                "fps": 24,
                "scenes": [{"title": "Opening", "shots": [
                    {"description": "Wide establishing shot", "duration_seconds": 2},
                    {"description": "Close-up", "duration_seconds": 1, "quality": "final"}
                ]}]
            }, Path(folder))
            shots = manifest["scenes"][0]["shots"]
            self.assertEqual((shots[0]["start_frame"], shots[0]["end_frame"]), (1, 48))
            self.assertEqual((shots[1]["start_frame"], shots[1]["end_frame"]), (49, 72))
            self.assertEqual(manifest["total_frames"], 72)
            self.assertEqual(manifest["render_queue"]["total_chunks"], 3)
            self.assertEqual(read_film_manifest(manifest["project_id"], Path(folder))["title"],
                             "The Foundry Test")

    def test_rejects_invalid_fps_and_runtime_over_three_hours(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                create_film_manifest({"title": "Bad", "fps": 23,
                    "scenes": [{"shots": [{"description": "shot", "duration_seconds": 1}]}]},
                    Path(folder))
            with self.assertRaises(ValueError):
                create_film_manifest({"title": "Too long", "fps": 24,
                    "scenes": [{"shots": [{"description": "long", "duration_seconds": 1800}
                                             for _ in range(7)]}]}, Path(folder))

    def test_rejects_empty_shot_descriptions_and_unsafe_ids(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                create_film_manifest({"title": "Bad", "scenes": [{"shots": [
                    {"description": "", "duration_seconds": 1}]}]}, Path(folder))
            with self.assertRaises(ValueError):
                read_film_manifest("../outside", Path(folder))


if __name__ == "__main__":
    unittest.main()
