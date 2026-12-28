#!/usr/bin/env python3
"""Cycle 13 (2026-12-28 morning), v2.13 footage-first templates.

Extends v2.12 with semantic B-roll matching, motion/cut-aware window selection,
and keyword-synchronized typography and data graphics drawn over real footage.
Independent implementation inspired by PySceneDetect, auto-editor and ShortGPT.
"""
from __future__ import annotations

import copy
import math
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from video_engine_v2 import evolution_templates_v12 as previous

VERSION = "2.13"
STATUS = "experimental"
FPS = 30
W, H = 1920, 1080
REPO = previous.REPO
resolve_media = previous.resolve_media
sha256 = previous.sha256
probe_duration = previous.probe_duration
cue_time = previous.cue_time
align_subtitles_to_word_boundaries = previous.align_subtitles_to_word_boundaries
HOSTS = dict(previous.HOSTS)
VOICES = {
    "dog": {"voice": "zh-TW-YunJheNeural", "rate": "+20%", "pitch": "+0Hz"},
    "cat": {"voice": "zh-TW-HsiaoChenNeural", "rate": "+22%", "pitch": "+0Hz"},
}
SCENES = {
    "v13_footage_callout": "Full-frame real footage or evidence photo with timed text and data",
    "v13_split_footage": "Two distinct real clips compared side by side",
    "v13_duo": "Full-frame two-host exchange switching on the speaker turn",
}
RETIRED_V13 = list(previous.RETIRED_V12) + [
    "Fixed 4–6 second minimum for every B-roll shot",
    "Starting every stock clip at its first frame without checking motion or internal cuts",
    "Fixed overlay positions that ignore the brightness and detail of the footage",
    "Artificial pitch shifts on the two host voices",
    "Zoom, pan and Ken Burns motion applied to static photos",
    "Two-host dialogue scenes without live-action background footage",
    "Overlays placed over the main subject in the footage",
]
WHITE = (255, 255, 255, 255)
YELLOW = (255, 216, 74, 255)
RED = (255, 112, 102, 255)
CYAN = (92, 226, 235, 255)
COLORS = {"white": WHITE, "yellow": YELLOW, "red": RED, "cyan": CYAN}
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


@lru_cache(maxsize=64)
def font(size: int) -> ImageFont.FreeTypeFont:
    # Select the Traditional Chinese face explicitly.
    for i in range(10):
        try:
            f = ImageFont.truetype(FONT_PATH, size, index=i)
        except OSError:
            break
        if "TC" in f.getname()[0]:
            return f
    return ImageFont.truetype(FONT_PATH, size)


def clean(text: str) -> str:
    return "".join(c for c in str(text) if c.isalnum())


def match_broll(query_tags: list[str], candidates: list[dict[str, Any]], duration: float,
                used: set[str] | None = None, exclude_tags: list[str] | None = None) -> dict[str, Any]:
    """Rank unused landscape media by semantic overlap, resolution and usable duration."""
    used = used if used is not None else set()
    excluded = set(exclude_tags or [])
    ranked = []
    for c in candidates:
        path = resolve_media(c["path"])
        if not path.exists():
            continue
        digest = sha256(path)
        tags = set(c.get("tags", []))
        if digest in used or tags & excluded:
            continue
        overlap = len(set(query_tags) & tags)
        if overlap == 0:
            continue
        is_photo = path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
        if not is_photo and probe_duration(path) + .01 < duration:
            continue
        score = overlap * 10 + (2 if int(c.get("width", 1920)) >= 1920 else 0)
        score += float(c.get("priority", 0))
        ranked.append((score, str(c["path"]), c, digest))
    if not ranked:
        raise ValueError(f"No suitable unused media for {query_tags}")
    ranked.sort(key=lambda x: (-x[0], x[1]))
    _, _, chosen, digest = ranked[0]
    used.add(digest)
    return chosen


def _hsv(rgb: np.ndarray) -> np.ndarray:
    im = Image.fromarray(rgb.astype(np.uint8), "RGB").convert("HSV")
    return np.asarray(im).astype(np.float32)


def analyze_clip(path: str | Path, sample_fps: int = 6) -> dict[str, Any]:
    """Measure motion, brightness and internal cuts on downscaled HSV frames."""
    src = resolve_media(path)
    w, h = 96, 54
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-threads", "2", "-i", str(src), "-an",
        "-vf", f"fps={sample_fps},scale={w}:{h}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
    ])
    frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    if len(frames) < 2:
        raise ValueError(f"Cannot analyze {src}")
    hsv = np.stack([_hsv(f) for f in frames])
    delta = np.abs(np.diff(hsv, axis=0))
    delta[..., 0] = np.minimum(delta[..., 0], 256 - delta[..., 0])
    content = delta.mean(axis=(1, 2, 3))
    rgb = frames.astype(np.float32)
    motion = np.abs(np.diff(rgb, axis=0)).mean(axis=(1, 2, 3))
    lum = (rgb[..., 0] * .2126 + rgb[..., 1] * .7152 + rgb[..., 2] * .0722).mean(axis=(1, 2))
    cuts = []
    for i, v in enumerate(content):
        t = (i + 1) / sample_fps
        if v >= 27 and (not cuts or t - cuts[-1] >= .5):
            cuts.append(round(t, 3))
    return dict(sample_fps=sample_fps, content=content.tolist(), motion=motion.tolist(),
                lum=lum.tolist(), cuts=cuts, duration=probe_duration(src))


