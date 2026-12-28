import copy
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from video_engine_v2 import evolution_templates_v14 as E

PLAN = Path(__file__).resolve().parents[1] / "docs/evolution/CYCLE14_20261228_PLAN.json"


class V14GuardTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(PLAN.read_text())

    def line(self, lid):
        return next(l for l in self.plan["lines"] if l["id"] == lid)

    def test_current_plan_is_valid(self):
        self.assertEqual(E.validate(self.plan, check_layout=False)["duration"], 40.5)

    def test_mislabeled_speaker_is_rejected(self):
        ln = self.line("s3")
        src = E.v13.resolve_media("assets/vtuber_speaker_bound_clips/dual_dog_talks_explain.mp4")
        with tempfile.TemporaryDirectory() as td:
            clip = str(Path(td) / "renamed_cat.mp4")
            Path(clip).write_bytes(src.read_bytes())
            ln["host"]["clip"] = clip
            self.plan["host_audits"][clip] = dict(
                sha256=E.v13.sha256(Path(clip)), speaker="cat", framing="dual",
                emotions=[ln["emotion"]], verified_visually=True,
                listener="dog", listener_state="calm_listening")
            with self.assertRaisesRegex(ValueError, "verified clip speaker"):
                E.validate(self.plan, check_layout=False)

    def test_waving_clip_is_rejected_even_when_renamed(self):
        ln = self.line("s9")
        src = E.v13.resolve_media("assets/vtuber_speaker_bound_clips/dog_solo_warn.mp4")
        with tempfile.TemporaryDirectory() as td:
            alias = Path(td) / "renamed.mp4"
            alias.write_bytes(src.read_bytes())
            test = copy.deepcopy(ln)
            test["host"].update(clip=str(alias), framing="solo")
            with self.assertRaisesRegex(ValueError, "waving"):
                E.check_independent_host(test, alias)

    def test_subtitle_speaker_mismatch_is_rejected(self):
        q = self.plan["subtitles"][0]
        q["speaker"] = "cat" if q["speaker"] == "dog" else "dog"
        with self.assertRaisesRegex(ValueError, "Subtitle speaker"):
            E.validate(self.plan, check_layout=False)

    def test_black_frame_detection(self):
        self.assertTrue(E.is_black_frame(Image.new("RGB", (1920, 1080), (0, 0, 0))))
        self.assertFalse(E.is_black_frame(Image.new("RGB", (1920, 1080), (40, 50, 60))))

    def test_transitions_between_visible_frames_remain_visible(self):
        a = Image.new("RGBA", (E.W, E.H), (80, 100, 120, 255))
        b = Image.new("RGBA", (E.W, E.H), (160, 140, 100, 255))
        for kind in ("cut", "wipe", "dissolve"):
            for i in range(6):
                self.assertFalse(E.is_black_frame(E.transition_frame(a, b, (i + 1) / 7, kind)))


if __name__ == "__main__":
    unittest.main()
