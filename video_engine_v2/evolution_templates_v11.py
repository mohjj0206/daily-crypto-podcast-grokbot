#!/usr/bin/env python3
"""Cycle 11 (2026-12-27 midday), v2.11 opt-in Canvas templates.

Adds simultaneous real-footage/host staging, shared-driver scenario comparisons,
and claim-to-verdict kinetic typography. Only 以太喵 and 比特汪 may host.
Production builders and earlier template versions remain unchanged.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import sys
HERE = Path(__file__).resolve().parent
REPO = HERE.parent if (HERE.parent / "assets" / "ASSET_CATALOG.json").exists() else Path(
    os.environ.get("CRYPTO_REPO", "/workspace/daily-crypto-podcast-grokbot")
)
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from video_engine_v2 import evolution_templates_v10 as base

VERSION = "2.11"
FPS = 30
SCENES_HTML = HERE / "scenes_evolution_v11.html"
RENDERER = HERE / "render_evolution_v11.mjs"
FONT_BOLD = base.FONT_BOLD
resolve_media = base.resolve_media
sha256 = base.sha256
probe_duration = base.probe_duration
cue_time = base.cue_time
align_subtitles_to_word_boundaries = base.align_subtitles_to_word_boundaries
aligned_subtitle_dialogues = base.aligned_subtitle_dialogues

V11_HTML_SCENES = {
    "v2_live_host_stage": "Real footage and the speaking host in one continuously reframed shot",
    "v2_parallel_scenarios": "Parallel outcomes driven by one shared change on a common scale",
    "v2_claim_verdict": "Kinetic claim followed by a timed correction and optional threshold meter",
}
HTML_TEMPLATES = tuple(V11_HTML_SCENES) + tuple(base.HTML_TEMPLATES)
RETIRED_V11 = [
    "Separating every host explanation from the footage it explains",
    "Comparing outcomes on independently scaled charts",
    "Laomo analyst segments and legacy Laomo presenter mode",
    "Different display and spoken wording for burned subtitles",
    "A whoosh sound on every shot cut",
]
HOSTS = {"cat": "zh-TW-HsiaoChenNeural", "dog": "zh-TW-YunJheNeural"}
FORBIDDEN = re.compile(r"老莫|laomo|\bEP\s*\d+", re.I)


def _check_content(value: Any, sid: str) -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            if k in {"laomo", "preserve_laomo", "laomo_args"} and v:
                raise ValueError(f"{sid}: Laomo has been removed")
            _check_content(v, sid)
    elif isinstance(value, (list, tuple)):
        for v in value:
            _check_content(v, sid)
    elif isinstance(value, str) and FORBIDDEN.search(value):
        raise ValueError(f"{sid}: forbidden presenter or episode number: {value}")


def validate_shots(shots: list[dict[str, Any]], beats: list[dict[str, Any]] | None = None) -> None:
    seen: dict[str, str] = {}
    for sh in shots:
        sid = sh["id"]
        _check_content(sh, sid)
        if sh.get("scene") not in HTML_TEMPLATES:
            raise ValueError(f"{sid}: unavailable or retired scene {sh.get('scene')}")
        speaker = sh.get("speaker")
        if speaker not in HOSTS:
            raise ValueError(f"{sid}: only cat and dog may host")
        p = sh.get("params", {})
        if p.get("speaker", speaker) != speaker:
            raise ValueError(f"{sid}: visual speaker mismatch")
        dur = float(sh.get("dur", 0))
        if not (4.0 - 1e-6 <= dur <= 6.0 + 1e-6):
            raise ValueError(f"{sid}: duration {dur:.3f}s outside 4–6s")
        media = sh.get("media") or p.get("photo_path")
        if sh["scene"] in {"v2_live_host_stage", "v2_presenter_canvas", "v2_tracked_callout"} and not media:
            raise ValueError(f"{sid}: scene requires media")
        if sh["scene"] == "v2_live_host_stage" and not sh.get("host"):
            raise ValueError(f"{sid}: live host stage requires a host clip")
        for m in (media, sh.get("host")):
            if not m:
                continue
            path = resolve_media(m)
            if not path.exists():
                raise FileNotFoundError(path)
            digest = sha256(path)
            if digest in seen:
                raise ValueError(f"Duplicate media in {seen[digest]} and {sid}: {m}")
            seen[digest] = sid
        if sh["scene"] == "v2_parallel_scenarios":
            ss = p.get("scenarios", [])
            if not 2 <= len(ss) <= 3:
                raise ValueError(f"{sid}: provide two or three scenarios")
            vals = [float(s[k]) for s in ss for k in ("from", "to")]
            scale = float(p.get("scale_max") or max(vals))
            if min(vals) < 0 or scale <= 0 or max(vals) > scale:
                raise ValueError(f"{sid}: scenario values outside common scale")
        if sh["scene"] == "v2_claim_verdict":
            if not p.get("claim") or not p.get("verdict"):
                raise ValueError(f"{sid}: claim and verdict are required")
            if not 0 <= float(p.get("verdict_at", 1.8)) < dur:
                raise ValueError(f"{sid}: verdict outside shot")
        for b in beats or []:
            if b["shot"] == sid:
                _check_content(b, sid)
                if b["speaker"] != speaker:
                    raise ValueError(f"{sid}: speaker mismatch")
                if b.get("sub", b["text"]) != b["text"]:
                    raise ValueError(f"{sid}: subtitle must match narration verbatim")


def _extract(src_path: str | Path, dest: Path, dur: float, offset: float = 0,
             size: tuple[int, int] = (1920, 1080)) -> dict[str, Any]:
    src = resolve_media(src_path)
    count = max(1, round(dur * FPS))
    available = probe_duration(src) - offset
    if available + .002 < count / FPS:
        raise ValueError(f"{src}: {available:.3f}s available, {count/FPS:.3f}s needed; looping is forbidden")
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob("*.jpg"):
        old.unlink()
    w, h = size
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-ss", str(offset), "-i", str(src),
        "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=30",
        "-frames:v", str(count), "-q:v", "3", str(dest / "%05d.jpg")
    ], check=True)
    actual = len(list(dest.glob("*.jpg")))
    if actual < count:
        raise ValueError(f"{src}: decoded {actual}/{count} frames")
    return {"dir": str(dest.resolve()), "count": actual}


def prepare_media(sh: dict[str, Any], work: Path) -> dict[str, Any]:
    p = dict(sh.get("params") or {})
    p["shot_dur"] = float(sh["dur"])
    p["speaker"] = sh.get("speaker", p.get("speaker"))
    media = sh.get("media")
    if media:
        src = resolve_media(media)
        if src.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
            p["photo_url"] = src.resolve().as_uri()
        else:
            p["media_frames"] = _extract(src, work / f"frames_{sh['id']}", sh["dur"], float(sh.get("offset", 0)))
    elif p.get("photo_path"):
        p["photo_url"] = resolve_media(p["photo_path"]).resolve().as_uri()
    if sh.get("host"):
        p["host_frames"] = _extract(sh["host"], work / f"host_{sh['id']}", sh["dur"],
                                    float(sh.get("host_offset", 0)), (1280, 720))
        p["has_host"] = True
    return p


def render_html_templates(jobs: list[dict[str, Any]], work_dir: Path | None = None,
                          timeline: dict[str, Any] | None = None, workers: int = 4) -> list[Path]:
    wd = Path(work_dir) if work_dir else Path(tempfile.mkdtemp(prefix="evo_v11_"))
    wd.mkdir(parents=True, exist_ok=True)
    tp = wd / "evolution_v11_timeline.json"
    tp.write_text(json.dumps(timeline or {"fps": FPS}, ensure_ascii=False), encoding="utf-8")
    manifest = []
    for j in jobs:
        if j["scene"] not in HTML_TEMPLATES:
            raise ValueError(f"Unknown evolution template scene: {j['scene']}")
        manifest.append({"id": j.get("id", j["scene"]), "scene": j["scene"],
                         "start": float(j.get("start", 0)), "dur": float(j["dur"]),
                         "params": dict(j.get("params") or {}), "out": str(Path(j["out"]).resolve())})

    def run(item):
        i, job = item
        mp = wd / f"evolution_v11_job_{i}.json"
        mp.write_text(json.dumps([job], ensure_ascii=False), encoding="utf-8")
        subprocess.run(["node", str(RENDERER), str(mp), str(tp), str(REPO / "assets/vtuber_v2")], check=True)
        return Path(job["out"])

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        return list(ex.map(run, enumerate(manifest)))


def split_subtitle_chunks(text: str, max_chars: int = 16) -> list[str]:
    """Preserve every spoken character; omit only terminal clause punctuation."""
    return base.split_subtitle_chunks(text, max_chars=max_chars)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    render_html_templates([{
        "id": "compare", "scene": "v2_parallel_scenarios", "dur": 4.5,
        "params": {"headline": "同樣下跌，結果不同", "opening": True, "change_at": .6,
                   "scenarios": [
                       {"label": "現貨", "from": 1000, "to": 900, "color": "#38bdf8"},
                       {"label": "十倍槓桿", "from": 1000, "to": 0, "color": "#fb7185"}]},
        "out": args.out_dir / "compare.mp4"
    }], work_dir=args.out_dir)