_ANALYSIS: dict[str, dict[str, Any]] = {}


def select_window(path: str | Path, duration: float, analysis: dict[str, Any] | None = None) -> dict[str, Any]:
    """Choose a continuous, sufficiently bright and naturally moving window; never loop."""
    src = str(resolve_media(path))
    a = analysis or _ANALYSIS.get(src)
    if a is None:
        a = analyze_clip(src)
        _ANALYSIS[src] = a
    if a["duration"] + .002 < duration:
        raise ValueError(f"{src}: insufficient duration; looping is forbidden")
    fps = a["sample_fps"]
    best = None
    last = max(0.0, a["duration"] - duration - .08)
    starts = list(np.arange(0.0, last + 1e-6, .5)) or [0.0]
    for st in starts:
        i0 = int(round(st * fps))
        i1 = max(i0 + 1, int(round((st + duration) * fps)))
        mo = np.asarray(a["motion"][i0:i1], dtype=float)
        lu = np.asarray(a["lum"][i0:i1 + 1], dtype=float)
        if not len(mo):
            continue
        cuts = [c for c in a["cuts"] if st - .05 <= c <= st + duration + .05]
        dark = float(np.mean(lu < 28)) if len(lu) else 1.0
        active = float(np.mean(mo > 1.0))
        score = min(float(np.median(mo)), 12.0) + active * 8 - len(cuts) * 100 - dark * 60
        score -= float(st) * .015
        if best is None or score > best["score"]:
            best = dict(offset=round(float(st), 3), score=round(score, 3),
                        median_motion=round(float(np.median(mo)), 3),
                        active_ratio=round(active, 3), cuts=cuts, dark_ratio=round(dark, 3))
    if best is None:
        raise ValueError(f"No usable window in {src}")
    return best


def is_photo(path: str | Path) -> bool:
    return Path(path).suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}


def _cover_filter(w: int, h: int, focus: float = .5) -> str:
    return (f"scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h}:(iw-{w})*{focus}:(ih-{h})/2,setsar=1,fps={FPS}")


