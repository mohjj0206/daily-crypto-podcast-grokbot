#!/usr/bin/env python3
"""Cycle 15 experimental renderer, v2.15.

Persistent, speech-cued side graphics continue across background cuts.
Full-frame footage, corner hosts, 18% subtitle-safe area, and one render path
for sample and formal builds. v2.12 remains the default baseline.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import re
import subprocess
import wave
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from video_engine_v2 import evolution_templates_v14 as v14

v13 = v14.v13
VERSION = "2.15"
STATUS = "experimental"
DEFAULT_BASELINE = "2.12"
FPS, W, H = 30, 1920, 1080
SAFE_BOTTOM = int(H * (1 - .18))  # 885
MAX_CARD = .25
MAX_HOST = .20
WHITE, YELLOW, CYAN, RED = v13.WHITE, v13.YELLOW, v13.CYAN, v13.RED
COLORS = dict(v13.COLORS)
COLORS["green"] = (130, 235, 160, 255)
MATERIAL_LABELS = {
    "stock_video": "示意影片",
    "photo": "示意圖片",
    "ai_video": "AI示意影片",
    "evidence": None,
}
INTERNAL = re.compile(r"先講結論|注意聽|回顧一下|鉤子|听到了嗎|聽到了嗎|老莫|laomo|衝突開場|逗哏捧哏|\bEP\s*\d+", re.I)


def area(b) -> float:
    return max(0, b[2] - b[0]) * max(0, b[3] - b[1])


def covers_center(b) -> bool:
    return b[0] <= W / 2 <= b[2] and b[1] <= H * .475 <= b[3]


def line_time(lines: dict, ref: dict, default_end: bool = False) -> float:
    lid = ref.get("line")
    if lid not in lines:
        raise ValueError(f"Unknown cue line: {lid}")
    ln = lines[lid]
    if ref.get("end"):
        return round(float(ln["start"]) + float(ln["dur"]), 4)
    if ref.get("start"):
        if abs(float(ln["start"])) > 1e-6:
            raise ValueError("Only the opening frame may show a graphic before speech")
        return 0.0
    if "cue" not in ref:
        if default_end:
            return round(float(ln["start"]) + float(ln["dur"]), 4)
        raise ValueError(f"Graphic event requires a spoken cue: {ref}")
    t = float(ln["start"]) + v14.cue(ln, ref["cue"], int(ref.get("occurrence", 0)))
    # Quantize upward so a graphic never appears before its spoken word.
    return math.ceil(t * FPS - 1e-5) / FPS


def compile_plan(plan: dict[str, Any]) -> dict[str, Any]:
    """Resolve every visual and sound event from the recorded speech."""
    p = copy.deepcopy(plan)
    lines = {l["id"]: l for l in p["lines"]}
    for panel in p.get("panels", []):
        panel["start"] = line_time(lines, panel["from"])
        panel["end"] = line_time(lines, panel["to"], default_end=True)
        if panel["end"] <= panel["start"]:
            raise ValueError(f'{panel["id"]}: invalid panel interval')
        prev = -1.0
        for row in panel["rows"]:
            row["at"] = line_time(lines, row)
            if row["at"] + 1e-6 < panel["start"] or row["at"] >= panel["end"]:
                raise ValueError(f'{panel["id"]}: row outside panel: {row.get("text")}')
            if row["at"] + 1e-6 < prev:
                raise ValueError(f'{panel["id"]}: rows are not chronological')
            prev = row["at"]
    for ev in p.get("sounds", []):
        if ev.get("after_speech"):
            ln = lines[ev["line"]]
            ev["t"] = float(ln["start"]) + float(ln.get("local", 0)) + float(ln["speech_dur"])
        else:
            ev["t"] = line_time(lines, ev)
    subs = []
    for ln in p["lines"]:
        subs.extend(v14.subtitle_chunks(ln, max_chars=20))
        ln_subs = [s for s in subs if s["line"] == ln["id"]]
        # Keep the complete current phrase visible during short pauses.
        if ln_subs:
            ln_subs[0]["start"] = float(ln["start"])
            ln_subs[-1]["end"] = float(ln["start"]) + float(ln["dur"])
    p["subtitles"] = subs
    return p


def panel_for_shot(panel: dict, shot: dict) -> dict:
    """Keep content and timing across cuts while avoiding the new shot's subject."""
    box = shot.get("panel_boxes", {}).get(panel["id"])
    style = shot.get("panel_styles", {}).get(panel["id"])
    if box is None and style is None:
        return panel
    result = dict(panel)
    if box is not None:
        result["box"] = list(box)
    if style is not None:
        result["style"] = style
    return result


def host_layout(ln: dict, shot: dict) -> tuple[dict, tuple[int, int, int, int]]:
    h = ln["host"]
    corner = shot.get("host_corner", "lower_left" if ln["speaker"] == "cat" else "lower_right")
    if corner not in {"lower_left", "lower_right", "upper_left", "upper_right"}:
        raise ValueError(f'{shot["id"]}: host must be in a corner')
    path = v13.resolve_media(h["clip"])
    sw, sh = json.loads(v14._probe_size(str(path)))
    crop = h.get("crop", [0, 0, 1, 1])
    ratio = (crop[2] * sw) / (crop[3] * sh)
    dual = h["framing"] == "dual"
    if dual:
        height = 344
        width = int(round(height * ratio / 2) * 2)
    else:
        height = 440
        width = int(round(height * ratio / 2) * 2)
    scale = float(shot.get("host_scale", 1.0))
    if not .7 <= scale <= 1.0:
        raise ValueError(f'{shot["id"]}: host_scale must be between 0.7 and 1.0')
    if scale != 1.0:
        height = int(round(height * scale / 2) * 2)
        width = int(round(width * scale / 2) * 2)
    x = 36 if corner.endswith("left") else W - 36 - width
    y = 78 if corner.startswith("upper") else SAFE_BOTTOM - 18 - height
    box = (int(x), int(y), int(x + width), int(y + height))
    return dict(speaker=ln["speaker"], dual=dual, crop=crop, box=list(box)), box


