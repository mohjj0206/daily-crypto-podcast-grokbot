#!/usr/bin/env python3
"""Burn 100% verbatim subtitles onto companion 9:16 Shorts."""
import json, sys
from pathlib import Path

sys.path.insert(0, "/workspace/anti_scam_ep02")
from engine_parts import OUT, WORK, ROOT, run, dur_of, lufs_of
from burn_main import build

SCRIPT = json.loads((ROOT / "script.json").read_text())
TL = json.loads((WORK / "shorts_timeline.json").read_text())
placements = {k: tuple(v) for k, v in TL["placements"].items()}

ass = OUT / "shorts.ass"
cues = build(SCRIPT["shorts_beats"], placements, ass, vertical=True, max_units=13.5)
src = OUT / "shorts_nosub.mp4"
final = OUT / "shorts.mp4"
esc = str(ass).replace(":", r"\:")
run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
     "-vf", f"ass='{esc}',format=yuv420p",
     "-r", "30", "-fps_mode", "cfr",
     "-c:v", "libx264", "-preset", "medium", "-crf", "20",
     "-c:a", "copy", "-movflags", "+faststart", str(final)])
print("shorts cues:", len(cues), "dur:", round(dur_of(final), 2), "s, size MiB:", round(final.stat().st_size / 1048576, 2), "LUFS:", lufs_of(final))