def _still(path: str | Path, w: int, h: int, focus: float = .5) -> Image.Image:
    im = Image.open(resolve_media(path)).convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = math.ceil(im.width * scale), math.ceil(im.height * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x = int((nw - w) * focus)
    y = int((nh - h) / 2)
    return im.crop((x, y, x + w, y + h))


class FrameReader:
    def __init__(self, path: str | Path, duration: float, offset: float = 0,
                 size: tuple[int, int] = (W, H), crop: list[float] | None = None, focus: float = .5):
        self.size = size
        self.still = None
        self.proc = None
        self.last = None
        w, h = size
        src = resolve_media(path)
        if is_photo(src):
            self.still = _still(src, w, h, focus)
            return
        vf = _cover_filter(w, h, focus)
        if crop:
            x, y, cw, ch = crop
            vf = f"crop=iw*{cw}:ih*{ch}:iw*{x}:ih*{y},scale={w}:{h},setsar=1,fps={FPS}"
        self.proc = subprocess.Popen([
            "ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{offset:.3f}", "-i", str(src),
            "-an", "-vf", vf, "-frames:v", str(round(duration * FPS) + 2),
            "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
        ], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def read(self) -> Image.Image:
        if self.still is not None:
            return self.still.copy()
        assert self.proc is not None and self.proc.stdout is not None
        w, h = self.size
        n = w * h * 3
        data = self.proc.stdout.read(n)
        if len(data) == n:
            self.last = Image.frombytes("RGB", self.size, data)
        elif self.last is None:
            raise RuntimeError("Video decoder returned no frames")
        else:
            # Permit at most a final-frame rounding discrepancy; caller counts these.
            self.exhausted = getattr(self, "exhausted", 0) + 1
            if self.exhausted > 2:
                raise RuntimeError("Video decoder ended before the shot finished")
        return self.last.copy()

    def close(self) -> None:
        if self.proc is not None:
            if self.proc.stdout:
                self.proc.stdout.close()
            if self.proc.poll() is None:
                self.proc.kill()
            self.proc.wait()


def host_box(speaker: str, side: str | None = None) -> tuple[int, int, int, int]:
    w, h = 370, 400
    side = side or ("left" if speaker == "cat" else "right")
    if side not in {"left", "right"}:
        raise ValueError(f"Invalid host side: {side}")
    x = 64 if side == "left" else W - 64 - w
    return x, 478, x + w, 478 + h


def choose_text_region(shot: dict[str, Any]) -> dict[str, Any]:
    """Pick a stable text area using sampled luminance and edge energy.

    The area stays on the side opposite the speaking host. A manual region is
    allowed when the editor has identified the subject position.
    """
    p = shot.get("params", {})
    width, height = int(p.get("text_width", 1050)), int(p.get("text_height", 570))
    speaker = shot["speaker"]
    if shot["scene"] == "v13_split_footage":
        return dict(x=0, y=0, w=W, h=H, reason="split")
    if p.get("region") == "left":
        xs = [80]
    elif p.get("region") == "right":
        xs = [W - 80 - width]
    elif shot.get("host"):
        host_side = shot.get("host_side") or ("left" if speaker == "cat" else "right")
        xs = [W - 100 - width] if host_side == "left" else [100]
    else:
        xs = [100, W - 100 - width]
    candidates = [(x, y) for x in xs for y in (90, 170, 250)]
    samples = []
    media = shot["media"]
    for f in (.1, .5, .9):
        if is_photo(media):
            im = _still(media, 480, 270, float(shot.get("focus", .5)))
        else:
            t = float(shot.get("offset", 0)) + float(shot["dur"]) * f
            raw = subprocess.check_output([
                "ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(resolve_media(media)),
                "-frames:v", "1", "-vf", _cover_filter(480, 270, float(shot.get("focus", .5))),
                "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
            ])
            im = Image.frombytes("RGB", (480, 270), raw)
        samples.append(np.asarray(im.convert("L"), dtype=np.float32))
    scored = []
    for x, y in candidates:
        costs = []
        for g in samples:
            r = g[y // 4:(y + height) // 4, x // 4:(x + width) // 4]
            edge = float(np.abs(np.diff(r, axis=1)).mean() + np.abs(np.diff(r, axis=0)).mean())
            costs.append(edge * 2.0 + float(r.mean()) / 255 * 18 + float(r.std()) / 255 * 8)
        cost = float(np.mean(costs)) + (y - 90) / 160 * 2
        scored.append((cost, x, y))
    cost, x, y = min(scored)
    return dict(x=x, y=y, w=width, h=height, cost=round(cost, 3), reason="sampled luminance and edges")


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def _text(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str, size: int,
          fill=WHITE, anchor: str = "la", stroke: int = 3) -> None:
    draw.text(xy, text, font=font(size), fill=fill, anchor=anchor,
              stroke_width=stroke, stroke_fill=(10, 15, 22, 235))


@lru_cache(maxsize=16)
def _shade(side: str) -> Image.Image:
    """Static local gradient for legibility; it does not animate or move the footage."""
    x = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    if side == "left":
        a = np.clip((.78 - x) / .78, 0, 1) ** .8 * 175
    elif side == "right":
        a = np.clip((x - .22) / .78, 0, 1) ** .8 * 175
    elif side == "split":
        a = np.zeros((1, W), np.float32) + 35
    else:
        a = np.zeros((1, W), np.float32)
    a = np.broadcast_to(a, (H, W)).copy()
    bottom = np.clip((y - .78) / .12, 0, 1) * 150
    a = np.maximum(a, bottom)
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., :3] = (8, 13, 22)
    arr[..., 3] = a.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def _draw_bars(layer: Image.Image, el: dict[str, Any], x: int, y: int, t: float, width: int) -> None:
    d = ImageDraw.Draw(layer)
    bars = el["bars"]
    maximum = float(el["max"])
    label_w = int(el.get("label_width", 250))
    value_w = int(el.get("value_width", 190))
    track = width - label_w - value_w
    row_h = int(el.get("row_height", 112))
    label_size = int(el.get("label_size", 43))
    value_size = int(el.get("value_size", 48))
    for i, b in enumerate(bars):
        at = float(b.get("at", 0))
        if t < at:
            continue
        q = ease((t - at) / .45) if at > 0 or el.get("animate_initial") else 1.0
        yy = y + i * row_h
        color = COLORS[b.get("color", "cyan")]
        _text(d, (x, yy + 30), b["label"], label_size, WHITE, anchor="lm")
        bx = x + label_w
        d.rounded_rectangle((bx, yy + 5, bx + track, yy + 57), radius=8, fill=(8, 14, 24, 165))
        start = float(b.get("from", 0))
        end = float(b["value"])
        value = start + (end - start) * q
        if "change_at" in b and t >= float(b["change_at"]):
            q2 = ease((t - float(b["change_at"])) / .55)
            value = end + (float(b["change_to"]) - end) * q2
            changed = True
        else:
            changed = False
        bw = max(0, track * value / maximum)
        if bw > 1:
            d.rounded_rectangle((bx, yy + 5, bx + bw, yy + 57), radius=8, fill=color)
        shown = b.get("changed_display", b["display"]) if changed else b["display"]
        # Show the final value immediately at the spoken cue; only the bar interpolates.
        _text(d, (bx + track + 22, yy + 30), shown, value_size, color, anchor="lm")


def _draw_element(base: Image.Image, el: dict[str, Any], t: float, region: dict[str, Any]) -> None:
    at = float(el.get("at", 0))
    until = float(el.get("until", 1e9))
    if t + 1e-6 < at or t >= until:
        return
    q = 1.0 if at <= 0 else ease((t - at) / .22)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x = int(el.get("x", region["x"]))
    y = int(el.get("y", region["y"] + el.get("dy", 0)))
    kind = el.get("kind", "text")
    anchor = el.get("anchor", "la")
    if kind == "bars":
        _draw_bars(layer, el, x, y, t, int(el.get("width", region["w"])))
    elif kind == "annotation":
        # Only the annotation draws in; the underlying photo remains fixed.
        size = int(el.get("size", 40))
        color = COLORS[el.get("color", "white")]
        bb = d.textbbox((x, y), el["text"], font=font(size), anchor=anchor, stroke_width=3)
        tx, ty = [float(v) for v in el["target"]]
        sx = min(max(tx, bb[0]), bb[2])
        sy = bb[3] + 14 if ty > bb[3] else bb[1] - 14
        progress = ease((t - at) / .5)
        ex, ey = sx + (tx - sx) * progress, sy + (ty - sy) * progress
        d.line((sx, sy, ex, ey), fill=(8, 13, 22, 220), width=9)
        d.line((sx, sy, ex, ey), fill=color, width=4)
        if progress >= 1:
            d.ellipse((tx - 10, ty - 10, tx + 10, ty + 10), fill=color, outline=(8, 13, 22, 240), width=3)
        d.rounded_rectangle((bb[0] - 16, bb[1] - 12, bb[2] + 16, bb[3] + 12),
                            radius=10, fill=(8, 13, 22, 190))
        _text(d, (x, y), el["text"], size, color, anchor=anchor, stroke=2)
    else:
        _text(d, (x, y), el["text"], int(el.get("size", 64)),
              COLORS[el.get("color", "white")], anchor=anchor,
              stroke=int(el.get("stroke", 3)))
        if el.get("underline"):
            size = int(el.get("size", 64))
            bb = d.textbbox((x, y), el["text"], font=font(size), anchor=anchor, stroke_width=3)
            length = (bb[2] - bb[0]) * (1 if at <= 0 else ease((t - at) / .4))
            uy = max(bb[3], y + size) + 16
            d.rectangle((bb[0], uy, bb[0] + length, uy + 8),
                        fill=COLORS[el.get("color", "yellow")])
    if q < 1:
        alpha = layer.getchannel("A").point(lambda v: int(v * q))
        layer.putalpha(alpha)
    base.alpha_composite(layer)


def _paste_host(base: Image.Image, frame: Image.Image, speaker: str, side: str | None = None) -> None:
    x0, y0, x1, y1 = host_box(speaker, side)
    mask = Image.new("L", frame.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, frame.width - 1, frame.height - 1), radius=22, fill=255)
    base.paste(frame, (x0, y0), mask)
    d = ImageDraw.Draw(base)
    color = CYAN if speaker == "cat" else YELLOW
    d.rounded_rectangle((x0, y0, x1 - 1, y1 - 1), radius=22, outline=color, width=4)
    name = "以太喵" if speaker == "cat" else "比特汪"
    d.rounded_rectangle((x0, y1 + 8, x0 + 150, y1 + 58), radius=10, fill=(8, 13, 22, 225))
    d.text((x0 + 75, y1 + 32), name, font=font(32), fill=color, anchor="mm")


PHOTO_MOTION_KEYS = {
    "zoom", "zoompan", "zoom_pan", "ken_burns", "kenburns", "ken-burns",
    "pan", "photo_zoom", "photo_motion", "camera_motion", "scale_start",
    "scale_end", "zoom_start", "zoom_end", "push_in",
}


def reject_photo_motion(shot: dict[str, Any]) -> None:
    """Static photos are displayed at a fixed crop; only informational overlays animate."""
    paths = [shot.get(k) for k in ("media", "media2") if shot.get(k)]
    if not any(is_photo(m) for m in paths):
        return

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            for k, v in value.items():
                if str(k).lower() in PHOTO_MOTION_KEYS and v not in (None, False, 0, "", "none", "static"):
                    raise ValueError(f'{shot["id"]}: static photo motion is forbidden ({k})')
                walk(v)
        elif isinstance(value, (list, tuple)):
            for v in value:
                walk(v)
        elif isinstance(value, str) and "zoompan" in value.lower():
            raise ValueError(f'{shot["id"]}: zoompan on a static photo is forbidden')

    walk({k: v for k, v in shot.items() if k != "beats"})


def source_identities(path: str | Path, source: str | None = None) -> set[str]:
    """Identify the same stock source even when it was re-encoded or renamed."""
    ids: set[str] = set()
    name = Path(path).name
    m = re.search(r"mixkit[_-](d+)(?:[_-]|$)", name, re.I)
    if m:
        ids.add("mixkit:" + m.group(1))
    if source:
        m = re.search(r"mixkit.co/free-stock-video/(?:[^?#]*-)?(d+)/?(?:[?#].*)?$", source)
        if not m:
            m = re.search(r"assets.mixkit.co/videos/(d+)/", source)
        ids.add("mixkit:" + m.group(1) if m else source.split("#")[0].split("?")[0].rstrip("/"))
    return ids


def _intersects(a: tuple | list, b: tuple | list, pad: int = 0) -> bool:
    return a[0] < b[2] + pad and a[2] > b[0] - pad and a[1] < b[3] + pad and a[3] > b[1] - pad


def _subject_boxes(shot: dict[str, Any]) -> list[tuple[int, int, int, int]]:
    boxes = []
    for box in shot.get("params", {}).get("subject_boxes", []):
        if len(box) != 4 or not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1):
            raise ValueError(f'{shot["id"]}: subject_boxes must be normalized [x0, y0, x1, y1]')
        boxes.append((round(box[0] * W), round(box[1] * H), round(box[2] * W), round(box[3] * H)))
    return boxes