def relevance(shot: dict) -> int:
    """Hub §30 four-dimensional relevance: subject <=2, action/emotion/context <=1 each."""
    n = shot.get("narration_tags", {})
    m = shot["media"].get("tags", {})
    def hits(k):
        return len(set(n.get(k, [])) & set(m.get(k, [])))
    subject = min(2, hits("subjects"))
    if subject == 0:
        return min(2, sum(min(1, hits(k)) for k in ("actions", "emotions", "contexts")))
    return subject + sum(min(1, hits(k)) for k in ("actions", "emotions", "contexts"))


def xywh(b):
    return None if b is None else [int(b[0]), int(b[1]), int(b[2] - b[0]), int(b[3] - b[1])]


def validate(plan: dict) -> dict:
    p = plan
    validate_review_guards(p)
    bad = v14.CHAIN_KEYS.intersection(v14._walk_keys(p))
    if bad:
        raise ValueError(f"Automatic host chaining is forbidden: {sorted(bad)}")
    lines = {l["id"]: l for l in p["lines"]}
    base = copy.deepcopy(p)
    hosts = {}
    for s, b in zip(p["shots"], base["shots"]):
        ln = lines[s["line"]]
        panel, box = host_layout(ln, s)
        hosts[s["id"]] = box
        b["host_box"] = list(box)
        b["elements"] = []
        b.pop("source", None)
        if s.get("layout") != "full":
            raise ValueError(f'{s["id"]}: background material must be full-frame')
    v14.validate(base, check_layout=True)

    scenes = []
    scores = []
    for s in p["shots"]:
        sid = s["id"]
        m = s["media"]
        kind = m.get("material_kind")
        if kind not in MATERIAL_LABELS:
            raise ValueError(f"{sid}: missing or invalid material label")
        if not m.get("credit") or not m.get("license") or not m.get("source"):
            raise ValueError(f"{sid}: material needs credit, source and license")
        if kind != "evidence" and s.get("evidence_claim"):
            raise ValueError(f"{sid}: illustrative material cannot be evidence")
        photo = v13.is_photo(v13.resolve_media(m["path"]))
        if photo != (kind == "photo") and kind != "evidence":
            raise ValueError(f"{sid}: material label does not match file type")
        sc = relevance(s)
        if sc < 3:
            raise ValueError(f"{sid}: B-roll relevance {sc} is below 3")
        scores.append(sc)

        hb = hosts[sid]
        if area(hb) / (W * H) > MAX_HOST:
            raise ValueError(f"{sid}: host exceeds 20%")
        subjects = [[a * W, b * H, c * W, d * H] for a, b, c, d in s.get("subject_boxes", [])]
        if not subjects:
            raise ValueError(f"{sid}: declare the footage subject area")
        for sub in subjects:
            if v14.intersect(hb, sub):
                raise ValueError(f"{sid}: host overlaps footage subject: {hb} / {sub}")

        s0, s1 = float(s["start"]), float(s["start"]) + float(s["dur"])
        active = [q for q in p.get("panels", []) if round(q["start"] * FPS) < round(s1 * FPS) and round(q["end"] * FPS) > round(s0 * FPS)]
        active = [panel_for_shot(q, s) for q in active]
        for q in active:
            b = q["box"]
            if b[0] < 24 or b[1] < 66 or b[2] > W - 24 or b[3] > SAFE_BOTTOM:
                raise ValueError(f'{sid}: panel {q["id"]} leaves safe area: {b}')
            if area(b) / (W * H) > MAX_CARD:
                raise ValueError(f'{sid}: panel {q["id"]} exceeds 25%')
            if covers_center(b):
                raise ValueError(f'{sid}: panel {q["id"]} covers center subject area')
            for sub in subjects:
                if v14.intersect(b, sub):
                    raise ValueError(f'{sid}: panel {q["id"]} overlaps footage subject: {b} / {sub}')
            if v14.intersect(b, hb, 8):
                raise ValueError(f'{sid}: panel {q["id"]} overlaps host: {b} / {hb}')
        boundaries = sorted(set([s0, s1] + [t for q in active for t in (q["start"], q["end"]) if s0 < t < s1]))
        for a, btm in zip(boundaries, boundaries[1:]):
            now = [q for q in active if q["start"] <= a + 1e-6 and q["end"] > a + 1e-6]
            for i in range(len(now)):
                for j in range(i + 1, len(now)):
                    if v14.intersect(now[i]["box"], now[j]["box"], 4):
                        raise ValueError(f'{sid}: overlapping panels')
            union = None
            if now:
                union = [min(q["box"][0] for q in now), min(q["box"][1] for q in now),
                         max(q["box"][2] for q in now), max(q["box"][3] for q in now)]
                # Separate left/right panels may have a union spanning the center;
                # check the combined area rather than rejecting the empty gap.
                combined = sum(area(q["box"]) for q in now) / (W * H)
                if combined > MAX_CARD:
                    raise ValueError(f"{sid}: combined cards exceed 25%")
            scenes.append(dict(scene=sid, kind="broll", start=round(a, 4), end=round(btm, 4),
                               material_rect=[0, 0, W, H],
                               card_rect=xywh(union) if len(now) == 1 else (xywh(now[0]["box"]) if now else None),
                               card_rects=[xywh(q["box"]) for q in now],
                               host_rect=xywh(hb), relevance=sc))
    known = {q["id"]: q for q in p.get("panels", [])}
    for s in p["shots"]:
        for pid in s.get("panel_boxes", {}):
            if pid not in known:
                raise ValueError(f'{s["id"]}: unknown panel override {pid}')
            q = panel_for_shot(known[pid], s)
            draw_panel(q, max(q["start"], q["end"] - 1 / FPS))
    avg = sum(scores) / max(1, len(scores))
    if avg < 3.5:
        raise ValueError(f"Average B-roll relevance {avg:.2f} is below 3.5")
    if sum(sc == 3 for sc in scores) / max(1, len(scores)) > .40:
        raise ValueError("Too many weakly related B-roll shots")
    total = sum(float(s["dur"]) for s in p["shots"])
    still = sum(float(s["dur"]) for s in p["shots"] if v13.is_photo(v13.resolve_media(s["media"]["path"])))
    if total and still / total > .30:
        raise ValueError("Static photos exceed 30% of the video")

    for q in p.get("panels", []):
        texts = [str(q.get("title", ""))] 
        for r in q["rows"]:
            texts += [str(r.get("text", "")), str(r.get("value", ""))]
        if any(INTERNAL.search(t) for t in texts):
            raise ValueError(f'{q["id"]}: internal or forbidden phrasing')
        visible_data = texts + [str(r.get("units", "")) for r in q["rows"]]
        if any(re.search(r"\d", t) for t in visible_data):
            src = q.get("source") or {}
            if not all(src.get(k) for k in ("who", "period", "unit")):
                raise ValueError(f'{q["id"]}: numeric panel needs source, period and unit')
        draw_panel(q, max(q["start"], q["end"] - 1 / FPS))
        check_calculations(q)
    for ln in p["lines"]:
        if INTERNAL.search(ln["text"]):
            raise ValueError(f'{ln["id"]}: internal or forbidden phrasing')
    return dict(duration=round(total, 4), relevance_average=round(avg, 3),
                photo_ratio=round(still / total, 4) if total else 0,
                layout_evidence=dict(width=W, height=H, scenes=scenes))


