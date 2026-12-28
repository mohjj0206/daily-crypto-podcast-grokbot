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
    s["params"]["source_x"] = 64
    with pytest.raises(ValueError, match="source label"):
        E.validate_source_positions([s])


def test_trim_preserves_speech_margins():
    words = [{"t": 0.5, "dur": 0.3, "w": "幣"}, {"t": 1.2, "dur": 0.4, "w": "價"}]
    start, end = E.trim_bounds(words, 3.0)
    assert start == pytest.approx(0.42)
    assert end == pytest.approx(1.8)
