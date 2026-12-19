"""Phone-legible ASS subtitle generator with semantic color highlights & pop animation."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any


def format_ass_timestamp(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def style_subtitle_text(raw: str) -> str:
    """Convert semantic tags <r>, <g>, <c>, <y> into ASS highlight overrides."""
    txt = raw.replace("\n", r"\N")
    txt = re.sub(r"<r>(.*?)</r>", lambda m: r"{\c&H5252FF&\fscx108\fscy108}" + m.group(1) + r"{\c&HFFFFFF&\fscx100\fscy100}", txt)
    txt = re.sub(r"<g>(.*?)</g>", lambda m: r"{\c&H78F04B&\fscx108\fscy108}" + m.group(1) + r"{\c&HFFFFFF&\fscx100\fscy100}", txt)
    txt = re.sub(r"<c>(.*?)</c>", lambda m: r"{\c&HFFE838&\fscx108\fscy108}" + m.group(1) + r"{\c&HFFFFFF&\fscx100\fscy100}", txt)
    txt = re.sub(r"<y>(.*?)</y>", lambda m: r"{\c&H2CE0FF&\fscx108\fscy108}" + m.group(1) + r"{\c&HFFFFFF&\fscx100\fscy100}", txt)
    return txt


def write_ass_subtitles(
    out_path: str | Path,
    beats: list[dict[str, Any]],
    font_size: int = 64,
    margin_v: int = 46,
) -> Path:
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK TC,{font_size},&H00FFFFFF,&H0000FFFF,&H00080A12,&H90000000,-1,0,0,0,100,100,1.5,0,1,5.5,2.5,2,80,80,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for b in beats:
        if b.get("hide_sub"):
            continue
        start = float(b["start"])
        end = max(start + 0.25, float(b["end"]) - 0.02)
        styled = style_subtitle_text(b.get("sub", b["text"]))
        anim = r"{\fscx93\fscy93\t(0,85,\fscx100\fscy100)}"
        lines.append(f"Dialogue: 0,{format_ass_timestamp(start)},{format_ass_timestamp(end)},Default,,0,0,0,,{anim}{styled}\n")

    out = Path(out_path)
    out.write_text("".join(lines), encoding="utf-8")
    return out