def check_calculations(panel: dict) -> None:
    """Verify declared arithmetic rather than trusting displayed numbers."""
    for r in panel["rows"]:
        c = r.get("calculation")
        if not c:
            continue
        a, b, op = float(c["a"]), float(c["b"]), c["op"]
        if op == "/":
            v = a / b
        elif op == "+":
            v = a + b
        elif op == "-":
            v = a - b
        elif op == "*":
            v = a * b
        else:
            raise ValueError(f"Unsupported calculation operator: {op}")
        if abs(v - float(c["result"])) > float(c.get("tolerance", 1e-6)):
            raise ValueError(f'{panel["id"]}: incorrect calculation in {r.get("text")}: {v}')
        shown = str(r.get("value", "")).replace(",", "")
        nums = re.findall(r"\d+(?:\.\d+)?", shown)
        if not nums or abs(float(nums[0]) - float(c["result"])) > 1e-6:
            raise ValueError(f'{panel["id"]}: displayed value differs from calculation: {r}')
        if "units" in r and int(r["units"]) != int(round(float(c["result"]))):
            raise ValueError(f'{panel["id"]}: unit count differs from calculation')


def _fit_font(d, text: str, size: int, max_width: float, minimum: int = 24):
    while size > minimum and d.textlength(text, font=v13.font(size)) > max_width:
        size -= 2
    if d.textlength(text, font=v13.font(size)) > max_width:
        raise ValueError(f"Text does not fit in panel: {text}")
    return v13.font(size)


