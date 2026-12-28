import copy
import json
from pathlib import Path

import pytest

from video_engine_v2 import evolution_templates_v13 as E

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def shots():
    return json.loads((ROOT / "video_engine_v2/evolution_v13_sample_timeline.json").read_text())["shots"]


def test_saved_timeline_is_valid(shots):
    E.validate_shots(shots)
    E.validate_source_positions(shots)


def test_rejects_duplicate_media(shots):
    shots[1]["media"] = shots[0]["media"]
    with pytest.raises(ValueError, match="Duplicate media"):
        E.validate_shots(shots)


def test_rejects_wrong_voice(shots):
    shots[0]["beats"][0]["voice"] = "zh-CN-XiaoxiaoNeural"
    with pytest.raises(ValueError, match="incorrect voice"):
        E.validate_shots(shots)


def test_rejects_missing_numeric_source(shots):
    shots[1]["params"].pop("source")
    with pytest.raises(ValueError, match="numeric overlay"):
        E.validate_shots(shots)


def test_rejects_internal_cut(shots):
    shots[0]["selection"]["cuts"] = [1.0]
    with pytest.raises(ValueError, match="internal cut"):
        E.validate_shots(shots)


def test_rejects_source_overlapping_host(shots):
    s = copy.deepcopy(shots[1])
    # Manual layout without subject boxes must still reject overlap.
    s["params"].pop("subject_boxes", None)
    s["host_side"] = "left"
    s["params"]["source_x"] = 64
    with pytest.raises(ValueError, match="source label"):
        E.validate_source_positions([s])


def test_trim_preserves_speech_margins():
    words = [{"t": 0.5, "dur": 0.3, "w": "幣"}, {"t": 1.2, "dur": 0.4, "w": "價"}]
    start, end = E.trim_bounds(words, 3.0)
    assert start == pytest.approx(0.42)
    assert end == pytest.approx(1.8)


@pytest.mark.parametrize("key,value", [
    ("zoompan", "zoom+0.001"),
    ("ken_burns", True),
    ("zoom", 1.08),
    ("pan", [10, 0]),
])
def test_rejects_static_photo_motion(shots, key, value):
    s = next(x for x in shots if E.is_photo(x.get("media", "")))
    s["params"][key] = value
    with pytest.raises(ValueError, match="static photo motion"):
        E.validate_shots(shots)


def test_photo_reader_returns_identical_frames(shots):
    s = next(x for x in shots if E.is_photo(x.get("media", "")))
    reader = E.FrameReader(s["media"], s["dur"], size=(192, 108))
    try:
        first = reader.read().tobytes()
        for _ in range(5):
            assert reader.read().tobytes() == first
    finally:
        reader.close()


def test_rejects_same_source_in_different_encoding(shots):
    shots[7]["media_source"] = shots[4]["media_source"]
    with pytest.raises(ValueError, match="Duplicate media source"):
        E.validate_shots(shots)


def test_overlay_moves_away_from_subject(shots):
    s = copy.deepcopy(shots[1])
    s["params"]["text_region"].update(x=850, y=100)
    resolved = E.resolve_subject_layout(s)
    p = resolved["params"]
    subjects = E._subject_boxes(resolved)
    for el in p["elements"]:
        bb = E._element_box(el, p["text_region"], s["dur"])
        assert bb is not None
        assert not any(E._intersects(bb, subject) for subject in subjects)
    assert p["text_region"]["x"] != 850
    assert s["params"]["text_region"]["x"] == 850


def test_duo_requires_live_background(shots):
    s = next(x for x in shots if x["scene"] == "v13_duo")
    s.pop("media")
    with pytest.raises(ValueError, match="live-action background"):
        E.validate_shots(shots)
