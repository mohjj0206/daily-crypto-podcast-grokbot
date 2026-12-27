#!/usr/bin/env python3
"""Cycle 10 (2026-12-27 morning), v2.10 opt-in Canvas templates.
Candidate pending videoReview. Does not change production builders.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO = HERE.parent if (HERE.parent / "assets" / "ASSET_CATALOG.json").exists() else Path(
    os.environ.get("CRYPTO_REPO", "/workspace/daily-crypto-podcast-grokbot")
)
import sys
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from video_engine_v2.evolution_templates_v9 import (
    DEFAULT_LAOMO_CLIP, FONT_BOLD, LAOMO_EXPLAIN_CLIP, LAOMO_VOICE_V8,
    render_laomo_desk_v8, HTML_TEMPLATES as V9_TEMPLATES,
)

from video_engine_v2 import evolution_templates_v8 as _v8
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
_ease_out_cubic = _v8._ease_out_cubic
_ease_out_quart = _v8._ease_out_quart
_perspective_coeffs = _v8._perspective_coeffs

SCENES_HTML = HERE / "scenes_evolution_v10.html"
RENDERER = HERE / "render_evolution_v10.mjs"
LAOMO_VOICE_V10 = LAOMO_VOICE_V8

FPS = 30

V10_HTML_SCENES = {
    "v2_tracked_callout": "Footage with camera-anchored callouts and a smooth internal reframe",
    "v2_analogy_morph": "Everyday analogy continuously morphs into the on-chain mechanism",
    "v2_conserved_split": "Proportional value-conserving flow or equation synchronized to narration",
    "v2_presenter_canvas": "Forward-only presenter video composited in HTML5 Canvas",
}
RETIRED_V10 = [
    "Mandatory 2.5–3.2s hard cuts: use 4–6s shots with internal motion",
    "PIL-composited Ken Burns B-roll and static presenter headers: use Canvas compositing",
    "Looping VTuber clips: reject shots longer than their source",
    "Silent fallback to studio banter for unknown scene names",
]
DEPRECATED_SCENES = {"v2_headline_zoom", "v2_etf_tugofwar", "v2_dual_contradiction", "v2_flow_chain"}
HTML_TEMPLATES = tuple(V10_HTML_SCENES) + tuple(x for x in V9_TEMPLATES if x not in DEPRECATED_SCENES)


def resolve_media(p: str | Path) -> Path:
    p = Path(p)
    return p if p.is_absolute() else REPO / p


def sha256(p: str | Path) -> str:
    h = hashlib.sha256()
    with open(resolve_media(p), "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_duration(p: str | Path) -> float:
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(resolve_media(p))
    ], text=True).strip())


def cue_time(words: list[dict[str, Any]], keyword: str, default: float | None = None) -> float:
    """Find a keyword across tokenized WordBoundary data; return its first token time."""
    joined = ""
    starts = []
    for w in words:
        starts.append((len(joined), float(w["t"])))
        joined += str(w["w"])
    idx = joined.find(keyword)
    if idx < 0:
        if default is not None:
            return default
        raise ValueError(f"Keyword not found in narration: {keyword}")
    result = 0.0
    for pos, t in starts:
        if pos > idx:
            break
        result = t
    return result


def validate_shots(shots: list[dict[str, Any]], beats: list[dict[str, Any]] | None = None) -> None:
    seen: dict[str, str] = {}
    for sh in shots:
        sid = sh["id"]
        if sh.get("scene") not in HTML_TEMPLATES:
            raise ValueError(f"{sid}: unavailable or retired scene {sh.get('scene')}")
        media = sh.get("media") or sh.get("params", {}).get("photo_path")
        if media:
            path = resolve_media(media)
            if not path.exists():
                raise FileNotFoundError(path)
            digest = sha256(path)
            if digest in seen:
                raise ValueError(f"Duplicate media in {seen[digest]} and {sid}: {media}")
            seen[digest] = sid
        dur = sh.get("dur")
        if dur is not None and not (4.0 - 1e-6 <= float(dur) <= 6.0 + 1e-6):
            raise ValueError(f"{sid}: duration {dur:.3f}s outside 4–6s")
        for b in beats or []:
            if b["shot"] == sid and sh.get("speaker") and b["speaker"] != sh["speaker"]:
                raise ValueError(f"{sid}: speaker mismatch")
        p = sh.get("params", {})
        if sh.get("scene") == "v2_conserved_split" and p.get("mode", "flow") == "flow":
            total = sum(float(o["amount"]) for o in p.get("outputs", []))
            if abs(total - float(p["input"])) > 1e-9:
                raise ValueError(f"{sid}: split does not conserve value ({total} != {p['input']})")


def prepare_media(sh: dict[str, Any], work: Path) -> dict[str, Any]:
    """Extract forward-only frames. Never loop or reverse a source clip."""
    p = dict(sh.get("params") or {})
    dur = float(sh["dur"])
    p["shot_dur"] = dur
    media = sh.get("media")
    if not media:
        if p.get("photo_path"):
            p["photo_url"] = resolve_media(p["photo_path"]).resolve().as_uri()
        return p
    src = resolve_media(media)
    count = max(1, round(dur * FPS))
    if src.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
        p["photo_url"] = src.resolve().as_uri()
        return p
    if sh.get("laomo"):
        if probe_duration(src) + .001 < count / FPS:
            raise ValueError(f"{sh['id']}: Laomo source too short")
        dest = work / f"{sh['id']}_laomo.mp4"
        render_laomo_desk_v10(src, dest, count / FPS, **sh.get("laomo_args", {}))
        src = dest
    offset = float(sh.get("offset", 0))
    available = probe_duration(src) - offset
    if available + .002 < count / FPS:
        raise ValueError(f"{sh['id']}: source has {available:.3f}s, needs {count/FPS:.3f}s; looping is forbidden")
    fd = work / f"frames_{sh['id']}"
    fd.mkdir(parents=True, exist_ok=True)
    for old in fd.glob("*.jpg"):
        old.unlink()
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-ss", str(offset), "-i", str(src),
        "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30",
        "-frames:v", str(count), "-q:v", "3", str(fd / "%05d.jpg")
    ], check=True)
    actual = len(list(fd.glob("*.jpg")))
    if actual < count:
        # Permit only a single rounding frame at the end; never hide a longer shortage.
        if count - actual <= 1 and actual > 0:
            raise ValueError(f"{sh['id']}: decoded {actual}/{count} frames; shorten shot by one frame")
        raise ValueError(f"{sh['id']}: decoded {actual}/{count} frames")
    p["media_frames"] = {"dir": str(fd.resolve()), "count": actual}
    return p


def render_html_templates(jobs: list[dict[str, Any]], work_dir: Path | None = None,
                          timeline: dict[str, Any] | None = None, workers: int = 3) -> list[Path]:
    wd = Path(work_dir) if work_dir else Path(tempfile.mkdtemp(prefix="evo_v10_"))
    wd.mkdir(parents=True, exist_ok=True)
    manifest = []
    for j in jobs:
        if j["scene"] not in HTML_TEMPLATES:
            raise ValueError(f"Unknown evolution template scene: {j['scene']}")
        params = dict(j.get("params") or {})
        params.setdefault("shot_dur", float(j["dur"]))
        if params.get("photo_path") and not params.get("photo_url"):
            params["photo_url"] = resolve_media(params["photo_path"]).resolve().as_uri()
        manifest.append({"id": j.get("id", j["scene"]), "scene": j["scene"],
                         "start": float(j.get("start", 0)), "dur": float(j["dur"]),
                         "params": params, "out": str(Path(j["out"]).resolve())})
    tp = wd / "evolution_v10_timeline.json"
    tp.write_text(json.dumps(timeline or {"fps": FPS}, ensure_ascii=False), encoding="utf-8")
    (wd / "evolution_v10_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    def run(item):
        i, job = item
        mp = wd / f"evolution_v10_job_{i}.json"
        mp.write_text(json.dumps([job], ensure_ascii=False), encoding="utf-8")
        subprocess.run(["node", str(RENDERER), str(mp), str(tp), str(REPO / "assets/vtuber_v2")], check=True)
        return Path(job["out"])

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        return list(ex.map(run, enumerate(manifest)))


def render_laomo_desk_v10(
    src_clip: Path,
    out_mp4: Path,
    dur: float,
    kicker: str = "老莫分析 // ON-CHAIN DESK",
    headline: str = "流動性暗門 × 交易所外流追蹤",
    tv_kpi_val: float = 3800.0,
    tv_kpi_prefix: str = "+$",
    tv_kpi_unit: str = "億",
    tv_caption: str = "銀行體系準備金與短期流動性回補",
    tv_bullet1: str = "現貨 ETF 與巨鯨同步把籌碼提進冷錢包",
    tv_bullet2: str = "交易所可售比特幣餘額再創六年新低",
    tv_header: str = "LIQUIDITY DESK // 美元流動性與鏈上籌碼",
    tv_live_tag: str = "ON-CHAIN LIVE",
) -> Path:
    """Cycle 8 v2.8: TV KPI locked to the final value from the first visible frame (no roll-up from 0).
    Cycle 5/6 Millimeter-calibrated perspective-warped TV desk over native 30fps
    point-screen-grey.mp4. Pass 2: measured inner-bezel corners, recessed edge shadow, glass sheen, zero spill."""
    W, H, FPS_OUT = 1920, 1080, 30
    total = max(1, int(round(dur * FPS_OUT)))
    F = lambda s: ImageFont.truetype(FONT_BOLD, s)

    # Pass 2: exact inner corners of the physical dark wall-TV bezel, measured on the
    # 1920x1080 plate of point-screen-grey.mp4 (scale=-1:1080, crop=1920:1080:30:0).
    # TL, TR, BR, BL — flush inside the bezel, matching its vanishing-point angle.
    quad = [(1068, 176), (1902, 40), (1890, 827), (1072, 748)]
    SW, SH = 1000, 680
    coeffs = _perspective_coeffs(quad, (0, 0, SW, SH))

    mask_poly = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask_poly).polygon(quad, fill=255)
    # 1.5px soft anti-aliased edge so the insert blends into the physical frame
    mask_poly = mask_poly.filter(ImageFilter.GaussianBlur(1.5))
    mask_np = np.asarray(mask_poly).astype(np.float32) / 255.0

    # Recessed inner-bezel shadow: 7px gradient inset on all four edges (screen space).
    yy, xx = np.mgrid[0:SH, 0:SW]
    dist = np.minimum(np.minimum(xx, SW - 1 - xx), np.minimum(yy, SH - 1 - yy)).astype(np.float32)
    shadow_w = 7.0
    shad = np.clip(1.0 - dist / shadow_w, 0.0, 1.0) ** 1.55
    inner_shadow = np.zeros((SH, SW, 4), dtype=np.uint8)
    inner_shadow[..., 3] = (shad * 145.0).astype(np.uint8)

    # Very subtle diagonal studio-light glass reflection (~4% peak opacity).
    diag = (xx / float(SW)) * 0.62 + (1.0 - yy / float(SH)) * 0.38
    band = np.exp(-((diag - 0.40) ** 2) / (2.0 * 0.055 ** 2))
    band2 = np.exp(-((diag - 0.58) ** 2) / (2.0 * 0.016 ** 2))
    sheen_a = np.clip(band * 0.038 + band2 * 0.018, 0.0, 0.048)
    sheen = np.zeros((SH, SW, 4), dtype=np.uint8)
    sheen[..., 0] = 228
    sheen[..., 1] = 234
    sheen[..., 2] = 242
    sheen[..., 3] = (sheen_a * 255.0).astype(np.uint8)
    inner_shadow_img = Image.fromarray(inner_shadow, "RGBA")
    sheen_img = Image.fromarray(sheen, "RGBA")

    scan = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scan)
    for y in range(0, SH, 4):
        sd.line([(0, y), (SW, y)], fill=(0, 0, 0, 26))

    hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hud)
    hd.rounded_rectangle([36, 34, 386, 102], radius=10, fill=(7, 11, 24, 222))
    hd.rounded_rectangle([36, 34, 45, 102], radius=4, fill=(250, 204, 21, 250))
    hd.text((58, 43), kicker, font=F(18), fill=(250, 204, 21, 255))
    hd.text((58, 68), headline, font=F(22), fill=(248, 250, 252, 255))
    for y in range(915, H):
        a = int(140 * ((y - 915) / (H - 915)))
        hd.line([(0, y), (W, y)], fill=(0, 0, 0, a))

    def screen_frame(t: float) -> Image.Image:
        img = Image.new("RGBA", (SW, SH), (5, 13, 32, 244))
        glow = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([SW * 0.12, SH * 0.06, SW * 0.88, SH * 0.94], fill=(14, 65, 120, 75))
        glow = glow.filter(ImageFilter.GaussianBlur(55))
        img.alpha_composite(glow)
        d = ImageDraw.Draw(img)

        breath = 0.5 + 0.5 * np.sin(t * 3.5)
        d.rectangle([10, 10, SW - 11, SH - 11], outline=(56, 189, 248, int(130 + 70 * breath)), width=4)

        s1 = _ease_out_cubic((t - 0.04) / 0.35)
        roll = _ease_out_quart((t - 0.10) / max(0.8, dur * 0.62))
        s3 = _ease_out_cubic((t - dur * 0.28) / 0.35)
        s4 = _ease_out_cubic((t - dur * 0.42) / 0.35)
        s5 = _ease_out_cubic((t - dur * 0.54) / 0.35)

        if s1 > 0.01:
            d.rectangle([54, 52, 54 + int(892 * s1), 58], fill=(56, 189, 248, int(240 * s1)))
            d.text((54, 68), tv_header, font=F(38), fill=(56, 189, 248, int(255 * s1)))
            d.rounded_rectangle([690, 66, 946, 120], radius=8, fill=(6, 78, 59, int(235 * s1)))
            d.ellipse([708, 85, 724, 101], fill=(52, 211, 153, int(255 * s1)))
            d.text((738, 73), tv_live_tag, font=F(32), fill=(236, 253, 245, int(255 * s1)))

        if roll > 0.005:
            val = int(round(tv_kpi_val))  # Cycle 8: lock final KPI from first visible frame (Cycle 7 Pass 1 lesson)
            kpi_txt = f"{tv_kpi_prefix}{val:,}{tv_kpi_unit}"
            d.text((52, 140), kpi_txt, font=F(140), fill=(52, 211, 153, 255))
            mw = 660
            d.rounded_rectangle([58, 326, 58 + mw, 348], radius=12, fill=(148, 163, 184, 65))
            fw = max(12, int(mw * roll))
            d.rounded_rectangle([58, 326, 58 + fw, 348], radius=12, fill=(52, 211, 153, 245))
            d.ellipse([58 + fw - 14, 324, 58 + fw + 14, 350], fill=(236, 253, 245, 255))

        if s3 > 0.01:
            d.text((58, 370), tv_caption, font=F(48), fill=(248, 250, 252, int(255 * s3)))
        if s4 > 0.01:
            d.rounded_rectangle([58, 444, 942, 538], radius=12, fill=(15, 23, 42, int(210 * s4)), outline=(56, 189, 248, int(150 * s4)), width=2)
            d.ellipse([80, 483, 96, 499], fill=(250, 204, 21, int(255 * s4)))
            d.text((112, 464), tv_bullet1, font=F(44), fill=(226, 232, 240, int(255 * s4)))
        if s5 > 0.01:
            d.rounded_rectangle([58, 554, 942, 648], radius=12, fill=(15, 23, 42, int(210 * s5)), outline=(52, 211, 153, int(160 * s5)), width=2)
            d.ellipse([80, 593, 96, 609], fill=(52, 211, 153, int(255 * s5)))
            d.text((112, 574), tv_bullet2, font=F(44), fill=(226, 232, 240, int(255 * s5)))

        img.alpha_composite(scan)
        img.alpha_composite(inner_shadow_img)
        img.alpha_composite(sheen_img)
        # Slight contrast / gamma match to the warm room lighting.
        arr = np.asarray(img).astype(np.float32)
        rgb = arr[..., :3] / 255.0
        rgb = np.clip((rgb - 0.5) * 0.93 + 0.5, 0.0, 1.0)
        rgb = np.power(rgb, 1.035)
        rgb[..., 0] = np.clip(rgb[..., 0] * 1.018, 0.0, 1.0)
        rgb[..., 2] = np.clip(rgb[..., 2] * 0.982, 0.0, 1.0)
        arr[..., :3] = rgb * 255.0
        return Image.fromarray(arr.astype(np.uint8), "RGBA")

    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(src_clip),
        "-vf", "scale=-1:1080,crop=1920:1080:30:0,fps=30",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ])
    n_src = len(raw) // (W * H * 3)
    src_frames = np.frombuffer(raw[: n_src * W * H * 3], dtype=np.uint8).reshape((n_src, H, W, 3))

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS_OUT),
        "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS_OUT),
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(total):
        t = fi / FPS_OUT
        idx = fi % (2 * n_src - 2) if n_src > 1 else 0
        if idx >= n_src:
            idx = 2 * n_src - 2 - idx
        bg = Image.fromarray(src_frames[idx], mode="RGB").convert("RGBA")
        scr = screen_frame(t)
        warped = scr.transform((W, H), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)
        bg.paste(warped, (0, 0), mask_poly)
        # Keep Laomo's pointing arm/hand in front of the glass (it occludes the screen).
        src_np = src_frames[idx].astype(np.float32)
        rr, bb = src_np[..., 0], src_np[..., 2]
        fg = np.clip((rr - bb - 8.0) / 28.0, 0.0, 1.0) * np.clip((rr - 35.0) / 40.0, 0.0, 1.0)
        fg = fg * mask_np
        if float(fg.max()) > 0.02:
            fg_img = Image.fromarray((np.clip(fg, 0.0, 1.0) * 255.0).astype(np.uint8), "L")
            fg_img = fg_img.filter(ImageFilter.GaussianBlur(0.6))
            bg.paste(Image.fromarray(src_frames[idx], "RGB"), (0, 0), fg_img)
        bg.alpha_composite(hud)
        proc.stdin.write(bg.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"Laomo desk v2 encode failed for {out_mp4}")
    return out_mp4


# ---------------------------------------------------------------------------
# Reusable subtitle alignment to TTS WordBoundary events.
# ---------------------------------------------------------------------------
import difflib
import math
import re
import unicodedata


def _sub_chars(text: str) -> list[str]:
    return [c.lower() for c in unicodedata.normalize("NFKC", str(text)) if c.isalnum()]


def split_subtitle_chunks(text: str, max_chars: int = 15) -> list[str]:
    """Split narration into readable clauses without dropping spoken content."""
    parts = [x.strip() for x in re.split(r"(?<=[，。！？；])", text) if x.strip()]
    out: list[str] = []
    for p in parts:
        p = p.rstrip("，。；")
        if not p:
            continue
        if out and len(out[-1]) + len(p) <= max_chars:
            out[-1] += "，" + p if not out[-1].endswith(("！", "？")) else p
        else:
            out.append(p)
    return out


def _subtitle_ass_time(sec: float) -> str:
    cs = max(0, int(round(float(sec) * 100)))
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def align_subtitles_to_word_boundaries(
    chunks: list[str],
    words: list[dict[str, Any]],
    start: float = 0.0,
    duration: float | None = None,
    hold_pauses: bool = True,
) -> list[dict[str, Any]]:
    """Map subtitle clauses to TTS WordBoundary data ({t, dur, w}).

    Display text may use Arabic numerals while TTS contains spoken Mandarin.
    Exact characters anchor the alignment; unmatched numeric/unit spans are
    mapped monotonically. Missing or unusable boundary data raises an error
    instead of silently falling back to proportional timing.
    """
    if not chunks:
        return []
    if not words:
        raise ValueError("Subtitle alignment requires TTS WordBoundary data")

    spoken: list[str] = []
    char_start: list[float] = []
    char_end: list[float] = []
    for w in words:
        chars = _sub_chars(w.get("w", ""))
        t0 = float(w["t"])
        wd = max(0.0, float(w.get("dur", 0.0)))
        for j, c in enumerate(chars):
            spoken.append(c)
            char_start.append(t0 + wd * j / len(chars))
            char_end.append(t0 + wd * (j + 1) / len(chars))
    if not spoken:
        raise ValueError("TTS WordBoundary data contains no spoken characters")

    display: list[str] = []
    ranges: list[tuple[int, int]] = []
    for c in chunks:
        a = len(display)
        cs = _sub_chars(c)
        if not cs:
            raise ValueError(f"Subtitle chunk contains no spoken characters: {c!r}")
        display.extend(cs)
        ranges.append((a, len(display)))

    # Boundary map: display character boundary -> spoken character boundary.
    mapping: dict[int, int] = {0: 0, len(display): len(spoken)}
    matcher = difflib.SequenceMatcher(None, display, spoken, autojunk=False)
    matched = 0
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            matched += i2 - i1
            for k in range(i2 - i1 + 1):
                mapping[i1 + k] = j1 + k
        else:
            mapping.setdefault(i1, j1)
            mapping[i2] = j2
            for k in range(1, i2 - i1):
                mapping[i1 + k] = j1 + int(round((j2 - j1) * k / (i2 - i1)))
    if matched / max(1, min(len(display), len(spoken))) < 0.45:
        raise ValueError("Subtitle text does not match TTS WordBoundary data")

    limit = float(duration) if duration is not None else max(char_end)
    def bounded(t: float) -> float:
        return float(start) + min(max(0.0, t), max(0.0, limit))

    result: list[dict[str, Any]] = []
    for c, (a, b) in zip(chunks, ranges):
        sa, sb = mapping[a], mapping[b]
        if sb <= sa:
            raise ValueError(f"Cannot map subtitle chunk to spoken words: {c!r}")
        sa = min(sa, len(spoken) - 1)
        sb = min(sb, len(spoken))
        t0 = bounded(char_start[sa])
        t1 = bounded(max(char_end[sa:sb]))
        result.append(dict(text=c, start=t0, end=t1, speech_start=t0, speech_end=t1))

    for i, item in enumerate(result):
        if i + 1 < len(result):
            nxt = result[i + 1]["start"]
            if nxt <= item["start"]:
                raise ValueError(f"Non-increasing subtitle timing at: {item['text']!r}")
            item["end"] = nxt if hold_pauses else min(max(item["end"], item["start"]), nxt)
        if item["end"] <= item["start"]:
            raise ValueError(f"Empty subtitle interval: {item['text']!r}")
    return result


def aligned_subtitle_dialogues(
    chunks: list[str],
    words: list[dict[str, Any]],
    start: float = 0.0,
    duration: float | None = None,
    max_width: float | None = None,
    font: Any = None,
    style: str = "Default",
) -> list[str]:
    """Return ASS Dialogue lines aligned to WordBoundary events."""
    lines = []
    for item in align_subtitles_to_word_boundaries(chunks, words, start, duration):
        c = item["text"]
        if font is not None and max_width is not None:
            width = font.getlength(c)
            if width > max_width:
                raise ValueError(f"Subtitle too wide: {c} ({width})")
        lines.append(
            f"Dialogue: 0,{_subtitle_ass_time(item['start'])},{_subtitle_ass_time(item['end'])},"
            f"{style},,0,0,0,,{c}\n"
        )
    return lines


def measure_audio_lufs(path: str | Path, start: float | None = None,
                       duration: float | None = None) -> float:
    """Measure integrated EBU R128 loudness of an audio file or segment."""
    cmd = ["ffmpeg", "-hide_banner", "-nostats"]
    if start is not None:
        cmd += ["-ss", f"{float(start):.6f}"]
    cmd += ["-i", str(path)]
    if duration is not None:
        cmd += ["-t", f"{float(duration):.6f}"]
    cmd += ["-vn", "-af", "loudnorm=I=-14:TP=-1.5:LRA=8:print_format=json", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True, check=True).stderr
    data = json.loads(re.search(r"\{[^{}]*input_i[^{}]*\}", err, re.S).group(0))
    return float(data["input_i"])


def speaker_leveling_gains(entries: list[dict[str, Any]], speaker: str = "laomo") -> dict[str, Any]:
    """Gain-only matching of one speaker to the median loudness of other speakers.

    Does not change playback speed, pitch, or duration.
    """
    levels = {e["id"]: measure_audio_lufs(e["wav"]) for e in entries}
    reference = sorted(levels[e["id"]] for e in entries
                       if e.get("speaker") != speaker and math.isfinite(levels[e["id"]]))
    if not reference:
        return {"target_lufs": None, "gains_db": {}, "levels": levels}
    n = len(reference)
    target = reference[n // 2] if n % 2 else (reference[n // 2 - 1] + reference[n // 2]) / 2
    gains = {}
    for e in entries:
        if e.get("speaker") == speaker:
            level = levels[e["id"]]
            gains[e["id"]] = target - level if math.isfinite(level) else 0.0
    return {"target_lufs": target, "gains_db": gains, "levels": levels}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    render_html_templates([
        {"id": "morph", "scene": "v2_analogy_morph", "dur": 4.5,
         "params": {"headline": "比特幣轉帳，也會找零"}, "out": args.out_dir / "morph.mp4"}
    ], work_dir=args.out_dir)