def draw_summary_card(panel: dict, t: float) -> Image.Image:
    """Compact, readable summary for footage that leaves only a peripheral area free."""
    x0, y0, x1, y1 = [int(v) for v in panel["box"]]
    w, h = x1 - x0, y1 - y0
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=18, fill=(10, 18, 32, 222),
                        outline=(255, 255, 255, 90), width=2)
    pad = 22
    rows = panel["rows"]
    count_row = next((r for r in rows if "units" in r), None)
    footer_h = 70 if panel.get("source") else 12
    marks_h = 42 if count_row is not None else 0
    top = 12
    rh = (h - top - footer_h - marks_h) / max(1, len(rows))
    if rh < 42:
        raise ValueError(f'{panel["id"]}: compact summary is too short')
    for i, r in enumerate(rows):
        if t + 1e-6 < r["at"]:
            continue
        mid = top + i * rh + rh / 2
        value = str(r.get("value", ""))
        vf = _fit_font(d, value, 40, (w - 2 * pad) * .42, minimum=28)
        vw = d.textlength(value, font=vf)
        tf = _fit_font(d, str(r.get("compact_text", r.get("text", ""))), 32,
                       w - 2 * pad - vw - 16, minimum=24)
        d.text((pad, mid), str(r.get("compact_text", r.get("text", ""))), font=tf,
               fill=WHITE, anchor="lm")
        d.text((w - pad, mid), value, font=vf, fill=COLORS[r.get("color", "yellow")], anchor="rm")
    if count_row is not None and t + 1e-6 >= count_row["at"]:
        count = int(count_row["units"])
        maximum = int(count_row.get("maximum", count))
        per = int(panel.get("summary_per_row", 15))
        nlines = math.ceil(maximum / per)
        gap = 5
        cell = (w - 2 * pad - gap * (per - 1)) / per
        ch = (marks_h - 10 - gap * (nlines - 1)) / nlines
        if cell < 6 or ch < 6:
            raise ValueError(f'{panel["id"]}: compact unit marks overflow')
        elapsed = t - count_row["at"]
        shown = count if count_row["at"] <= 1e-6 or elapsed >= .32 else int(count * v13.ease(elapsed / .32))
        # Show the first unit together with the spoken quantity.
        shown = max(1, shown) if count else 0
        uy = top + len(rows) * rh + 2
        for k in range(shown):
            col = COLORS[count_row.get("color", "yellow")]
            if count_row.get("second_group") is not None and k >= int(count_row["second_group"]):
                col = COLORS[count_row.get("second_color", "cyan")]
            ux = pad + (k % per) * (cell + gap)
            yy = uy + (k // per) * (ch + gap)
            d.rounded_rectangle((ux, yy, ux + cell, yy + ch), radius=3, fill=col)
    if panel.get("source"):
        src = panel["source"]
        lines = [str(src["who"]), f'{src.get("period", "")}｜單位：{src["unit"]}']
        # Prefer the complete original source label on one line when it fits.
        full = v14.source_label(src)
        if d.textlength(full, font=v13.font(20)) <= w - 2 * pad:
            lines = [full]
        d.line((pad, h - footer_h + 2, w - pad, h - footer_h + 2), fill=(255, 255, 255, 55), width=1)
        for i, text in enumerate(lines):
            f = _fit_font(d, text, 21, w - 2 * pad, minimum=18)
            d.text((pad, h - footer_h + 12 + i * 28), text, font=f, fill=(225, 230, 238, 255), anchor="lt")
    return im


def draw_panel(panel: dict, t: float) -> Image.Image:
    """Draw one side panel. A shared numeric signal drives its value and unit marks."""
    if panel.get("style") == "summary":
        return draw_summary_card(panel, t)
    x0, y0, x1, y1 = [int(v) for v in panel["box"]]
    w, h = x1 - x0, y1 - y0
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    style = panel.get("style", "card")
    if style == "card":
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=22, fill=(10, 18, 32, 194),
                            outline=(255, 255, 255, 65), width=2)
    else:
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=18, fill=(8, 13, 22, 112))
    pad = 28
    y = 20
    footer = 54 if panel.get("source") else 14

    rows = panel["rows"]
    # A row marked "replace" starts a new page within the same persistent panel.
    visible = [i for i, r in enumerate(rows) if t + 1e-6 >= r["at"]]
    page_start = 0
    for i in visible:
        if rows[i].get("replace"):
            page_start = i
    page_end = len(rows)
    for i in range(page_start + 1, len(rows)):
        if rows[i].get("replace"):
            page_end = i
            break
    page = rows[page_start:page_end]
    title = panel.get("title", "")
    for r in page:
        if r.get("replace") and r.get("page_title"):
            title = r["page_title"]
    if title:
        f = _fit_font(d, title, int(panel.get("title_size", 46)), w - 2 * pad)
        d.text((pad, y), title, font=f, fill=COLORS[panel.get("title_color", "white")],
               stroke_width=2, stroke_fill=(5, 9, 16, 230))
        y += int(panel.get("title_size", 46)) + 22

    weights = [float(r.get("height", 1.55 if "units" in r else 1.0)) for r in page]
    avail = h - footer - y
    unit_h = avail / max(1e-6, sum(weights))
    for r, weight in zip(page, weights):
        rh = unit_h * weight
        if t + 1e-6 < r["at"]:
            y += rh
            continue
        elapsed = t - r["at"]
        instant = r["at"] <= 1e-6
        q = 1.0 if instant else v13.ease(elapsed / .32)
        col = COLORS[r.get("color", "yellow")]
        text = str(r.get("text", ""))
        value = str(r.get("value", ""))
        size = int(r.get("size", panel.get("size", 54)))
        text_y = y + 4
        if "units" in r:
            vf = _fit_font(d, value, int(r.get("value_size", 54)), (w - 2 * pad) * .25)
            vw = d.textlength(value, font=vf)
            count = int(r["units"])
            maximum = int(r.get("maximum", count))
            per_row = int(r.get("per_row", maximum or 1))
            shown = count if q >= 1 else int(math.floor(count * q + .0001))

            # Use one horizontal lane for label, unit marks and value when space allows.
            unit_rows = [z for z in page if "units" in z]
            label_w = max(d.textlength(str(z.get("text", "")), font=v13.font(min(int(z.get("size", 38)), 38)))
                          for z in unit_rows)
            value_w = max(d.textlength(str(z.get("value", "")), font=v13.font(int(z.get("value_size", 54))))
                          for z in unit_rows)
            inline = w >= 1000 and per_row * 15 + label_w + value_w + 100 <= w - 2 * pad
            if inline:
                mid = y + rh / 2
                tf = _fit_font(d, text, min(size, 38), label_w + 1)
                d.text((pad, mid), text, font=tf, fill=WHITE, anchor="lm",
                       stroke_width=2, stroke_fill=(5, 9, 16, 230))
                d.text((w - pad, mid), value, font=vf, fill=col, anchor="rm",
                       stroke_width=2, stroke_fill=(5, 9, 16, 230))
                ux = pad + label_w + 36
                available = (w - pad - value_w - 36) - ux
                gap = min(6.0, available / max(1, per_row) * .22)
                cell = min(27.0, (available - gap * (per_row - 1)) / max(1, per_row))
                nlines = math.ceil(maximum / per_row)
                ch = min(32.0, (rh - 16 - gap * (nlines - 1)) / max(1, nlines))
                uy = mid - (nlines * ch + (nlines - 1) * gap) / 2
                step_y = ch + gap
            else:
                tf = _fit_font(d, text, min(size, 40), w - 2 * pad - vw - 18)
                d.text((pad, y), text, font=tf, fill=WHITE, anchor="lt",
                       stroke_width=2, stroke_fill=(5, 9, 16, 230))
                d.text((w - pad, y), value, font=vf, fill=col, anchor="rt",
                       stroke_width=2, stroke_fill=(5, 9, 16, 230))
                top = max(d.textbbox((pad, y), text, font=tf, anchor="lt")[3],
                          d.textbbox((w - pad, y), value, font=vf, anchor="rt")[3])
                gap = 7
                ux = pad
                cell = min(27.0, (w - 2 * pad - gap * (per_row - 1)) / max(1, per_row))
                uy = int(r.get("unit_top", top - y + 12)) + y
                if uy < top + 4:
                    raise ValueError(f'{panel["id"]}: unit marks overlap label')
                nlines = math.ceil(maximum / per_row)
                ch = min(cell * .62, (y + rh - uy - gap * (nlines - 1)) / max(1, nlines))
                step_y = ch + gap
            if ch < 6 or cell < 6:
                raise ValueError(f'{panel["id"]}: unit marks overflow panel row')
            for k in range(shown):
                cx = ux + (k % per_row) * (cell + gap)
                cy = uy + (k // per_row) * step_y
                if cy + ch > y + rh + 1:
                    raise ValueError(f'{panel["id"]}: unit marks overflow panel row')
                fill = col
                split = r.get("second_group")
                if split is not None and k >= int(split):
                    fill = COLORS[r.get("second_color", "cyan")]
                d.rounded_rectangle((cx, cy, cx + cell, cy + ch), radius=4, fill=fill)
        elif value:
            vf = _fit_font(d, value, int(r.get("value_size", size + 12)), (w - 2 * pad) * .50)
            vw = d.textlength(value, font=vf)
            tf = _fit_font(d, text, size, w - 2 * pad - vw - 18)
            mid = y + rh / 2
            d.text((pad, mid), text, font=tf, fill=WHITE, anchor="lm",
                   stroke_width=2, stroke_fill=(5, 9, 16, 230))
            d.text((w - pad, mid), value, font=vf, fill=col, anchor="rm",
                   stroke_width=2, stroke_fill=(5, 9, 16, 230))
            if r.get("bar") is not None:
                raise ValueError("Use units for quantitative marks")
        else:
            f = _fit_font(d, text, size, w - 2 * pad)
            mid = y + rh / 2
            d.text((pad, mid), text, font=f, fill=col, anchor="lm",
                   stroke_width=3, stroke_fill=(5, 9, 16, 235))
            if r.get("underline"):
                tw = d.textlength(text, font=f)
                uy = min(y + rh - 5, mid + size * .64)
                d.line((pad, uy, pad + tw * q, uy), fill=col, width=5)
        y += rh

    if panel.get("source"):
        src = v14.source_label(panel["source"])
        numeric = [r["at"] for r in rows if re.search(r"\d", str(r.get("text", "")) + str(r.get("value", "")) + str(r.get("units", "")))]
        if not numeric or t + 1e-6 >= min(numeric):
            f = _fit_font(d, src, 23, w - 2 * pad, minimum=18)
            d.line((pad, h - 49, w - pad, h - 49), fill=(255, 255, 255, 55), width=1)
            d.text((pad, h - 39), src, font=f, fill=(225, 230, 238, 255))
    if y > h - footer + 1:
        raise ValueError(f'{panel["id"]}: content overflows panel')
    return im


@lru_cache(maxsize=1)
def subtitle_gradient() -> Image.Image:
    im = Image.new("RGBA", (W, H - SAFE_BOTTOM), (5, 9, 16, 0))
    a = np.zeros((H - SAFE_BOTTOM, W), dtype=np.uint8)
    for y in range(H - SAFE_BOTTOM):
        a[y, :] = int(205 * min(1.0, y / 55))
    im.putalpha(Image.fromarray(a, "L"))
    return im


def draw_subtitle(frame: Image.Image, p: dict, t: float) -> None:
    frame.alpha_composite(subtitle_gradient(), (0, SAFE_BOTTOM))
    q = next((s for s in p["subtitles"] if s["start"] <= t < s["end"]), None)
    if q is None:
        return
    d = ImageDraw.Draw(frame)
    text = q["text"]
    size = 60
    f = v13.font(size)
    widths = [d.textlength(c, font=f) for c in text]
    while sum(widths) > W - 360 and size > 40:
        size -= 2
        f = v13.font(size)
        widths = [d.textlength(c, font=f) for c in text]
    color = CYAN if q["speaker"] == "cat" else YELLOW
    name = "以太喵" if q["speaker"] == "cat" else "比特汪"
    name_f = v13.font(32)
    name_w = d.textlength(name, font=name_f) + 32
    total_w = name_w + 20 + sum(widths)
    x = (W - total_w) / 2
    y = (SAFE_BOTTOM + H) / 2 + 12
    d.rounded_rectangle((x, y - 27, x + name_w, y + 27), radius=10, fill=(8, 13, 22, 235), outline=color, width=2)
    d.text((x + name_w / 2, y), name, font=name_f, fill=color, anchor="mm")
    x += name_w + 20

    keywords = set()
    ln = next(l for l in p["lines"] if l["id"] == q["line"])
    for word in ln.get("keywords", []):
        start = 0
        while word:
            idx = text.find(word, start)
            if idx < 0:
                break
            keywords.update(range(idx, idx + len(word)))
            start = idx + len(word)
    for i, (c, width, tm) in enumerate(zip(text, widths, q["chars"])):
        spoken = t + 1e-6 >= tm[0]
        current = c.isalnum() and tm[0] <= t + 1e-6 and (i == len(text) - 1 or t < q["chars"][i + 1][0] or t < tm[1])
        if current and i + 1 < len(text):
            current = t < max(tm[1], tm[0] + .001) or t < q["chars"][i + 1][0]
        if i in keywords:
            fill = color if spoken else (255, 244, 190, 255)
        else:
            fill = WHITE if spoken else (196, 202, 212, 255)
        if current:
            fill = color
        d.text((x, y), c, font=f, fill=fill, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0, 255))
        if current or (i in keywords and c.isalnum() and spoken):
            d.line((x + 2, y + 39, x + width - 2, y + 39), fill=color, width=5 if current else 2)
        x += width