def _element_box(el: dict[str, Any], region: dict[str, Any], dur: float) -> tuple[int, int, int, int] | None:
    times = {float(el.get("at", 0)) + .6}
    for b in el.get("bars", []):
        times.add(float(b.get("at", 0)) + .6)
        if "change_at" in b:
            times.add(float(b["change_at"]) + .7)
    # Include the final visible moment before an element disappears.
    times.add(min(dur, float(el.get("until", dur))) - 1 / FPS)
    union = None
    for t in sorted(times):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        _draw_element(layer, el, t, region)
        bb = layer.getchannel("A").getbbox()
        if bb:
            union = bb if union is None else (
                min(union[0], bb[0]), min(union[1], bb[1]),
                max(union[2], bb[2]), max(union[3], bb[3]))
    return union


def _source_box(p: dict[str, Any], x: int, y: int) -> tuple[int, int, int, int]:
    src = p["source"]
    label = f'{src["who"]}｜{src["period"]}｜單位：{src["unit"]}'
    return ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox(
        (x, y), label, font=font(int(p.get("source_size", 28))), stroke_width=3)


def resolve_subject_layout(shot: dict[str, Any]) -> dict[str, Any]:
    """Move the overlay group to a stable position that leaves the subject visible.

    subject_boxes describe the union of the subject's positions throughout the
    selected footage window, so the overlay does not jump between frames.
    """
    subjects = _subject_boxes(shot)
    if not subjects or shot.get("scene") != "v13_footage_callout":
        return shot
    result = copy.deepcopy(shot)
    p = result.setdefault("params", {})
    region = p.get("text_region") or dict(x=100, y=100, w=1050, h=570)
    obstacles = list(subjects)
    if shot.get("host"):
        hx0, hy0, hx1, hy1 = host_box(shot["speaker"], shot.get("host_side"))
        obstacles.append((hx0, hy0, hx1, hy1 + 58))

    elements = p.get("elements", [])
    boxes = [_element_box(el, region, float(shot["dur"])) for el in elements]
    present = [b for b in boxes if b]
    if present:
        union = (min(b[0] for b in present), min(b[1] for b in present),
                 max(b[2] for b in present), max(b[3] for b in present))

        def clear(dx: int, dy: int) -> bool:
            moved = (union[0] + dx, union[1] + dy, union[2] + dx, union[3] + dy)
            if moved[0] < 40 or moved[1] < 40 or moved[2] > W - 40 or moved[3] > 890:
                return False
            for b in present:
                mb = (b[0] + dx, b[1] + dy, b[2] + dx, b[3] + dy)
                if any(_intersects(mb, o, 20) for o in obstacles):
                    return False
            return True

        if not clear(0, 0):
            candidates = []
            xs = {40, W - 40 - (union[2] - union[0])}
            xs.update(range(60, W - 40, 40))
            ys = {60}
            ys.update(range(60, 891, 40))
            for left in xs:
                for top in ys:
                    dx, dy = int(left - union[0]), int(top - union[1])
                    if clear(dx, dy):
                        # Prefer upper areas and shorter moves for stable reading.
                        cost = abs(dx) * .35 + abs(dy) * .5 + max(0, top - 60) * .6
                        candidates.append((cost, dx, dy))
            if not candidates:
                raise ValueError(f'{shot["id"]}: no overlay position avoids the subject; reduce overlay size')
            _, dx, dy = min(candidates)
            region = dict(region)
            region["x"] = int(region["x"]) + dx
            region["y"] = int(region["y"]) + dy
            for el in elements:
                if "x" in el:
                    el["x"] = int(el["x"]) + dx
                if "y" in el:
                    el["y"] = int(el["y"]) + dy
                if "target" in el:
                    raise ValueError(f'{shot["id"]}: anchored annotation overlaps the subject')
            region["reason"] = "moved away from subject"
            p["text_region"] = region
            boxes = [None if b is None else (b[0] + dx, b[1] + dy, b[2] + dx, b[3] + dy) for b in boxes]

    if p.get("source"):
        sx = int(p.get("source_x", region["x"]))
        sy = int(p.get("source_y", 900))

        def source_clear(x: int, y: int) -> bool:
            bb = _source_box(p, x, y)
            if bb[0] < 40 or bb[2] > W - 40 or bb[1] < 40 or bb[3] > 945:
                return False
            return not any(_intersects(bb, o, 12) for o in obstacles + [b for b in boxes if b])

        if not source_clear(sx, sy):
            bb = _source_box(p, 0, 0)
            sw = bb[2] - bb[0]
            found = None
            for y in [900, 850, 800, 60, 750, 700, 650, 600, 550, 500, 450, 400, 350, 300, 250, 200, 150, 100]:
                for x in [int(region["x"]), 60, W - 60 - sw, *range(60, W - 40, 80)]:
                    if source_clear(x, y):
                        found = (x, y)
                        break
                if found:
                    break
            if not found:
                raise ValueError(f'{shot["id"]}: no source-label position avoids the subject')
            p["source_x"], p["source_y"] = found
    return result


