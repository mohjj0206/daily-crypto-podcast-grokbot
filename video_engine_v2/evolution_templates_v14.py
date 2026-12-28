#!/usr/bin/env python3
"""Cycle 14 experimental renderer.

Line-locked, visually verified hosts; background cuts never restart a host.
Adds character-level subtitle highlighting, attached source labels, synchronized
data states, and short transitions between real footage. v2.12 remains default.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from video_engine_v2 import evolution_templates_v13 as v13
from video_engine_v2 import vtuber_semantic_binding as binding

VERSION = "2.14"
STATUS = "experimental"
DEFAULT_BASELINE = "2.12"
FPS, W, H = 30, 1920, 1080
REPO = v13.REPO
SUBTITLE_TOP = 958
WHITE, YELLOW, CYAN, RED = v13.WHITE, v13.YELLOW, v13.CYAN, v13.RED
COLORS = v13.COLORS
META = re.compile(r"先講結論|注意聽|回顧一下|鉤子|聽到了嗎|老莫|laomo|\bEP\s*\d+", re.I)
CHAIN_KEYS = {"HOST_FOLLOW", "host_chain", "host_follow", "host_pool", "fallback_host", "host_sequence"}


def clean(text: str) -> str:
    return "".join(c for c in str(text) if c.isalnum())


def char_times(text: str, words: list[dict[str, Any]]) -> list[tuple[float, float]]:
    """Return one timing per original character, retaining punctuation."""
    chars: list[tuple[float, float]] = []
    for w in words:
        cs = clean(w["w"])
        for j in range(len(cs)):
            chars.append((w["t"] + w["dur"] * j / len(cs),
                          w["t"] + w["dur"] * (j + 1) / len(cs)))
    if "".join(clean(w["w"]) for w in words) != clean(text):
        raise ValueError("Character timing does not match the original script")
    out = []
    k = 0
    for c in text:
        if c.isalnum():
            out.append(chars[k])
            k += 1
        else:
            t = out[-1][1] if out else (chars[0][0] if chars else 0)
            out.append((t, t))
    return out


def cue(line: dict[str, Any], keyword: str, occurrence: int = 0) -> float:
    """Time of a spoken keyword relative to the beginning of its line."""
    key = clean(keyword)
    text = clean(line["text"])
    idx = -1
    for _ in range(occurrence + 1):
        idx = text.find(key, idx + 1)
        if idx < 0:
            raise ValueError(f'{line["id"]}: missing spoken cue {keyword}')
    times = [tm for c, tm in zip(line["text"], char_times(line["text"], line["words"])) if c.isalnum()]
    return round(float(line.get("local", 0)) + times[idx][0], 4)


def subtitle_chunks(line: dict[str, Any], max_chars: int = 20) -> list[dict[str, Any]]:
    text = line["text"]
    pieces = [p for p in re.split(r"(?<=[，。！？；])", text) if p]
    chunks: list[str] = []
    for p in pieces:
        if len(p) > max_chars:
            # Split only at natural enumeration marks; never drop characters.
            sub = [x for x in re.split(r"(?<=、)", p) if x]
        else:
            sub = [p]
        for x in sub:
            if len(x) > max_chars:
                raise ValueError(f'{line["id"]}: subtitle clause too long: {x}')
            if chunks and len(chunks[-1]) + len(x) <= max_chars and not chunks[-1].endswith(("。", "！", "？")):
                chunks[-1] += x
            else:
                chunks.append(x)
    times = char_times(text, line["words"])
    result = []
    pos = 0
    base = float(line["start"]) + float(line.get("local", 0))
    for i, ch in enumerate(chunks):
        ts = times[pos:pos + len(ch)]
        start = base + ts[0][0]
        end = base + float(line["dur"]) if i == len(chunks) - 1 else base + times[pos + len(ch)][0]
        result.append(dict(text=ch, start=round(start, 4), end=round(end, 4),
                           speaker=line["speaker"], line=line["id"],
                           chars=[[round(base + a, 4), round(base + b, 4)] for a, b in ts]))
        pos += len(ch)
    if "".join(c["text"] for c in result) != text:
        raise ValueError("Subtitle text differs from script")
    return result


def host_panels(line: dict[str, Any], shot: dict[str, Any]) -> list[dict[str, Any]]:
    """Keep both hosts together in the original dual-host frame."""
    h = line["host"]
    if h["framing"] == "dual":
        side = shot.get("host_side", "center")
        width, height = 800, 450
        x = 54 if side == "left" else (W - 54 - width if side == "right" else (W - width) // 2)
        return [dict(speaker=line["speaker"], dual=True, crop=h.get("crop", [0, 0, 1, 1]),
                     box=shot.get("host_box", [x, 936 - height, x + width, 936]))]
    side = shot.get("host_side", "left" if line["speaker"] == "cat" else "right")
    x = 54 if side == "left" else 1506
    return [dict(speaker=line["speaker"], crop=h["crop"], box=shot.get("host_box", [x, 500, x + 360, 936]))]


def intersect(a, b, pad: int = 0) -> bool:
    return a[0] < b[2] + pad and a[2] > b[0] - pad and a[1] < b[3] + pad and a[3] > b[1] - pad


def _walk_keys(value: Any):
    if isinstance(value, dict):
        for k, v in value.items():
            yield str(k)
            yield from _walk_keys(v)
    elif isinstance(value, list):
        for v in value:
            yield from _walk_keys(v)


def source_label(src: dict[str, Any]) -> str:
    return f'{src["who"]}｜{src["period"]}｜單位：{src["unit"]}'


def active_value(el: dict[str, Any], t: float) -> dict[str, Any]:
    """Return the latest explicitly cued data state."""
    state = dict(el)
    for change in el.get("changes", []):
        if t + 1e-6 >= float(change["at"]):
            state.update(change)
    return state


def draw_element(frame: Image.Image, el: dict[str, Any], t: float) -> None:
    at = float(el.get("at", 0))
    if t + 1e-6 < at or t >= float(el.get("until", 1e9)):
        return
    d = ImageDraw.Draw(frame)
    st = active_value(el, t)
    kind = el.get("kind", "text")
    x, y = int(el["x"]), int(el["y"])
    color = COLORS[st.get("color", "white")]
    if kind == "text":
        size = int(st.get("size", 64))
        if size > 132:
            raise ValueError("Overlay text exceeds 132 px")
        v13._text(d, (x, y), st["text"], size, color, anchor=el.get("anchor", "la"), stroke=4)
        if el.get("underline"):
            bb = d.textbbox((x, y), st["text"], font=v13.font(size), anchor=el.get("anchor", "la"))
            q = 1 if at == 0 else v13.ease((t - at) / .3)
            d.line((bb[0], bb[3] + 12, bb[0] + (bb[2] - bb[0]) * q, bb[3] + 12), fill=color, width=6)
    elif kind == "price_gap":
        # Two prices on a common scale; the bracket marks their difference.
        width = int(el.get("width", 900))
        maximum = float(el.get("maximum", 120))
        buy, sell = float(st["buy"]), float(st["sell"])
        label_w, value_w = 150, 170
        track = width - label_w - value_w
        rows = [("買進價", buy, YELLOW), ("賣出價", sell, CYAN)]
        for i, (label, val, col) in enumerate(rows):
            yy = y + i * 100
            v13._text(d, (x, yy + 30), label, 43, WHITE, anchor="lm")
            bx = x + label_w
            d.rounded_rectangle((bx, yy + 7, bx + track, yy + 55), radius=8, fill=(8, 13, 22, 175))
            q = 1 if at == 0 else v13.ease((t - at) / .35)
            previous = None
            for change in el.get("changes", []):
                if t + 1e-6 >= float(change["at"]):
                    previous = change
            shown = val
            if previous is not None:
                idx = el["changes"].index(previous)
                before = el if idx == 0 else {**el, **el["changes"][idx - 1]}
                key = "buy" if i == 0 else "sell"
                q2 = v13.ease((t - float(previous["at"])) / .35)
                shown = float(before[key]) + (val - float(before[key])) * q2
            else:
                shown = val * q
            bw = track * shown / maximum
            if bw > 1:
                d.rounded_rectangle((bx, yy + 7, bx + bw, yy + 55), radius=8, fill=col)
            v13._text(d, (bx + track + 22, yy + 30), f"{val:g} 元", 46, col, anchor="lm")
    elif kind == "checklist":
        for i, item in enumerate(el["items"]):
            if t + 1e-6 < float(item["at"]):
                continue
            yy = y + i * int(el.get("step", 112))
            # A check mark is informational: it marks the item just spoken.
            d.line((x, yy + 34, x + 17, yy + 51, x + 49, yy + 12), fill=(8, 13, 22, 240), width=15)
            d.line((x, yy + 34, x + 17, yy + 51, x + 49, yy + 12), fill=YELLOW, width=8)
            v13._text(d, (x + 72, yy), item["text"], int(el.get("size", 64)), WHITE, stroke=4)
    elif kind == "annotation":
        v13._draw_element(frame, el, t, dict(x=x, y=y, w=900, h=500))
    else:
        raise ValueError(f"Unknown overlay kind: {kind}")


def element_box(el: dict[str, Any], dur: float):
    samples = {float(el.get("at", 0)) + .4, min(dur - 1 / FPS, float(el.get("until", dur)) - 1 / FPS)}
    for c in el.get("changes", []):
        samples.add(float(c["at"]) + .4)
    union = None
    for t in sorted(samples):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_element(layer, el, t)
        bb = layer.getchannel("A").getbbox()
        if bb:
            union = bb if union is None else (min(union[0], bb[0]), min(union[1], bb[1]),
                                              max(union[2], bb[2]), max(union[3], bb[3]))
    return union


def identity(media: dict[str, Any]) -> set[str]:
    p = v13.resolve_media(media["path"])
    ids = {"sha256:" + v13.sha256(p)}
    src = media.get("source", "")
    if src:
        ids.add(src.split("#")[0].split("?")[0].rstrip("/"))
    for text in (p.name, src):
        m = re.search(r"mixkit[_-](\d+)|mixkit\.co/free-stock-video/[^?#]*?-(\d+)/?$", text, re.I)
        if m:
            ids.add("mixkit:" + next(g for g in m.groups() if g))
    return ids


# Independent visual records for the studio clips used by this renderer.
# Plan-local audit metadata must not be able to override these observations.
STUDIO_VISUALS = {
    "dual_dog_talks_explain.mp4": ("dog", "dual"),
    "cat_solo_explain.mp4": ("cat", "solo"),
    "dual_cat_talks_explain.mp4": ("cat", "dual"),
    "dog_solo_analyze.mp4": ("dog", "solo"),
    "cat_solo_emphasize.mp4": ("cat", "solo"),
    "dual_dog_talks_excited.mp4": ("dog", "dual"),
    "dual_cat_talks_roast.mp4": ("cat", "dual"),
    "dual_dog_talks_warn.mp4": ("dog", "dual"),
    "dog_solo_warn.mp4": ("dog", "solo"),
}
WARNING_EMOTIONS = {"serious_warning", "warning", "warn", "嚴肅提醒", "嚴肅警告"}


@lru_cache(maxsize=128)
def _cached_hash(path: str, size: int, mtime_ns: int) -> str:
    return v13.sha256(Path(path))


def _file_hash(path: Path) -> str:
    st = path.stat()
    return _cached_hash(str(path), st.st_size, st.st_mtime_ns)


def check_independent_host(ln: dict[str, Any], path: Path) -> None:
    """Reject incorrect speakers and deceptive warnings even if the plan mislabels them."""
    lid, sp = ln["id"], ln["speaker"]
    audit = ln.get("host", {})
    known: dict[str, dict[str, Any]] = {}
    for name, (speaker, framing) in STUDIO_VISUALS.items():
        known["assets/vtuber_speaker_bound_clips/" + name] = dict(speaker=speaker, framing=framing)
    for rel, meta in binding.VERIFIED_CLIP_MANIFEST.items():
        known.setdefault(rel, {}).update(meta)
    digest = _file_hash(path)
    matches = []
    for rel, meta in known.items():
        ref = v13.resolve_media(rel)
        if ref.exists() and (ref == path or (ref.stat().st_size == path.stat().st_size and _file_hash(ref) == digest)):
            matches.append((rel, meta))
    for rel, meta in matches:
        speaker = meta.get("speaker")
        if speaker in ("cat", "dog") and speaker != sp:
            raise ValueError(f"{lid}: verified clip speaker is {speaker}, not {sp}: {rel}")
        if meta.get("framing") and meta["framing"] != audit.get("framing"):
            raise ValueError(f"{lid}: verified clip framing mismatch: {rel}")
        if meta.get("mouth_state") == "closed_listening":
            raise ValueError(f"{lid}: listening clip cannot be used for a speaking line: {rel}")
        emotion = str(ln.get("emotion", ""))
        if meta.get("serious_warning_ok") is False and emotion not in binding.NON_WARNING_KEEP:
            raise ValueError(f"{lid}: smiling waving clip is forbidden for this line: {rel}")
        if emotion in meta.get("avoid_for", ()):
            raise ValueError(f"{lid}: verified clip is unsuitable for {emotion}: {rel}")
    if str(ln.get("emotion", "")) in WARNING_EMOTIONS:
        if binding.is_deceptive_warning_clip(path):
            raise ValueError(f"{lid}: waving dog cannot be used for a serious warning")
        if any(meta.get("serious_warning_ok") is False for _, meta in matches):
            raise ValueError(f"{lid}: waving dog cannot be used for a serious warning")


def is_black_frame(frame: Image.Image) -> bool:
    """Detect an almost entirely black frame, including a single transition frame."""
    a = np.asarray(frame.convert("RGB").resize((192, 108), Image.Resampling.BOX), dtype=np.float32)
    y = a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722
    return bool(y.mean() < 12 or (y < 26).mean() >= .95)


def validate(plan: dict[str, Any], check_layout: bool = True) -> dict[str, Any]:
    bad = CHAIN_KEYS.intersection(_walk_keys(plan))
    if bad:
        raise ValueError(f"Automatic host chaining is forbidden: {sorted(bad)}")
    lines = {ln["id"]: ln for ln in plan["lines"]}
    if len(lines) != len(plan["lines"]):
        raise ValueError("Duplicate line id")
    for ln in lines.values():
        lid = ln["id"]
        sp = ln["speaker"]
        if sp not in v13.VOICES:
            raise ValueError(f"{lid}: only cat and dog may host")
        voice = v13.VOICES[sp]
        if any(ln.get(k) != voice[k] for k in ("voice", "rate", "pitch")):
            raise ValueError(f"{lid}: incorrect original voice settings")
        if META.search(ln["text"]):
            raise ValueError(f"{lid}: forbidden phrasing")
        h = ln.get("host")
        if not isinstance(h, dict) or not isinstance(h.get("clip"), str):
            raise ValueError(f"{lid}: exactly one explicit host clip is required")
        path = v13.resolve_media(h["clip"])
        if not path.exists():
            raise FileNotFoundError(path)
        audit = plan.get("host_audits", {}).get(h["clip"])
        if not audit or audit.get("sha256") != v13.sha256(path):
            raise ValueError(f"{lid}: host clip lacks matching visual verification")
        if audit["speaker"] != sp or h.get("speaker") != sp:
            raise ValueError(f"{lid}: host speaker mismatch")
        if ln.get("emotion") not in audit["emotions"]:
            raise ValueError(f"{lid}: host emotion mismatch: {ln.get('emotion')}")
        if audit["framing"] != h.get("framing"):
            raise ValueError(f"{lid}: host framing mismatch")
        if h["framing"] == "dual":
            listener = "dog" if sp == "cat" else "cat"
            if audit.get("listener") != listener or audit.get("listener_state") != "calm_listening":
                raise ValueError(f"{lid}: dual shot listener is not verified")
        if audit.get("verified_visually") is not True:
            raise ValueError(f"{lid}: host clip has not been visually verified")
        check_independent_host(ln, path)
        if ln.get("emotion") == "serious_warning" and path.name == "dog_solo_warn.mp4":
            raise ValueError(f"{lid}: waving dog cannot be used for a serious warning")
        if META.search(h["clip"]):
            raise ValueError(f"{lid}: removed presenter")
        char_times(ln["text"], ln["words"])

    seen: dict[str, str] = {}
    cursor = 0.0
    report = []
    previous_category = None
    for s in plan["shots"]:
        sid = s["id"]
        if s["line"] not in lines:
            raise ValueError(f"{sid}: unknown line")
        ln = lines[s["line"]]
        dur = float(s["dur"])
        if not 2 - 1e-6 <= dur <= 5 + 1e-6:
            raise ValueError(f"{sid}: background shot must be 2–5 seconds, got {dur}")
        if abs(float(s["start"]) - cursor) > .002:
            raise ValueError(f"{sid}: timeline gap or overlap")
        cursor += dur
        if s["start"] < ln["start"] - .002 or s["start"] + dur > ln["start"] + ln["dur"] + .002:
            raise ValueError(f"{sid}: shot crosses its spoken line")
        photo_check = dict(s)
        photo_check["media_options"] = [s[key] for key in ("media", "media2") if s.get(key)]
        for key in ("media", "media2"):
            if s.get(key):
                photo_check[key] = s[key]["path"]
        v13.reject_photo_motion(photo_check)
        media = [s["media"]] + ([s["media2"]] if s.get("media2") else [])
        if s.get("layout") not in {"full", "split"}:
            raise ValueError(f"{sid}: unknown layout")
        if s["layout"] == "split" and len(media) != 2:
            raise ValueError("Split layout requires two media")
        for m in media:
            p = v13.resolve_media(m["path"])
            if not p.exists():
                raise FileNotFoundError(p)
            for ident in identity(m):
                if ident in seen:
                    raise ValueError(f"{sid}: duplicate media also used in {seen[ident]}")
                seen[ident] = sid
            if not v13.is_photo(p):
                if float(m.get("offset", 0)) + dur > v13.probe_duration(p) + .002:
                    raise ValueError(f"{sid}: footage too short; looping forbidden")
        if s.get("category") and s.get("category") == previous_category:
            raise ValueError(f"{sid}: adjacent shots use the same visual category")
        previous_category = s.get("category")
        if s.get("transition", "cut") not in {"cut", "wipe", "dissolve"}:
            raise ValueError(f"{sid}: unsupported transition")

        obstacles = []
        for panel in host_panels(ln, s):
            x0, y0, x1, y1 = panel["box"]
            obstacles.append(("host", (x0, y0, x1, y1)))
        for box in s.get("subject_boxes", []):
            obstacles.append(("subject", (box[0] * W, box[1] * H, box[2] * W, box[3] * H)))
        for a in range(len(obstacles)):
            for b in range(a + 1, len(obstacles)):
                if obstacles[a][0] != obstacles[b][0] and intersect(obstacles[a][1], obstacles[b][1], 8):
                    raise ValueError(f"{sid}: host overlaps footage subject")

        elements = s.get("elements", [])
        numeric = False
        boxes = []
        for el in elements:
            visible = [str(el.get("text", ""))] + [str(c.get("text", "")) for c in el.get("changes", [])]
            visible += [str(i["text"]) for i in el.get("items", [])]
            if any(META.search(v) for v in visible):
                raise ValueError(f"{sid}: forbidden overlay phrasing")
            if el.get("kind") == "price_gap" or any(re.search(r"\d", v) for v in visible):
                numeric = True
            for event in [el] + el.get("changes", []) + el.get("items", []):
                if "cue" in event:
                    expected = ln["start"] + cue(ln, event["cue"], int(event.get("occurrence", 0))) - s["start"]
                    if abs(float(event["at"]) - expected) > 1 / FPS + .001:
                        raise ValueError(f'{sid}: overlay is out of sync with {event["cue"]}')
            for event in [el] + el.get("changes", []) + el.get("items", []):
                if "at" in event and not -1e-6 <= float(event["at"]) < dur:
                    raise ValueError(f"{sid}: overlay event outside shot at {event['at']}s")
                if "until" in event and float(event["until"]) <= float(event.get("at", 0)):
                    raise ValueError(f"{sid}: overlay ends before it starts")
            if check_layout:
                bb = element_box(el, dur)
                if bb:
                    boxes.append((el.get("kind", "text"), bb, el))
        if numeric and not s.get("source"):
            raise ValueError(f"{sid}: numeric overlay requires source, period and unit")
        if s.get("source"):
            src = s["source"]
            if not all(src.get(k) for k in ("who", "period", "unit")):
                raise ValueError(f"{sid}: incomplete source label")
            if check_layout:
                sx, sy = s["source_pos"]
                bb = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox(
                    (sx, sy), source_label(src), font=v13.font(28), stroke_width=3)
                boxes.append(("source", bb, {"at": 0}))
        if check_layout:
            for kind, bb, el in boxes:
                if bb[0] < 30 or bb[1] < 55 or bb[2] > W - 30 or bb[3] > SUBTITLE_TOP - 28:
                    raise ValueError(f"{sid}: {kind} leaves safe area: {bb}")
                for name, ob in obstacles:
                    if intersect(bb, ob, 8):
                        raise ValueError(f"{sid}: {kind} overlaps {name}: {bb} / {ob}")
            for i, (ka, a, ea) in enumerate(boxes):
                for kb, b, eb in boxes[i + 1:]:
                    simultaneous = max(float(ea.get("at", 0)), float(eb.get("at", 0))) < min(
                        float(ea.get("until", dur)), float(eb.get("until", dur)))
                    if simultaneous and intersect(a, b, 4):
                        raise ValueError(f"{sid}: overlapping overlays {ka} {a} and {kb} {b}")
        report.append(dict(id=sid, overlays=[dict(kind=k, box=list(bb)) for k, bb, _ in boxes]))
    for ln in lines.values():
        own = [s for s in plan["shots"] if s["line"] == ln["id"]]
        if not own or abs(own[0]["start"] - ln["start"]) > .002:
            raise ValueError(f'{ln["id"]}: missing opening shot')
        if abs(sum(s["dur"] for s in own) - ln["dur"]) > .002:
            raise ValueError(f'{ln["id"]}: incomplete line coverage')
    subs = plan.get("subtitles", [])
    if "".join(q["text"] for q in subs) != "".join(ln["text"] for ln in plan["lines"]):
        raise ValueError("Burned subtitles must exactly match the script")
    for q in subs:
        ln = lines.get(q.get("line"))
        if ln is None or q.get("speaker") != ln["speaker"]:
            raise ValueError("Subtitle speaker differs from its spoken line")
    return dict(duration=round(cursor, 4), shots=report)


@lru_cache(maxsize=3)
def _host_frames(path: str, crop: tuple[float, ...], size: tuple[int, int]) -> tuple[bytes, ...]:
    x, y, w, h = crop
    vf = f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale={size[0]}:{size[1]},setsar=1,fps={FPS}"
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-threads", "2", "-i", path,
                                   "-an", "-vf", vf, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    n = size[0] * size[1] * 3
    if len(raw) < n:
        raise RuntimeError(f"Cannot decode host: {path}")
    return tuple(raw[i:i + n] for i in range(0, len(raw) - n + 1, n))


def host_index(frame: int, count: int) -> int:
    if count <= 1:
        return 0
    cycle = 2 * count - 2
    k = frame % cycle
    return k if k < count else cycle - k


def _fit_panel(panel: dict[str, Any], source: Path) -> tuple[int, int, int, int]:
    """Fit inside the reserved box without stretching the character."""
    x0, y0, x1, y1 = panel["box"]
    pr = json.loads(_probe_size(str(source)))
    sw, sh = pr
    cw, ch = panel["crop"][2] * sw, panel["crop"][3] * sh
    scale = min((x1 - x0) / cw, (y1 - y0) / ch)
    w, h = int(round(cw * scale / 2)) * 2, int(round(ch * scale / 2)) * 2
    # Anchor to the bottom and to the outer edge.
    nx = x0 + (x1 - x0 - w) // 2 if panel.get("dual") else (x0 if x0 < W / 2 else x1 - w)
    return nx, y1 - h, nx + w, y1


@lru_cache(maxsize=32)
def _probe_size(path: str) -> str:
    p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                           "-show_entries", "stream=width,height", "-of", "json", path]))
    s = p["streams"][0]
    return json.dumps([s["width"], s["height"]])


def _background_readers(s: dict[str, Any], offset_extra: float = 0) -> list:
    readers = []
    media = [s["media"], s["media2"]] if s["layout"] == "split" else [s["media"]]
    size = (956, 1080) if s["layout"] == "split" else (W, H)
    for m in media:
        readers.append(v13.FrameReader(m["path"], float(s["dur"]),
                                       float(m.get("offset", 0)) + offset_extra,
                                       size=size, focus=float(m.get("focus", .5))))
    return readers


def _background(s: dict[str, Any], readers: list) -> Image.Image:
    if s["layout"] == "split":
        im = Image.new("RGBA", (W, H), (245, 245, 240, 255))
        im.paste(readers[0].read(), (0, 0))
        im.paste(readers[1].read(), (964, 0))
        return im
    return readers[0].read().convert("RGBA")


def transition_frame(a: Image.Image, b: Image.Image, progress: float, kind: str) -> Image.Image:
    """Normalized transition between two visible backgrounds; never fades to black."""
    if progress <= 0:
        return a.copy()
    if progress >= 1:
        return b.copy()
    q = progress * progress * (3 - 2 * progress)
    if kind == "dissolve":
        return Image.blend(a, b, q)
    if kind == "wipe":
        # Soft directional wipe adapted from the GL Transitions formulation.
        x = np.linspace(0, 1, W, dtype=np.float32)[None, :]
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        pos = .85 * x + .15 * y
        soft = .12
        edge = q * (1 + 2 * soft) - soft
        mask = np.clip((edge - pos) / soft + .5, 0, 1)
        mask = mask * mask * (3 - 2 * mask)
        return Image.composite(b, a, Image.fromarray((mask * 255).astype(np.uint8), "L"))
    return b.copy()


@lru_cache(maxsize=16)
def _local_shade(box: tuple[int, int, int, int]) -> Image.Image:
    """Static, feathered contrast backing around informational text only."""
    mask = Image.new("L", (W // 4, H // 4), 0)
    d = ImageDraw.Draw(mask)
    x0, y0, x1, y1 = box
    d.rounded_rectangle(((x0 - 24) / 4, (y0 - 20) / 4, (x1 + 24) / 4, (y1 + 20) / 4),
                        radius=12, fill=165)
    from PIL import ImageFilter
    mask = mask.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.Resampling.BILINEAR)
    layer = Image.new("RGBA", (W, H), (8, 13, 22, 0))
    layer.putalpha(mask)
    return layer


def draw_subtitle(frame: Image.Image, subs: list[dict[str, Any]], t: float) -> None:
    d = ImageDraw.Draw(frame)
    d.rectangle((0, SUBTITLE_TOP, W, H), fill=(8, 12, 20, 255))
    current = next((q for q in subs if q["start"] <= t < q["end"]), None)
    if current is None:
        return
    text = current["text"]
    size = 56
    f = v13.font(size)
    widths = [d.textlength(c, font=f) for c in text]
    while sum(widths) > W - 180 and size > 36:
        size -= 2
        f = v13.font(size)
        widths = [d.textlength(c, font=f) for c in text]
    x = (W - sum(widths)) / 2
    color = CYAN if current["speaker"] == "cat" else YELLOW
    y = (SUBTITLE_TOP + H) / 2
    for c, width, tm in zip(text, widths, current["chars"]):
        fill = color if t + 1e-6 >= tm[0] else WHITE
        d.text((x, y), c, font=f, fill=fill, anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0, 255))
        x += width


def render_shot(plan: dict[str, Any], index: int, work: Path, preview: bool = False) -> Path:
    s = plan["shots"][index]
    ln = next(l for l in plan["lines"] if l["id"] == s["line"])
    n = round(float(s["dur"]) * FPS)
    readers = []
    enc = None
    work.mkdir(parents=True, exist_ok=True)
    out = work / f'{s["id"]}.mp4'
    try:
        readers = _background_readers(s)
        host_path = v13.resolve_media(ln["host"]["clip"])
        panels = []
        for p in host_panels(ln, s):
            box = _fit_panel(p, host_path)
            size = (box[2] - box[0], box[3] - box[1])
            frames = _host_frames(str(host_path), tuple(p["crop"]), size)
            mask = Image.new("L", size, 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=20, fill=255)
            panels.append((p, box, frames, mask))

        transition = s.get("transition", "cut") if index else "cut"
        trans_n = 6 if transition != "cut" else 0
        prev_frame = None
        prev_readers = []
        prev = plan["shots"][index - 1] if index else None
        if trans_n and prev is not None:
            # Continue the preceding footage during the transition when enough remains.
            pm = [prev["media"]] + ([prev["media2"]] if prev["layout"] == "split" else [])
            can_continue = all(v13.is_photo(v13.resolve_media(m["path"])) or
                               float(m.get("offset", 0)) + float(prev["dur"]) + .3 <=
                               v13.probe_duration(v13.resolve_media(m["path"])) for m in pm)
            offset = float(prev["dur"]) if can_continue else max(0, float(prev["dur"]) - 1 / FPS)
            prev_readers = _background_readers(prev, offset)
            readers.extend(prev_readers)
            prev_frame = _background(prev, prev_readers)

        shade = None
        if s.get("shade_box") and s["layout"] == "split":
            # Shade each half separately so the gap between labels stays visible.
            shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for left, right in ((0, 960), (960, W)):
                boxes = [element_box(el, float(s["dur"])) for el in s.get("elements", [])
                         if left <= el["x"] - (1 if el.get("anchor", "la")[0] == "r" else 0) < right]
                boxes = [b for b in boxes if b]
                if boxes:
                    b = (max(left, min(q[0] for q in boxes)), min(q[1] for q in boxes),
                         min(right, max(q[2] for q in boxes)), max(q[3] for q in boxes))
                    shade.alpha_composite(_local_shade(b))
        elif s.get("shade_box"):
            shade = _local_shade(tuple(s["shade_box"]))
        if not preview:
            enc = subprocess.Popen([
                "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "2",
                "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
        wanted = {0, n // 3, (2 * n) // 3, n - 1}
        for i in range(n):
            t = i / FPS
            absolute = float(s["start"]) + t
            frame = _background(s, readers)
            if prev_frame is not None and i < trans_n:
                if i > 0:
                    try:
                        prev_frame = _background(prev, prev_readers)
                    except RuntimeError:
                        pass  # Previous source ended; retain its last visible frame briefly.
                frame = transition_frame(prev_frame, frame, (i + 1) / (trans_n + 1), transition)
            visible_background = frame
            if shade is not None:
                starts = [float(el.get("at", 0)) for el in s.get("elements", [])]
                if not starts or t + 1e-6 >= min(starts):
                    frame.alpha_composite(shade)
            host_frame = round((absolute - float(ln["start"])) * FPS)
            for p, box, frames, mask in panels:
                size = (box[2] - box[0], box[3] - box[1])
                im = Image.frombytes("RGB", size, frames[host_index(host_frame, len(frames))])
                frame.paste(im, (box[0], box[1]), mask)
                d = ImageDraw.Draw(frame)
                speaking = p["speaker"] == ln["speaker"]
                col = (CYAN if p["speaker"] == "cat" else YELLOW) if speaking else (205, 210, 216, 255)
                d.rounded_rectangle((box[0], box[1], box[2] - 1, box[3] - 1), radius=20,
                                    outline=col, width=4 if speaking else 2)
                labels = []
                if p.get("dual"):
                    for who, frac in (("cat", .27), ("dog", .72)):
                        labels.append((who, box[0] + (box[2] - box[0]) * frac))
                else:
                    labels.append((p["speaker"], (box[0] + box[2]) / 2))
                for who, cx in labels:
                    active = who == ln["speaker"]
                    lc = (CYAN if who == "cat" else YELLOW) if active else (205, 210, 216, 255)
                    name = "以太喵" if who == "cat" else "比特汪"
                    if p.get("dual"):
                        name += "・說話中" if active else "・聆聽中"
                    tw = d.textlength(name, font=v13.font(27))
                    lx = cx - tw / 2
                    d.rounded_rectangle((lx - 14, box[3] - 45, lx + tw + 14, box[3] - 7),
                                        radius=8, fill=(8, 13, 22, 230))
                    d.text((cx, box[3] - 26), name, font=v13.font(27), fill=lc, anchor="mm")
            for el in s.get("elements", []):
                draw_element(frame, el, t)
            d = ImageDraw.Draw(frame)
            if s.get("source"):
                numeric_starts = [float(el.get("at", 0)) for el in s.get("elements", [])
                                  if el.get("kind") == "price_gap" or re.search(r"\d", str(el.get("text", "")))]
                if not numeric_starts or t + 1e-6 >= min(numeric_starts):
                    v13._text(d, tuple(s["source_pos"]), source_label(s["source"]), 28, WHITE, stroke=3)
            credits = [m.get("credit", "") for m in ([s["media"], s["media2"]] if s.get("media2") else [s["media"]])]
            credit = "；".join(dict.fromkeys(c for c in credits if c))
            if credit:
                v13._text(d, (W - 40, 20), credit, 23, WHITE, anchor="ra", stroke=2)
            draw_subtitle(frame, plan["subtitles"], absolute)
            rgb = frame.convert("RGB")
            if is_black_frame(visible_background) or is_black_frame(rgb):
                raise RuntimeError(f'{s["id"]}: black frame at local frame {i} ({absolute:.3f}s)')
            if enc is not None:
                enc.stdin.write(rgb.tobytes())
            if preview and i in wanted:
                rgb.save(work / f'{s["id"]}_{i:04d}.jpg', quality=91)
        if enc is not None:
            enc.stdin.close()
            if enc.wait() != 0:
                raise RuntimeError(f'{s["id"]}: encoding failed')
        return out
    finally:
        for r in readers:
            r.close()
        if enc is not None and enc.poll() is None:
            enc.kill()
            enc.wait()


def render(plan: dict[str, Any], work: Path, preview: bool = False, workers: int = 2,
           selected: set[str] | None = None) -> list[Path]:
    report = validate(plan)
    work.mkdir(parents=True, exist_ok=True)
    (work / "layout_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    indices = [i for i, s in enumerate(plan["shots"]) if not selected or s["id"] in selected]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(lambda i: render_shot(plan, i, work, preview), indices))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", type=Path)
    ap.add_argument("work", type=Path)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    plan = json.loads(args.plan.read_text())
    render(plan, args.work, args.preview, selected=set(args.only) if args.only else None)


if __name__ == "__main__":
    main()