def draw_material_labels(frame: Image.Image, m: dict) -> None:
    d = ImageDraw.Draw(frame)
    credit = m["credit"]
    cf = v13.font(24)
    cw = d.textlength(credit, font=cf)
    d.rounded_rectangle((28, 16, 28 + cw + 24, 57), radius=8, fill=(5, 9, 16, 165))
    d.text((40, 36), credit, font=cf, fill=WHITE, anchor="lm")
    label = MATERIAL_LABELS[m["material_kind"]]
    if label is None:
        label = m.get("evidence_label", "")
    if label:
        lf = v13.font(25)
        lw = d.textlength(label, font=lf)
        d.rounded_rectangle((W - 28 - lw - 26, 16, W - 28, 57), radius=8, fill=(5, 9, 16, 175))
        d.text((W - 41, 36), label, font=lf, fill=WHITE, anchor="rm")


def host_frame_index(frame: int, count: int, line_duration: float) -> int:
    """One bound clip; reverse and forward are used only when that clip is too short."""
    if count <= 1:
        return 0
    if frame < count and line_duration <= 6:
        return frame
    return v14.host_index(frame, count)


@lru_cache(maxsize=32)
def host_duration(path: str) -> float:
    return float(v13.probe_duration(Path(path)))


def validate_review_guards(p: dict) -> None:
    """Prevent abrupt noise effects and stale per-line host bindings."""
    forbidden_transitions = {"static", "tv_static", "glitch", "noise", "flash", "no_signal", "color_bars"}
    forbidden_sounds = {"beep", "glitch", "static", "tv_static"}
    for s in p.get("shots", []):
        if str(s.get("transition", "cut")).lower() in forbidden_transitions:
            raise ValueError(f'{s["id"]}: disruptive transition is forbidden: {s.get("transition")}')
    for e in p.get("sounds", []):
        if str(e.get("kind", "")).lower() in forbidden_sounds:
            raise ValueError(f'Disruptive sound effect is forbidden: {e.get("kind")}')
    for ln in p["lines"]:
        h = ln.get("host", {})
        lid = ln["id"]
        binding = ln.get("host_binding")
        if p.get("require_line_bindings") or binding is not None:
            if not isinstance(binding, dict):
                raise ValueError(f"{lid}: per-line visual host binding is required")
            expected = dict(text=ln["text"], speaker=ln["speaker"], emotion=ln.get("emotion"),
                            clip=h.get("clip"), crop=h.get("crop"), segment=h.get("segment"))
            for k, value in expected.items():
                if binding.get(k) != value:
                    raise ValueError(f"{lid}: stale or mismatched host binding: {k}")
            if binding.get("verified_visually") is not True or not binding.get("observation"):
                raise ValueError(f"{lid}: per-line host binding lacks visual observation")
        if "segment" in h:
            seg = h["segment"]
            if (not isinstance(seg, list) or len(seg) != 2 or
                    not all(isinstance(v, (int, float)) and math.isfinite(v) for v in seg)):
                raise ValueError(f"{lid}: invalid host segment")
            duration = host_duration(str(v13.resolve_media(h["clip"])))
            if not (0 <= seg[0] < seg[1] <= duration + .04) or seg[1] - seg[0] < .5:
                raise ValueError(f"{lid}: host segment outside clip: {seg}")