def validate_shots(shots: list[dict[str, Any]]) -> None:
    seen: dict[str, str] = {}
    seen_sources: dict[str, str] = {}
    for s in shots:
        sid = s["id"]
        reject_photo_motion(s)
        _subject_boxes(s)
        previous._check_content(s, sid)
        if s.get("scene") not in SCENES:
            raise ValueError(f"{sid}: unknown scene")
        if s.get("speaker") not in HOSTS:
            raise ValueError(f"{sid}: only cat and dog may host")
        dur = float(s["dur"])
        if not 2 - 1e-6 <= dur <= 5 + 1e-6:
            raise ValueError(f"{sid}: duration {dur:.3f} outside 2–5 seconds")
        p = s.get("params", {})
        for text in previous._visible_strings(p):
            if previous.META.search(text):
                raise ValueError(f"{sid}: forbidden meta phrasing: {text}")
        for key in ("selection", "selection2"):
            if s.get(key, {}).get("cuts"):
                raise ValueError(f"{sid}: selected footage contains an internal cut; choose another clip")
        for b in s.get("beats", []):
            sp = b["speaker"]
            if sp not in HOSTS:
                raise ValueError(f"{sid}: invalid speaker")
            if previous.META.search(b["text"]):
                raise ValueError(f"{sid}: forbidden meta phrasing")
            if b.get("voice") != VOICES[sp]["voice"]:
                raise ValueError(f"{sid}: incorrect voice")
            if b.get("rate") != VOICES[sp]["rate"] or b.get("pitch", "+0Hz") != "+0Hz":
                raise ValueError(f"{sid}: incorrect voice settings")
        media = []
        if s["scene"] == "v13_duo":
            turns = p.get("turns", [])
            if len(turns) != len(s.get("beats", [])):
                raise ValueError(f"{sid}: duo turns must match dialogue")
            for i, turn in enumerate(turns):
                if turn["speaker"] != s["beats"][i]["speaker"]:
                    raise ValueError(f"{sid}: duo speaker mismatch")
                end = turns[i + 1]["at"] if i + 1 < len(turns) else dur
                media.append((turn["host"], float(turn.get("offset", 0)), end - turn["at"]))
            if not s.get("media"):
                raise ValueError(f"{sid}: duo scene requires live-action background footage")
            if is_photo(s["media"]):
                raise ValueError(f"{sid}: duo background must be real video footage")
            media.append((s["media"], float(s.get("offset", 0)), dur))
            for turn in turns:
                if not turn.get("mask"):
                    raise ValueError(f"{sid}: duo turn requires a foreground mask for the live background")
                mask_path = resolve_media(turn["mask"])
                if not mask_path.exists():
                    raise FileNotFoundError(mask_path)
        else:
            if not s.get("media"):
                raise ValueError(f"{sid}: missing media")
            media.append((s["media"], float(s.get("offset", 0)), dur))
            if s["scene"] == "v13_split_footage":
                media.append((s["media2"], float(s.get("offset2", 0)), dur))
            if s.get("host"):
                media.append((s["host"], float(s.get("host_offset", 0)), dur))
        for m, off, need in media:
            path = resolve_media(m)
            if not path.exists():
                raise FileNotFoundError(path)
            digest = sha256(path)
            if digest in seen:
                raise ValueError(f"Duplicate media in {seen[digest]} and {sid}: {m}")
            seen[digest] = sid
            if not is_photo(path) and probe_duration(path) - off + .002 < need:
                raise ValueError(f"{sid}: {m} too short; looping forbidden")
        for key, source_key in (("media", "media_source"), ("media2", "media2_source")):
            if s.get(key):
                for identity in source_identities(s[key], s.get(source_key)):
                    if identity in seen_sources:
                        raise ValueError(f"Duplicate media source in {seen_sources[identity]} and {sid}: {identity}")
                    seen_sources[identity] = sid
        visible = " ".join(previous._visible_strings(p.get("elements", [])))
        has_bars = any(e.get("kind") == "bars" for e in p.get("elements", []))
        numeric = any(re.search(r"\d", str(e.get("text", ""))) for e in p.get("elements", []))
        if (has_bars or numeric) and not p.get("source"):
            raise ValueError(f"{sid}: numeric overlay requires source, period and unit")
        if p.get("source"):
            for k in ("who", "period", "unit"):
                if not p["source"].get(k):
                    raise ValueError(f"{sid}: source missing {k}")
        del visible


