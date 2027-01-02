import copy
import json
import tempfile
import unittest
from pathlib import Path

from video_engine_v2 import evolution_templates_v15 as E

ROOT = Path(__file__).resolve().parents[1]


class Cycle15Tests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((ROOT / "docs/evolution/CYCLE15_20270102_PLAN.json").read_text())

    def compiled(self):
        return E.compile_plan(self.plan)

    def test_sample_and_formal_share_layout(self):
        a = E.validate(E.compile_plan(E.select_mode(self.plan, "sample")))
        b = E.validate(E.compile_plan(E.select_mode(self.plan, "formal")))
        self.assertEqual(a["layout_evidence"], b["layout_evidence"])
        for s in a["layout_evidence"]["scenes"]:
            self.assertEqual(s["material_rect"], [0, 0, 1920, 1080])
            for x, y, w, h in s["card_rects"]:
                self.assertLessEqual(w * h, .25 * 1920 * 1080)
                self.assertLessEqual(y + h, E.SAFE_BOTTOM)
            x, y, w, h = s["host_rect"]
            self.assertLessEqual(w * h, .20 * 1920 * 1080)
            self.assertLessEqual(y + h, E.SAFE_BOTTOM)

    def test_graphics_do_not_precede_spoken_cues(self):
        p = self.compiled()
        lines = {l["id"]: l for l in p["lines"]}
        for panel in p["panels"]:
            for row in panel["rows"]:
                if "cue" in row:
                    ln = lines[row["line"]]
                    spoken = ln["start"] + E.v14.cue(ln, row["cue"], row.get("occurrence", 0))
                    self.assertGreaterEqual(row["at"] + 1e-6, spoken)

    def test_relocated_panel_is_validated(self):
        p = self.compiled()
        p["shots"][9]["panel_boxes"] = {"p07": [400, 300, 1700, 700]}
        with self.assertRaisesRegex(ValueError, "center|subject|exceeds 25%"):
            E.validate(p)

    def test_subtitle_zone_is_rejected(self):
        p = self.compiled()
        p["panels"][0]["box"] = [40, 650, 1000, 960]
        with self.assertRaisesRegex(ValueError, "safe area"):
            E.validate(p)

    def test_wrong_arithmetic_is_rejected(self):
        p = self.compiled()
        panel = next(q for q in p["panels"] if q["id"] == "p04")
        panel["rows"][1]["value"] = "11 枚"
        with self.assertRaisesRegex(ValueError, "displayed value"):
            E.check_calculations(panel)

    def test_host_chaining_is_rejected(self):
        p = self.compiled()
        p["lines"][0]["host_chain"] = ["other"]
        with self.assertRaises(ValueError):
            E.validate(p)

    def test_timeline_exports_separate_tracks(self):
        p = self.compiled()
        with tempfile.TemporaryDirectory() as d:
            out = E.export_timeline(p, Path(d) / "timeline.otio")
            data = json.loads(out.read_text())
        tracks = data["tracks"]["children"]
        self.assertEqual([t["name"] for t in tracks[:2]], ["Footage", "Hosts"])
        for track in tracks:
            total = sum(c["source_range"]["duration"]["value"] for c in track["children"])
            self.assertEqual(total, round(p["total_dur"] * E.FPS))


if __name__ == "__main__":
    unittest.main()