def _reader(s: dict, extra: float = 0):
    m = s["media"]
    return v13.FrameReader(m["path"], float(s["dur"]), float(m.get("offset", 0)) + extra,
                           size=(W, H), focus=float(m.get("focus", .5)))


def render_shot(p: dict, index: int, work: Path, preview: bool = False) -> Path:
    s = p["shots"][index]
    ln = next(l for l in p["lines"] if l["id"] == s["line"])
    n = round(float(s["dur"]) * FPS)
    work.mkdir(parents=True, exist_ok=True)
    out = work / f'{s["id"]}.mp4'
    readers = []
    enc = None
    try:
        reader = _reader(s)
        readers.append(reader)
        hp, box = host_layout(ln, s)
        size = (box[2] - box[0], box[3] - box[1])
        frames = v14._host_frames(str(v13.resolve_media(ln["host"]["clip"])), tuple(hp["crop"]), size)
        segment = ln["host"].get("segment")
        if segment is not None:
            first, last = round(float(segment[0]) * FPS), round(float(segment[1]) * FPS)
            frames = frames[first:last]
            if not frames:
                raise ValueError(f'{ln["id"]}: empty host segment')
        mask = Image.new("L", size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=18, fill=255)

        transition = s.get("transition", "cut") if index else "cut"
        prev_reader = None
        if transition != "cut":
            prev = p["shots"][index - 1]
            pm = prev["media"]
            enough = (v13.is_photo(v13.resolve_media(pm["path"])) or
                      float(pm.get("offset", 0)) + float(prev["dur"]) + .3 <=
                      v13.probe_duration(v13.resolve_media(pm["path"])))
            extra = float(prev["dur"]) if enough else max(0, float(prev["dur"]) - 1 / FPS)
            prev_reader = _reader(prev, extra)
            readers.append(prev_reader)

        if not preview:
            enc = subprocess.Popen([
                "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "2",
                "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
        wanted = {0, n // 2, n - 1}
        accent = CYAN if ln["speaker"] == "cat" else YELLOW
        for i in range(n):
            t = float(s["start"]) + i / FPS
            frame = reader.read().convert("RGBA")
            if prev_reader is not None and i < 6:
                previous = prev_reader.read().convert("RGBA")
                frame = v14.transition_frame(previous, frame, (i + 1) / 7, transition)
            if v14.is_black_frame(frame):
                raise RuntimeError(f'{s["id"]}: black background at {t:.3f}s')

            hi = host_frame_index(round((t - float(ln["start"])) * FPS), len(frames), float(ln["dur"]))
            host = Image.frombytes("RGB", size, frames[hi])
            frame.paste(host, (box[0], box[1]), mask)
            d = ImageDraw.Draw(frame)
            d.rounded_rectangle((box[0], box[1], box[2] - 1, box[3] - 1), radius=18, outline=accent, width=4)

            for panel in p.get("panels", []):
                if panel["start"] - 1e-6 <= t < panel["end"] - 1e-6:
                    panel = panel_for_shot(panel, s)
                    layer = draw_panel(panel, t)
                    # Fade in the panel itself only on its first appearance.
                    if panel["start"] > 0 and t - panel["start"] < .12:
                        alpha = .45 + .55 * (t - panel["start"]) / .12
                        layer.putalpha(layer.getchannel("A").point(lambda a: int(a * alpha)))
                    frame.alpha_composite(layer, (int(panel["box"][0]), int(panel["box"][1])))
            draw_material_labels(frame, s["media"])
            draw_subtitle(frame, p, t)
            rgb = frame.convert("RGB")
            if v14.is_black_frame(rgb):
                raise RuntimeError(f'{s["id"]}: black frame at {t:.3f}s')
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


def select_mode(plan: dict, mode: str) -> dict:
    """Both modes use identical layout and rendering; sample may select a prefix of lines."""
    if mode not in {"sample", "formal"}:
        raise ValueError(f"Unknown mode: {mode}")
    p = copy.deepcopy(plan)
    limit = p.get("sample_lines") if mode == "sample" else None
    if not limit or int(limit) >= len(p["lines"]):
        return p
    p["lines"] = p["lines"][:int(limit)]
    ids = {l["id"] for l in p["lines"]}
    p["shots"] = [s for s in p["shots"] if s["line"] in ids]
    p["panels"] = [q for q in p.get("panels", []) if q["from"]["line"] in ids and q["to"]["line"] in ids
                   and all(r["line"] in ids for r in q["rows"])]
    p["sounds"] = [e for e in p.get("sounds", []) if e["line"] in ids]
    p["total_dur"] = sum(float(l["dur"]) for l in p["lines"])
    return p


def export_timeline(p: dict, out: Path) -> Path:
    """Export separate editorial tracks as an OpenTimelineIO timeline."""
    def rt(seconds):
        return {"OTIO_SCHEMA": "RationalTime.1", "rate": FPS, "value": round(float(seconds) * FPS)}
    def tr(start, duration):
        return {"OTIO_SCHEMA": "TimeRange.1", "start_time": rt(start), "duration": rt(duration)}
    def gap(duration):
        return {"OTIO_SCHEMA": "Gap.1", "name": "", "source_range": tr(0, duration),
                "metadata": {}, "effects": [], "markers": []}
    def clip(name, start, duration, media=None, offset=0, metadata=None):
        c = {"OTIO_SCHEMA": "Clip.2", "name": name, "source_range": tr(offset, duration),
             "metadata": metadata or {}, "effects": [], "markers": [],
             "media_references": {}, "active_media_reference_key": None}
        if media:
            c["media_references"] = {"DEFAULT_MEDIA": {
                "OTIO_SCHEMA": "ExternalReference.1", "name": "", "target_url": str(media),
                "available_range": None, "metadata": {}}}
            c["active_media_reference_key"] = "DEFAULT_MEDIA"
        return c

    total = sum(float(s["dur"]) for s in p["shots"])
    def track(name, kind, entries):
        children = []
        cursor = 0
        # Work in integer frames to avoid accumulated rounding gaps.
        for start, end, name_, media, offset, meta in sorted(entries, key=lambda e: e[0]):
            a, b = round(start * FPS), round(end * FPS)
            if a < cursor:
                raise ValueError(f"Overlapping clips in exported track {name}")
            if a > cursor:
                children.append(gap((a - cursor) / FPS))
            if b > a:
                children.append(clip(name_, a / FPS, (b - a) / FPS, media, offset, meta))
            cursor = b
        end = round(total * FPS)
        if cursor < end:
            children.append(gap((end - cursor) / FPS))
        return {"OTIO_SCHEMA": "Track.1", "name": name, "kind": kind, "children": children,
                "source_range": None, "metadata": {}, "effects": [], "markers": []}

    footage = [(s["start"], s["start"] + s["dur"], s["id"], s["media"]["path"],
                float(s["media"].get("offset", 0)), {"source": s["media"]["source"], "license": s["media"]["license"]})
               for s in p["shots"]]
    hosts = [(l["start"], l["start"] + l["dur"], l["id"], l["host"]["clip"],
              float(l["host"].get("segment", [0])[0]),
              {"speaker": l["speaker"], "emotion": l["emotion"],
               "crop": l["host"].get("crop"), "segment": l["host"].get("segment"),
               "extension": "ping-pong-same-clip"}) for l in p["lines"]]
    voice = [(l["start"] + l.get("local", 0), l["start"] + l.get("local", 0) + l["speech_dur"],
              l["id"], l["wav"], 0, {"voice": l["voice"], "text": l["text"]}) for l in p["lines"]]
    graphics = [(q["start"], q["end"], q["id"], None, 0, {"box": q["box"], "title": q.get("title", "")})
                for q in p.get("panels", [])]
    # Graphics may overlap one another; put overlapping panels on separate tracks.
    graphic_tracks: list[list] = []
    for g in sorted(graphics, key=lambda e: e[0]):
        for gt in graphic_tracks:
            if round(gt[-1][1] * FPS) <= round(g[0] * FPS):
                gt.append(g)
                break
        else:
            graphic_tracks.append([g])
    tracks = [track("Footage", "Video", footage), track("Hosts", "Video", hosts)]
    tracks += [track(f"Graphics {i+1}", "Video", gt) for i, gt in enumerate(graphic_tracks)]
    tracks.append(track("Voice", "Audio", voice))
    data = {"OTIO_SCHEMA": "Timeline.1", "name": p.get("topic", "timeline"), "global_start_time": None,
            "metadata": {"version": VERSION, "status": STATUS},
            "tracks": {"OTIO_SCHEMA": "Stack.1", "name": "tracks", "children": tracks,
                       "source_range": None, "metadata": {}, "effects": [], "markers": []}}
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    return out


def mix_audio(p: dict, work: Path) -> Path:
    from video_engine_v2.audio import load_audio_mono, synth_sfx
    sr = 48000
    total = sum(float(s["dur"]) for s in p["shots"])
    n = round(total * sr)
    voice = np.zeros(n, np.float32)
    for ln in p["lines"]:
        a = load_audio_mono(str(v13.resolve_media(ln["wav"]))).copy()
        active = a[np.abs(a) > .015]
        rms = float(np.sqrt(np.mean(active ** 2))) if len(active) else .1
        a *= .12 / max(rms, 1e-5)
        i = round((float(ln["start"]) + float(ln.get("local", 0))) * sr)
        voice[i:i + len(a)] += a[:max(0, n - i)]
    music = p.get("music", "assets/audio/custom_bgm.mp3")
    bgm = load_audio_mono(str(v13.resolve_media(music)), total + .1)[:n].copy()
    if len(bgm) < n:
        bgm = np.pad(bgm, (0, n - len(bgm)))
    block = 480
    env = np.array([np.sqrt(np.mean(voice[i:i + block] ** 2)) for i in range(0, n, block)])
    target = np.where(env > .008, .045, .085)
    # Lower music just before a declared turn, creating a short moment of tension.
    for e in p.get("music_dips", []):
        lines = {l["id"]: l for l in p["lines"]}
        if e["line"] not in lines:
            continue
        center = line_time(lines, e)
        a = max(0, int((center - float(e.get("before", .25))) * sr / block))
        b = min(len(target), int((center + float(e.get("after", .45))) * sr / block))
        target[a:b] = .006
    for ln in p["lines"]:
        if ln.get("emotion") == "joke":
            a = int((ln["start"] + ln.get("local", 0) + ln["speech_dur"] - .05) * sr / block)
            b = min(len(target), int((ln["start"] + ln["dur"]) * sr / block))
            target[a:b] = .008
    smooth = np.zeros_like(target)
    v = .085
    for i, x in enumerate(target):
        v += (x - v) * (.35 if x < v else .08)
        smooth[i] = v
    gain = np.interp(np.arange(n), np.arange(len(smooth)) * block, smooth)
    fade = np.ones(n, np.float32)
    fi, fo = min(n, int(.15 * sr)), min(n, int(.6 * sr))
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] *= np.linspace(1, 0, fo)
    mix = voice + bgm * gain * fade
    for e in p.get("sounds", []):
        kind = e["kind"]
        a = synth_sfx(kind, .55 if kind == "rimshot" else .34)
        i = int(round(float(e["t"]) * sr))
        if 0 <= i < n:
            mix[i:i + len(a)] += a[:n - i] * float(e.get("volume", .2))
    raw = work / "mix_raw.wav"
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    # Measure and normalize after converting to stereo; duplicating a mono
    # channel afterwards adds 3 dB to integrated loudness.
    stereo = work / "mix_stereo.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
                    "pan=stereo|c0=c0|c1=c0", "-ar", "48000", "-c:a", "pcm_s16le", str(stereo)], check=True)

    def loudness(path: Path) -> dict:
        result = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                                 "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"],
                                capture_output=True, text=True, check=True)
        return json.loads(result.stderr[result.stderr.rfind("{"):result.stderr.rfind("}") + 1])

    m = loudness(stereo)
    master = work / "master.wav"
    gain_db = -14.0 - float(m["input_i"])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(stereo), "-af",
                    f"volume={gain_db:.3f}dB,alimiter=limit=0.84:level=disabled:latency=1",
                    "-ar", "48000", "-ac", "2", "-t", str(total), str(master)], check=True)
    final = loudness(master)
    residual = -14.0 - float(final["input_i"])
    if abs(residual) > .25:
        corrected = work / "master_corrected.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(master), "-af",
                        f"volume={residual:.3f}dB,alimiter=limit=0.84:level=disabled:latency=1",
                        "-ar", "48000", "-ac", "2", "-t", str(total), str(corrected)], check=True)
        corrected.replace(master)
    return master