def validate_source_positions(shots: list[dict[str, Any]]) -> None:
    for original in shots:
        s = resolve_subject_layout(original)
        p = s.get("params", {})
        if not p.get("source") or not s.get("host"):
            continue
        src = p["source"]
        label = f'{src["who"]}｜{src["period"]}｜單位：{src["unit"]}'
        region = p.get("text_region") or dict(x=100)
        x = int(p.get("source_x", region["x"]))
        y = int(p.get("source_y", 900))
        bb = _source_box(p, x, y)
        x0, y0, x1, y1 = host_box(s["speaker"], s.get("host_side"))
        host = (x0, y0, x1, y1 + 58)
        overlap = bb[0] < host[2] and bb[2] > host[0] and bb[1] < host[3] and bb[3] > host[1]
        if overlap or bb[0] < 0 or bb[2] > W or bb[3] > 950:
            raise ValueError(f'{s["id"]}: source label overlaps host or leaves safe area: {bb}')


def _render(shot: dict[str, Any], out: Path | None, preview_times: list[float] | None = None,
            preview_dir: Path | None = None) -> str:
    reject_photo_motion(shot)
    shot = resolve_subject_layout(shot)
    dur = float(shot["dur"])
    n = round(dur * FPS)
    p = shot.get("params", {})
    scene = shot["scene"]
    readers: dict[str, FrameReader] = {}
    region = p.get("text_region") or dict(x=100, y=100, w=1050, h=570)
    try:
        if scene == "v13_duo":
            turns = p["turns"]
            for i, tr in enumerate(turns):
                end = turns[i + 1]["at"] if i + 1 < len(turns) else dur
                readers[f"turn{i}"] = FrameReader(tr["host"], end - tr["at"], float(tr.get("offset", 0)))
                if shot.get("media"):
                    readers[f"mask{i}"] = FrameReader(tr["mask"], end - tr["at"], 0)
            if shot.get("media"):
                readers["main"] = FrameReader(shot["media"], dur, float(shot.get("offset", 0)),
                                              focus=float(shot.get("focus", .5)))
        elif scene == "v13_split_footage":
            readers["main"] = FrameReader(shot["media"], dur, float(shot.get("offset", 0)), (956, 1080),
                                          focus=float(shot.get("focus", .5)))
            readers["second"] = FrameReader(shot["media2"], dur, float(shot.get("offset2", 0)), (956, 1080),
                                            focus=float(shot.get("focus2", .5)))
        else:
            readers["main"] = FrameReader(shot["media"], dur, float(shot.get("offset", 0)),
                                          focus=float(shot.get("focus", .5)))
        if shot.get("host"):
            hb = host_box(shot["speaker"], shot.get("host_side"))
            readers["host"] = FrameReader(shot["host"], dur, float(shot.get("host_offset", 0)),
                                          (hb[2] - hb[0], hb[3] - hb[1]), crop=shot.get("host_crop"))
        enc = None
        if out is not None:
            out.parent.mkdir(parents=True, exist_ok=True)
            enc = subprocess.Popen([
                "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "2",
                "-pix_fmt", "yuv420p", str(out)
            ], stdin=subprocess.PIPE)
        wanted = {min(n - 1, max(0, round(t * (n - 1)))): t for t in (preview_times or [])}
        if scene == "v13_duo":
            side = "none"
        elif scene == "v13_split_footage":
            side = "split"
        else:
            side = "left" if region["x"] < W / 3 else "right"
        shade = _shade(side)
        for i in range(n):
            t = i / FPS
            if scene == "v13_duo":
                ti = max(j for j, tr in enumerate(p["turns"]) if t + 1e-6 >= tr["at"])
                hosts = readers[f"turn{ti}"].read().convert("RGBA")
                if "main" in readers:
                    frame = readers["main"].read().convert("RGBA")
                    mask = readers[f"mask{ti}"].read().convert("L")
                    scale = float(p.get("duo_scale", 1.0))
                    if scale != 1.0:
                        size = (round(W * scale), round(H * scale))
                        hosts = hosts.resize(size, Image.Resampling.LANCZOS)
                        mask = mask.resize(size, Image.Resampling.LANCZOS)
                    pos = ((W - hosts.width) // 2, 950 - round(hosts.height * 950 / H))
                    frame.paste(hosts, pos, mask)
                else:
                    frame = hosts
            elif scene == "v13_split_footage":
                a = readers["main"].read()
                b = readers["second"].read()
                frame = Image.new("RGBA", (W, H), (20, 28, 40, 255))
                frame.paste(a, (0, 0))
                frame.paste(b, (964, 0))
                ImageDraw.Draw(frame).rectangle((956, 0, 963, 1080), fill=WHITE)
            else:
                frame = readers["main"].read().convert("RGBA")
            frame.alpha_composite(shade)
            if "host" in readers:
                _paste_host(frame, readers["host"].read(), shot["speaker"], shot.get("host_side"))
            for el in p.get("elements", []):
                _draw_element(frame, el, t, region)
            d = ImageDraw.Draw(frame)
            if scene == "v13_duo":
                ti = max(j for j, tr in enumerate(p["turns"]) if t + 1e-6 >= tr["at"])
                sp = p["turns"][ti]["speaker"]
                name = "以太喵" if sp == "cat" else "比特汪"
                cx = 650 if sp == "cat" else 1270
                scale = float(p.get("duo_scale", 1.0))
                cx = round(W / 2 + (cx - W / 2) * scale)
                d.rounded_rectangle((cx - 90, 878, cx + 90, 930), radius=10, fill=(8, 13, 22, 225))
                d.text((cx, 903), name, font=font(32), fill=CYAN if sp == "cat" else YELLOW, anchor="mm")
            if p.get("source"):
                src = p["source"]
                label = f'{src["who"]}｜{src["period"]}｜單位：{src["unit"]}'
                sx = int(p.get("source_x", region["x"]))
                sy = int(p.get("source_y", 900))
                _text(d, (sx, sy), label, int(p.get("source_size", 28)), WHITE, stroke=3)
            if p.get("credit"):
                _text(d, (W - 40, 28), p["credit"], 23, WHITE, anchor="ra", stroke=2)
            # Dedicated subtitle reserve; subtitles themselves are burned in last.
            d.rectangle((0, 950, W, H), fill=(8, 12, 20, 255))
            rgb = frame.convert("RGB")
            if enc is not None and enc.stdin is not None:
                enc.stdin.write(rgb.tobytes())
            if i in wanted and preview_dir is not None:
                preview_dir.mkdir(parents=True, exist_ok=True)
                rgb.save(preview_dir / f'{shot["id"]}_{i:04d}.jpg', quality=90)
            if enc is None and wanted and i >= max(wanted):
                break
        if enc is not None:
            assert enc.stdin is not None
            enc.stdin.close()
            if enc.wait() != 0:
                raise RuntimeError(f'{shot["id"]}: encoding failed')
        return str(out or shot["id"])
    finally:
        for r in readers.values():
            r.close()


def render(shots: list[dict[str, Any]], work: Path, preview: bool = False, workers: int = 3,
           selected: set[str] | None = None) -> list[Path]:
    validate_shots(shots)
    validate_source_positions(shots)
    work.mkdir(parents=True, exist_ok=True)
    todo = [s for s in shots if not selected or s["id"] in selected]

    def one(s):
        if preview:
            return Path(_render(s, None, [0, .35, .75, .98], work / "preview"))
        return Path(_render(s, work / f'{s["id"]}.mp4'))

    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(one, todo))


def trim_bounds(words: list[dict[str, Any]], duration: float,
                before: float = .08, after: float = .20) -> tuple[float, float]:
    """Trim only outer silence, retaining asymmetric margins around all speech."""
    if not words:
        raise ValueError("Word timings required")
    return max(0.0, words[0]["t"] - before), min(duration, words[-1]["t"] + words[-1]["dur"] + after)