def build(plan: dict, out: Path, mode: str = "formal", preview: bool = False,
          workers: int = 4, selected: set[str] | None = None, validate_only: bool = False) -> dict:
    p = compile_plan(select_mode(plan, mode))
    report = validate(p)
    if validate_only:
        return report
    out = Path(out)
    work = out.parent / (out.stem + ("_preview" if preview else "_work"))
    work.mkdir(parents=True, exist_ok=True)
    report.update(mode=mode, builder="video_engine_v2/evolution_templates_v15.py", version=VERSION, status=STATUS)
    (work / "layout_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    (work / "compiled_plan.json").write_text(json.dumps(p, ensure_ascii=False, indent=2))
    export_timeline(p, work / "timeline.otio")
    indices = [i for i, s in enumerate(p["shots"]) if not selected or s["id"] in selected]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        parts = list(ex.map(lambda i: render_shot(p, i, work, preview), indices))
    if preview or selected:
        return report
    listing = work / "concat.txt"
    listing.write_text("".join(f"file '{part.resolve()}'\n" for part in parts))
    master = mix_audio(p, work)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
                    "-i", str(master), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-t", str(report["duration"]), "-movflags", "+faststart", str(out)], check=True)
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Unified v2.15 builder for sample and formal videos")
    ap.add_argument("--episode", "--plan", dest="episode", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--mode", choices=["sample", "formal"], required=True)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--validate-only", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    p = json.loads(a.episode.read_text())
    r = build(p, a.out, a.mode, a.preview, a.workers, set(a.only) if a.only else None, a.validate_only)
    print(json.dumps({k: v for k, v in r.items() if k != "layout_evidence"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
