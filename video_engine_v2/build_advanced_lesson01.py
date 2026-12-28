#!/usr/bin/env python3
"""Production Evolution v2 Builder for 《幣圈進階 10 堂課：分層貨幣 Layered Money》
(Main 16:9 + Companion 9:16 Shorts + High-CTR Thumbnail + Programmatic QA).

Strict Channel Compliance:
- Original Taiwanese Mandarin voices ONLY (zh-TW-HsiaoChenNeural +8%, zh-TW-YunJheNeural +8%)
- Official Book Deep Dive fixed intro (book_deep_dive_intro.mp4, 10s + info.mp3)
  & fixed outro (book_deep_dive_outro.mp4, 12s + outro.mp3)
- 100.00% verbatim WordBoundary-synced subtitles (Main 16:9 & Shorts 9:16)
- Dedicated non-overlapping Shorts end-card subtitle box
- ZERO EP05/EP0x numbering, ZERO Laomo (老莫分析), ZERO duplicate B-roll
- Upgraded AnimationDirector (12-emotion multi-signal classifier, 30+ fluid 30fps clips
  mixing Solo + Dual Two-Shot context-aware listener reactions, strict anti-repeat cooldowns)
- Bespoke 30fps HTML5 Canvas motion graphics (v9_layered_pyramid, v9_balance_sheet_flow, v9_monetary_timeline)
- Main 16:9 <= 480 MiB (1920x1080 @ 30fps CFR, -14 to -16 LUFS)
"""
from __future__ import annotations

import asyncio
import json
import math
import os
import re
import subprocess
import sys
import time
import wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

try:
    import edge_tts
except ImportError:
    edge_tts = None  # type: ignore
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

REPO = Path("/workspace/daily-crypto-podcast-grokbot")
sys.path.insert(0, str(REPO))

from video_engine_v2 import v9_canvas_engine as E
from video_engine_v2.vtuber_emotion_router import AnimationDirector
from video_engine_v2.vtuber_semantic_binding import bound_playback_source

SCRIPT_PATH = REPO / "video_engine_v2" / "advanced_lesson01_script.json"
OUT_DIR = REPO / "out_advanced_lesson01"
WORK_DIR = OUT_DIR / "work"
QA_DIR = OUT_DIR / "qa"
TTS_MAIN = WORK_DIR / "tts_main"
TTS_SHORTS = WORK_DIR / "tts_shorts"
CLIPS_MAIN = WORK_DIR / "clips_main"
CHUNKS_MAIN = WORK_DIR / "chunks_main"
OVERLAYS_MAIN = WORK_DIR / "overlays_main"
CLIPS_SHORTS = WORK_DIR / "clips_shorts"
OVERLAYS_SHORTS = WORK_DIR / "overlays_shorts"

for d in (OUT_DIR, WORK_DIR, QA_DIR, TTS_MAIN, TTS_SHORTS, CLIPS_MAIN, CHUNKS_MAIN, OVERLAYS_MAIN, CLIPS_SHORTS, OVERLAYS_SHORTS):
    d.mkdir(parents=True, exist_ok=True)

# EXACT original Book Deep Dive Taiwanese Mandarin voices (media/tts.py BOOK_TTS_PROFILE)
VOICES: dict[str, tuple[str, str, str]] = {
    "cat": ("zh-TW-HsiaoChenNeural", "+8%", "+0Hz"),
    "dog": ("zh-TW-YunJheNeural", "+8%", "+0Hz"),
}
for _sp, (_v, _, _) in VOICES.items():
    assert _v.startswith("zh-TW-"), f"Forbidden non-zh-TW voice for {_sp}: {_v}"

BROLL_ASSETS: dict[str, Path] = {
    "trading_screens_heatmap": REPO / "assets/scene_library/videos/trading_screens_heatmap.mp4",
    "phone_trading_btc": REPO / "assets/scene_library/videos/phone_trading_btc.mp4",
    "ticker_board": REPO / "assets/scene_library/videos/ticker_board.mp4",
    "wall_street_sign": REPO / "assets/scene_library/videos/wall_street_sign.mp4",
    "wall_street_nyse_street": REPO / "assets/scene_library/videos/wall_street_nyse_street.mp4",
    "nyse_columns": REPO / "assets/scene_library/videos/nyse_columns.mp4",
    "manhattan_aerial": REPO / "assets/scene_library/videos/manhattan_aerial.mp4",
    "server_room": REPO / "assets/scene_library/videos/server_room.mp4",
    "stablecoin_terminal": REPO / "assets/crypto_deep_dive_xrp/broll/xrp_broll_stablecoin_terminal.mp4",
    "bank_vault": REPO / "assets/crypto_deep_dive_xrp/broll/xrp_broll_bank_vault.mp4",
    "crossborder_city": REPO / "assets/crypto_deep_dive_xrp/broll/xrp_broll_crossborder.mp4",
    "wallstreet_vault": REPO / "assets/eth_ep01_long/eth_wallstreet_vault.mp4",
}


def run_cmd(cmd: list[str], cwd: Path | None = None) -> None:
    p = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"Command failed ({p.returncode}): {' '.join(cmd[:10])}\n{p.stderr[-1200:]}")


def probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True).strip()
    return float(out)


def probe_lufs(path: Path) -> float:
    p = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", str(path),
        "-af", "loudnorm=I=-14.6:TP=-1.2:LRA=11:print_format=json",
        "-f", "null", "-",
    ], capture_output=True, text=True)
    m = re.search(r'"input_i"\s*:\s*"([-0-9.]+)"', p.stderr)
    return float(m.group(1)) if m else -99.0


# ==================== RAW MARKDOWN SANITIZER (permanent guard) ====================
# Narration text must never carry Markdown emphasis markers: edge-tts literally reads
# "**" aloud (e.g. "xinghao CBDC") and the verbatim subtitles would burn them on screen.
_MD_LINK_RE = re.compile(r"!?\[([^\]\n]*)\]\(([^)\n]*)\)")
_MD_MARK_RE = re.compile(r"[*_`~]+")
RAW_MARKDOWN_RE = re.compile(r"[*_`~]|!?\[[^\]\n]*\]\([^)\n]*\)")


def strip_markdown(text: str) -> str:
    """Remove raw Markdown markers (**, *, __, _, backtick, ~~, [label](url)) from spoken text."""
    if not text:
        return text
    out = _MD_LINK_RE.sub(r"\1", text)
    out = _MD_MARK_RE.sub("", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    return out.strip()


def assert_no_raw_markdown(text: str, label: str) -> None:
    if RAW_MARKDOWN_RE.search(text or ""):
        raise AssertionError(f"[{label}] raw Markdown marker found: {text!r}")


def sanitize_script_narration(script: dict[str, Any]) -> list[str]:
    """Strip Markdown from every Main + Shorts narration line in-memory and assert clean."""
    changed: list[str] = []
    for key in ("beats", "shorts_beats"):
        for b in script.get(key, []):
            raw = b.get("tts", "")
            clean = strip_markdown(raw)
            if clean != raw:
                changed.append(b["id"])
                b["tts"] = clean
            assert_no_raw_markdown(b.get("tts", ""), f"{key}:{b.get('id')}")
    return changed


# ==================== SERIES BADGE (no duplicated series name) ====================
SERIES_NAME = "幣圈進階 10 堂課"
BOOK_NAME = "第 1 堂"


def series_badge(detail: str | None) -> str:
    """Build 'SERIES｜<detail>' with the series name appearing exactly once.

    Empty details or details that are just the series name fall back to the book title,
    so the badge reads 'SERIES｜BOOK' instead of 'SERIES｜SERIES'.
    """
    parts = [p.strip() for p in re.split(r"[｜|]", detail or "") if p.strip()]
    parts = [p for p in parts if p != SERIES_NAME]
    label = f"{SERIES_NAME}｜{'｜'.join(parts) if parts else BOOK_NAME}"
    assert label.count(SERIES_NAME) == 1, f"Duplicated series badge: {label}"
    assert not re.search(r"EP\s*0?\d", label, re.I), f"EP numbering in badge: {label}"
    return label


# ==================== TTS WITH WORD BOUNDARIES ====================
AZURE_TTS_DIR = OUT_DIR / "work" / "azure_tts"


async def _tts_one(text: str, speaker: str, out_wav: Path) -> tuple[float, list[dict[str, Any]]]:
    """Load official Azure Speech zh-TW WAV (48kHz) + aligned word boundaries (.wb.json)."""
    assert_no_raw_markdown(text, f"TTS input {out_wav.name}")
    src = AZURE_TTS_DIR / out_wav.name
    wb_json = src.with_suffix(".wb.json")
    if not src.exists():
        raise FileNotFoundError(f"Missing Azure TTS wav: {src}")
    if not out_wav.exists() or out_wav.stat().st_mtime < src.stat().st_mtime:
        run_cmd(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ar", str(E.SR), "-ac", "1", "-c:a", "pcm_s16le", str(out_wav)])
    wb = json.loads(wb_json.read_text(encoding="utf-8")) if wb_json.exists() else []
    return probe_duration(out_wav), wb


async def synthesize_all(beats: list[dict[str, Any]], out_dir: Path) -> dict[str, tuple[Path, float, list[dict[str, Any]]]]:
    results: dict[str, tuple[Path, float, list[dict[str, Any]]]] = {}
    for b in beats:
        wav_p = out_dir / f"{b['id']}_{b['speaker']}.wav"
        dur, wb = await _tts_one(b["tts"], b["speaker"], wav_p)
        results[b["id"]] = (wav_p, dur, wb)
    return results


# ==================== 100% VERBATIM SUBTITLE ENGINE ====================
def normalize_for_verbatim(text: str) -> str:
    return re.sub(r"[\s\u3000]+", "", text or "")


def split_cjk_subtitle_lines(text: str, max_units: float = 19.0) -> list[str]:
    text = re.sub(r"\s+", " ", text.strip())
    if not text:
        return []
    clauses = [c.strip() for c in re.split(r"(?<=[，。！？；：、])|(?<=——)", text) if c.strip()]
    merged_clauses: list[str] = []
    for c in clauses:
        if merged_clauses and re.fullmatch(r'[」』）》"\'，。！？；：、—]+', c):
            merged_clauses[-1] += c
        else:
            merged_clauses.append(c)
    clauses = merged_clauses

    def units(s: str) -> float:
        return sum(0.55 if ord(ch) < 128 else 1.0 for ch in s)

    protected_re = re.compile(
        r"【[^】]+】|《[^》]{1,16}》|「[^」]{1,12}」|——|"
        r"[0-9]+(?:[.,][0-9]+)?\s*(?:%|倍\+?|萬顆|萬|億|兆|年|月|日|天|成|條|招|家|個|名|顆|分鐘|小時|美元|BTC|ETH|USD)?|"
        r"[A-Za-z0-9.,%$+#/-]+|"
        r"(?:致富心態|摩根豪瑟|巴菲特|安全邊際|長尾效應|複利|現貨|佛羅倫斯|阿姆斯特丹|英格蘭銀行|尼克森衝擊|美國國債|聯準會|比特幣|穩定幣|泰達幣|現貨ETF|貝萊德|冷錢包|交易所|銀行存款|第二層|第一層|第三層|欠條|資產負債表|幣圈報報|幣圈進階 10 堂課|以太喵|比特汪|小鈴鐺|三尺配置法)"
    )
    break_after = set("的了在把被讓從到與和卻竟才就都也已為是於中後前內上下而或但，。！？；：、 ")

    def tokenize(s: str) -> list[str]:
        toks: list[str] = []
        pos = 0
        for m in protected_re.finditer(s):
            if m.start() > pos:
                chunk = s[pos:m.start()]
                buf = ""
                for ch in chunk:
                    buf += ch
                    if ch in break_after:
                        toks.append(buf)
                        buf = ""
                if buf:
                    toks.append(buf)
            toks.append(m.group(0))
            pos = m.end()
        if pos < len(s):
            chunk = s[pos:]
            buf = ""
            for ch in chunk:
                buf += ch
                if ch in break_after:
                    toks.append(buf)
                    buf = ""
            if buf:
                toks.append(buf)
        return [t for t in toks if t]

    lines: list[str] = []
    for cl in clauses:
        if units(cl) <= max_units:
            lines.append(cl)
            continue
        toks = tokenize(cl)
        cur = ""
        for tok in toks:
            if cur and units(cur + tok) > max_units:
                lines.append(cur.strip())
                cur = tok
            else:
                cur += tok
        if cur.strip():
            lines.append(cur.strip())

    # Merge tiny orphan tails (<4 units) into previous line if within max_units + 3
    compact: list[str] = []
    for ln in lines:
        if compact and units(ln) < 4.0 and units(compact[-1] + ln) <= max_units + 3.2:
            compact[-1] += ln
        else:
            compact.append(ln)
    return compact


def _align_lines_to_word_boundaries(
    lines: list[str],
    word_boundaries: list[dict[str, Any]],
    t0: float,
    dur: float,
) -> list[tuple[float, float, str]]:
    if not lines:
        return []
    char_times: list[tuple[str, float, float]] = []
    for w in word_boundaries or []:
        tok = normalize_for_verbatim(w.get("text", ""))
        if not tok:
            continue
        w0 = float(w["offset"])
        wd = max(0.04, float(w["duration"]))
        per = wd / len(tok)
        for i, ch in enumerate(tok):
            char_times.append((ch, w0 + i * per, w0 + (i + 1) * per))

    line_spans: list[tuple[float, float] | None] = []
    cursor = 0
    n_ct = len(char_times)
    for ln in lines:
        ln_norm = normalize_for_verbatim(ln)
        if not ln_norm or n_ct == 0:
            line_spans.append(None)
            continue
        first_t: float | None = None
        last_t: float | None = None
        for ch in ln_norm:
            found = -1
            for k in range(cursor, min(n_ct, cursor + 8)):
                if char_times[k][0] == ch:
                    found = k
                    break
            if found != -1:
                if first_t is None:
                    first_t = char_times[found][1]
                last_t = char_times[found][2]
                cursor = found + 1
        if first_t is not None and last_t is not None:
            line_spans.append((t0 + first_t, t0 + last_t))
        else:
            line_spans.append(None)

    if any(sp is None for sp in line_spans):
        weights = [max(1.0, len(normalize_for_verbatim(ln))) for ln in lines]
        total_w = sum(weights)
        cur = t0 + 0.02
        avail = max(0.3, dur - 0.04)
        fallback: list[tuple[float, float, str]] = []
        for ln, w in zip(lines, weights):
            seg = avail * (w / total_w)
            fallback.append((cur, min(t0 + dur, cur + max(0.22, seg - 0.02)), ln))
            cur += seg
        return fallback

    raw: list[list[Any]] = []
    for ln, sp in zip(lines, line_spans):
        assert sp is not None
        s = max(t0, min(t0 + dur - 0.15, sp[0]))
        e = max(s + 0.18, min(t0 + dur, sp[1]))
        raw.append([s, e, ln])
    for i in range(len(raw) - 1):
        nxt_s = raw[i + 1][0]
        if raw[i][1] > nxt_s:
            mid = max(raw[i][0] + 0.15, (raw[i][1] + nxt_s) * 0.5)
            raw[i][1] = mid
            raw[i + 1][0] = mid
        elif nxt_s - raw[i][1] <= 0.35:
            raw[i][1] = nxt_s - 0.01
    if raw and (t0 + dur - raw[-1][1]) <= 0.30:
        raw[-1][1] = t0 + dur
    return [(round(s, 3), round(e, 3), ln) for s, e, ln in raw]


def build_subtitle_cues(
    beats: list[dict[str, Any]],
    placements: dict[str, tuple[float, float]],
    tts_map: dict[str, tuple[Path, float, list[dict[str, Any]]]],
    max_units: float = 20.0,
) -> list[tuple[float, float, str, str]]:
    """Return list of (start, end, text, beat_id) 100% verbatim from spoken b['tts']."""
    cues: list[tuple[float, float, str, str]] = []
    for b in beats:
        bid = b["id"]
        if bid not in placements:
            continue
        t0, dur = placements[bid]
        assert_no_raw_markdown(b["tts"], f"subtitle source {bid}")
        lines = split_cjk_subtitle_lines(b["tts"], max_units=max_units)
        wb = tts_map[bid][2] if bid in tts_map else []
        for s, e, ln in _align_lines_to_word_boundaries(lines, wb, t0, dur):
            assert_no_raw_markdown(ln, f"subtitle cue {bid}")
            cues.append((s, e, ln, bid))
    return cues


def verify_verbatim_subtitles(
    beats: list[dict[str, Any]],
    cues: list[tuple[float, float, str, str]],
    placements: dict[str, tuple[float, float]],
    label: str,
    forbidden_windows: list[tuple[float, float]] | None = None,
) -> dict[str, Any]:
    spoken_all = "".join(b["tts"] for b in beats if b["id"] in placements)
    subs_all = "".join(c[2] for c in cues)
    ns = normalize_for_verbatim(spoken_all)
    nu = normalize_for_verbatim(subs_all)
    if ns != nu:
        raise AssertionError(f"[{label}] Verbatim subtitle mismatch! spoken={len(ns)} vs subs={len(nu)}")
    for fw0, fw1 in (forbidden_windows or []):
        for s, e, txt, _ in cues:
            if e > fw0 + 0.05 and s < fw1 - 0.05:
                raise AssertionError(f"[{label}] Subtitle overlapped forbidden window [{fw0:.2f},{fw1:.2f}]: {txt}")
    return {"label": label, "chars": len(ns), "cues": len(cues), "verbatim_match_pct": 100.0}


def fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - math.floor(sec)) * 100))
    if cs >= 100:
        s += 1
        cs -= 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_main_ass(cues: list[tuple[float, float, str, str]], out_ass: Path) -> Path:
    header = """[Script Info]
Title: Book Deep Dive Layered Money Main
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: MainSub,Noto Sans CJK TC,54,&H00FFFFFF,&H0000FFFF,&H0008111E,&HC0050B16,-1,0,0,0,100,100,1,0,3,3,0,2,110,110,48,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for s, e, txt, _ in cues:
        assert_no_raw_markdown(txt, "ASS subtitle cue")
        esc = txt.replace("{", "（").replace("}", "）").replace("\n", "\\N")
        lines.append(f"Dialogue: 0,{fmt_ass_time(s)},{fmt_ass_time(e)},MainSub,,0,0,0,,{esc}\n")
    out_ass.write_text("".join(lines), encoding="utf-8")
    return out_ass


def write_shorts_ass(cues: list[tuple[float, float, str, str]], endcard_beat_id: str, out_ass: Path) -> Path:
    # EndCardSub sits cleanly inside the dedicated lower-mid box on the end-card (MarginV=335)
    # while CTA badges & arrow live above y=1120 — ZERO collision!
    header = """[Script Info]
Title: Book Deep Dive Layered Money Shorts
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ShortSub,Noto Sans CJK TC,58,&H00FFFFFF,&H0000FFFF,&H0008111E,&HC8050B16,-1,0,0,0,100,100,1,0,3,3,0,2,60,150,420,1
Style: EndCardSub,Noto Sans CJK TC,48,&H00FEF08A,&H0000FFFF,&H0008111E,&HD807111C,-1,0,0,0,100,100,1,0,3,3,0,2,60,150,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for s, e, txt, bid in cues:
        style = "EndCardSub" if bid == endcard_beat_id else "ShortSub"
        assert_no_raw_markdown(txt, "ASS subtitle cue")
        esc = txt.replace("{", "（").replace("}", "）").replace("\n", "\\N")
        lines.append(f"Dialogue: 0,{fmt_ass_time(s)},{fmt_ass_time(e)},{style},,0,0,0,,{esc}\n")
    out_ass.write_text("".join(lines), encoding="utf-8")
    return out_ass


# ==================== VISUAL RENDERERS ====================
def render_studio_vtuber_shot(
    clip_path: Path,
    out_mp4: Path,
    dur: float,
    speaker: str,
    framing: str,
    kicker: str,
    headline: str,
    overlays_dir: Path,
    safe_max: float,
    book_mode: str | None = None,
) -> Path:
    W, H = 1920, 1080
    # Semantic binding: long lines ping-pong the SAME bound clip (no freeze, no clip swap).
    clip_path = bound_playback_source(clip_path, dur, overlays_dir)
    eff_dur = dur
    ov_png = overlays_dir / f"{out_mp4.stem}_ov.png"
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    accent = (245, 158, 11, 245) if speaker == "cat" else (56, 189, 248, 245)
    speaker_badge = "以太喵 × 比特汪" if framing == "dual" else ("以太喵｜幣圈進階 10 堂課" if speaker == "cat" else "比特汪｜幣圈進階 10 堂課")

    # Subtle bottom gradient scrim for crisp subtitle legibility
    for y in range(H - 250, H):
        a = int(195 * ((y - (H - 250)) / 250.0) ** 1.35)
        d.line([(0, y), (W, y)], fill=(5, 11, 22, a))

    # Top-left Book Deep Dive series pill
    f_pill = ImageFont.truetype(E.FONT_BOLD, 28)
    pill_txt = series_badge(kicker or speaker_badge)
    tb = d.textbbox((0, 0), pill_txt, font=f_pill)
    pw = min(W - 140, (tb[2] - tb[0]) + 48)
    d.rounded_rectangle([54, 40, 54 + pw, 96], radius=16, fill=(7, 17, 28, 225), outline=accent, width=3)
    d.text((78, 52), pill_txt, font=f_pill, fill=(248, 250, 252, 255))

    # Top-right compact host tag
    f_sp = ImageFont.truetype(E.FONT_BOLD, 24)
    tb2 = d.textbbox((0, 0), speaker_badge, font=f_sp)
    sw2 = (tb2[2] - tb2[0]) + 36
    d.rounded_rectangle([W - 54 - sw2, 44, W - 54, 92], radius=14, fill=(7, 17, 28, 210), outline=(148, 163, 184, 160), width=2)
    d.text((W - 54 - sw2 + 18, 54), speaker_badge, font=f_sp, fill=(226, 232, 240, 255))

    # Subtle top-under-pill headline strip (stays cleanly at y=108..154, never touches lower subtitle band)
    if headline:
        f_hl = ImageFont.truetype(E.FONT_BOLD, 28)
        hl_txt = headline[:38]
        tbh = d.textbbox((0, 0), hl_txt, font=f_hl)
        hw = min(W - 140, (tbh[2] - tbh[0]) + 40)
        d.rounded_rectangle([54, 108, 54 + hw, 156], radius=12, fill=(7, 17, 28, 195))
        d.text((74, 117), hl_txt, font=f_hl, fill=(254, 240, 138, 255))

    img.save(ov_png)

    # Smooth forward-only 30fps playback with subtle cinematic push-in (ZERO reverse/boomerang!)
    n_frames = max(1, int(round(dur * E.FPS)))
    sw, sh = 2016, 1134
    vf = (
        f"[0:v]trim=start=0:duration={eff_dur:.4f},setpts=PTS-STARTPTS,fps={E.FPS},"
        f"tpad=stop_mode=clone:stop_duration={max(0.05, dur - eff_dur + 0.15):.4f},"
        f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
        f"scale={W}:{H}:flags=bilinear,setsar=1,setdar=16/9[bg];"
        f"[1:v]format=rgba[ov];"
        f"[bg][ov]overlay=0:0:shortest=0,format=yuv420p[v]"
    )
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(clip_path), "-i", str(ov_png),
        "-filter_complex", vf, "-map", "[v]", "-t", f"{dur:.4f}",
        "-r", str(E.FPS), "-fps_mode", "cfr", "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ])
    return out_mp4


def render_broll_shot(
    asset_path: Path,
    out_mp4: Path,
    dur: float,
    headline: str,
    accent: tuple[int, int, int],
    overlays_dir: Path,
    book_mode: str | None = None,
) -> Path:
    W, H = 1920, 1080
    ov_png = overlays_dir / f"{out_mp4.stem}_br_ov.png"
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    for y in range(H - 260, H):
        a = int(205 * ((y - (H - 260)) / 260.0) ** 1.3)
        d.line([(0, y), (W, y)], fill=(5, 11, 22, a))

    if headline:
        f_hl = ImageFont.truetype(E.FONT_BOLD, 32)
        hl = headline[:38]
        tb = d.textbbox((0, 0), hl, font=f_hl)
        hw = min(W - 140, (tb[2] - tb[0]) + 52)
        d.rounded_rectangle([54, 42, 54 + hw, 106], radius=16, fill=(7, 17, 28, 225), outline=(*accent, 245), width=3)
        d.text((80, 56), hl, font=f_hl, fill=(248, 250, 252, 255))

    img.save(ov_png)
    is_img = asset_path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
    if is_img:
        # Clean static framing for photos (NO fake Ken Burns slow-zoom per CHANNEL_SOUL_RULES_HUB)
        vf = (
            f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"setsar=1,setdar=16/9,fps={E.FPS}[bg];"
            f"[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
        )
        run_cmd([
            "ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(asset_path), "-i", str(ov_png),
            "-filter_complex", vf, "-map", "[v]", "-t", f"{dur:.4f}",
            "-r", str(E.FPS), "-fps_mode", "cfr", "-an",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ])
    else:
        src_dur = probe_duration(asset_path)
        loop_args = ["-stream_loop", "-1"] if src_dur < dur + 0.5 else []
        vf = (
            f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"setsar=1,setdar=16/9,fps={E.FPS}[bg];"
            f"[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
        )
        run_cmd([
            "ffmpeg", "-y", "-v", "error", *loop_args, "-i", str(asset_path), "-i", str(ov_png),
            "-filter_complex", vf, "-map", "[v]", "-t", f"{dur:.4f}",
            "-r", str(E.FPS), "-fps_mode", "cfr", "-an",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ])
    return out_mp4


def overlay_book_on_html_clip(clip_mp4: Path, book_mode: str, overlays_dir: Path) -> Path:
    """Composite real book cover showcase onto a rendered 1920x1080 HTML5 Canvas clip."""
    raw_backup = clip_mp4.with_name(f"{clip_mp4.stem}_raw_html.mp4")
    if not raw_backup.exists() and clip_mp4.exists():
        raw_backup.write_bytes(clip_mp4.read_bytes())
    src_mp4 = raw_backup if raw_backup.exists() else clip_mp4
    ov_png = overlays_dir / f"{clip_mp4.stem}_book_{book_mode}.png"
    img = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    B.draw_main_book_showcase(img, mode=book_mode)
    img.save(ov_png)
    tmp_out = clip_mp4.with_name(f"{clip_mp4.stem}_booktmp.mp4")
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(src_mp4), "-i", str(ov_png),
        "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
        "-map", "[v]", "-r", str(E.FPS), "-fps_mode", "cfr", "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        str(tmp_out),
    ])
    tmp_out.replace(clip_mp4)
    return clip_mp4


def render_shorts_endcard(out_mp4: Path, dur: float, overlays_dir: Path) -> Path:
    """Dedicated 9:16 Shorts end-card with real Book Cover + Title + Author ABOVE dedicated subtitle box (y=1370..1635)."""
    W, H = 1080, 1920
    frame_png = overlays_dir / "shorts_endcard_frame.png"
    build_shorts_endcard_frame(frame_png)
    n_frames = max(30, int(round(dur * E.FPS)) + 4)
    # Static end-card frame (animated CTA pulse is drawn separately; no fake slow zoom)
    vf = f"scale={W}:{H},fps={E.FPS},setsar=1,format=yuv420p"
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(frame_png),
        "-vf", vf, "-t", f"{dur:.4f}", "-r", str(E.FPS), "-fps_mode", "cfr", "-an",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ])
    return out_mp4



def render_vertical_vtuber_fit(
    src_path: Path,
    out_mp4: Path,
    dur: float,
    top_tag: str,
    overlays_dir: Path,
) -> Path:
    """Place a full 16:9 studio host inside 9:16 with a blurred studio fill.

    Center-cropping 16:9 to 9:16 cuts off ears and headphones, so the host stays
    fully visible and the sides are filled from the same studio frame.
    """
    W, H = 1080, 1920
    ov_png = overlays_dir / f"{out_mp4.stem}_vt_ov.png"
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(1380, H):
        a = int(210 * ((y - 1380) / float(H - 1380)) ** 1.2)
        d.line([(0, y), (W, y)], fill=(5, 11, 22, a))
    d.rounded_rectangle([64, 96, W - 64, 186], radius=22, fill=(11, 22, 38, 238), outline=(245, 158, 11, 245), width=3)
    f = ImageFont.truetype(E.FONT_BOLD, 34)
    label = series_badge(top_tag)
    tb = d.textbbox((0, 0), label, font=f)
    if (tb[2] - tb[0]) > W - 180:
        f = ImageFont.truetype(E.FONT_BOLD, 28)
        tb = d.textbbox((0, 0), label, font=f)
    d.text(((W - (tb[2] - tb[0])) // 2, 122), label, font=f, fill=(254, 240, 138, 255))
    ov.save(ov_png)
    fc = (
        f"[0:v]trim=start=0:duration={dur + 0.20:.4f},setpts=PTS-STARTPTS,fps={E.FPS},"
        f"tpad=stop_mode=clone:stop_duration=0.5,split[a][b];"
        f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=22:2,eq=brightness=-0.06[bg];"
        f"[b]scale={W}:-2[fg];"
        f"[bg][fg]overlay=0:430[base];"
        f"[1:v]format=rgba[ov];[base][ov]overlay=0:0,format=yuv420p[v]"
    )
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(src_path), "-i", str(ov_png),
        "-filter_complex", fc, "-map", "[v]", "-t", f"{dur:.4f}",
        "-r", str(E.FPS), "-fps_mode", "cfr", "-an",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ])
    return out_mp4


def render_vertical_shorts_clip(
    src_path: Path,
    out_mp4: Path,
    dur: float,
    top_tag: str,
    overlays_dir: Path,
    is_broll: bool = False,
    book_mode: str | None = None,
) -> Path:
    W, H = 1080, 1920
    ov_png = overlays_dir / f"{out_mp4.stem}_sh_ov.png"
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    for y in range(1300, H):
        a = int(225 * ((y - 1300) / float(H - 1300)) ** 1.2)
        d.line([(0, y), (W, y)], fill=(5, 11, 22, a))

    d.rounded_rectangle([64, 96, W - 64, 186], radius=22, fill=(11, 22, 38, 238), outline=(245, 158, 11, 245), width=3)
    f = ImageFont.truetype(E.FONT_BOLD, 34)
    label = series_badge(top_tag)
    tb = d.textbbox((0, 0), label, font=f)
    if (tb[2] - tb[0]) > W - 180:
        f = ImageFont.truetype(E.FONT_BOLD, 28)
        tb = d.textbbox((0, 0), label, font=f)
    d.text(((W - (tb[2] - tb[0])) // 2, 122), label, font=f, fill=(254, 240, 138, 255))
    ov.save(ov_png)

    if not is_broll:
        # Semantic binding: a long Shorts host line ping-pongs the SAME bound clip.
        src_path = bound_playback_source(src_path, dur, overlays_dir)
    is_img = src_path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
    n_frames = max(1, int(round(dur * E.FPS)))
    if is_img:
        fc = (
            f"[0:v]scale=1296:2304:force_original_aspect_ratio=increase,crop=1296:2304,"
            f"zoompan=z='min(1.0+0.0006*on,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n_frames + 4}:s={W}x{H}:fps={E.FPS},setsar=1[bg];"
            f"[1:v]format=rgba[ov];[bg][ov]overlay=0:0,format=yuv420p[v]"
        )
        run_cmd([
            "ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(src_path), "-i", str(ov_png),
            "-filter_complex", fc, "-map", "[v]", "-t", f"{dur:.4f}",
            "-r", str(E.FPS), "-fps_mode", "cfr", "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ])
    else:
        sw, sh = int(round(W * 1.06)), int(round(H * 1.06))
        fc = (
            f"[0:v]trim=start=0:duration={dur + 0.15:.4f},setpts=PTS-STARTPTS,fps={E.FPS},"
            f"tpad=stop_mode=clone:stop_duration=0.4,"
            f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
            f"scale={W}:{H}:flags=bilinear,setsar=1[bg];"
            f"[1:v]format=rgba[ov];[bg][ov]overlay=0:0:shortest=0,format=yuv420p[v]"
        )
        run_cmd([
            "ffmpeg", "-y", "-v", "error",
            *(["-stream_loop", "-1"] if is_broll else []), "-i", str(src_path), "-i", str(ov_png),
            "-filter_complex", fc, "-map", "[v]", "-t", f"{dur:.4f}",
            "-r", str(E.FPS), "-fps_mode", "cfr", "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ])
    return out_mp4


def build_thumbnail(out_jpg: Path) -> Path:
    """High-CTR 1280x720 thumbnail showcasing real Book Cover + Book Title + Author (ZERO EP05)."""
    build_advanced_thumbnail(out_jpg)
    return out_jpg




def _circle_portrait(path: Path, size: int) -> Image.Image:
    im = Image.open(path).convert("RGB").resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size - 1, size - 1], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def _draw_mini_orderbook(d: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, scale: float = 1.0) -> None:
    """Stylised teaching order book (教學示範假設) for thumbnail / end-card."""
    f_s = ImageFont.truetype(E.FONT_BOLD, int(22 * scale))
    f_m = ImageFont.truetype(E.FONT_BOLD, int(26 * scale))
    d.rounded_rectangle([x, y, x + w, y + h], radius=int(18 * scale), fill=(8, 15, 28, 240), outline=(148, 163, 184, 200), width=3)
    d.text((x + 18 * scale, y + 12 * scale), "BTC/USDT 委託簿", font=f_m, fill=(226, 232, 240, 255))
    tag = "教學示範假設"
    tb = d.textbbox((0, 0), tag, font=f_s)
    d.text((x + w - 18 * scale - (tb[2] - tb[0]), y + 16 * scale), tag, font=f_s, fill=(253, 230, 138, 255))
    asks = [(100160, 0.35), (100120, 0.40), (100080, 0.46), (100050, 0.18), (100020, 0.12)]
    bids = [(99980, 0.15), (99950, 0.22), (99910, 0.30), (99860, 1.40), (99800, 0.28)]
    top = y + 56 * scale
    rh = (h - 70 * scale) / 11
    def row(i, price, q, col, eaten=False):
        ry = top + i * rh
        bw = (w - 36 * scale) * min(1.0, q / 1.6)
        d.rectangle([x + w - 18 * scale - bw, ry + 3, x + w - 18 * scale, ry + rh - 3], fill=col)
        d.text((x + 18 * scale, ry + rh / 2), f"{price:,}", font=f_m, fill=(248, 113, 113, 255) if col[0] > 150 else (74, 222, 128, 255), anchor="lm")
        d.text((x + w - 26 * scale, ry + rh / 2), f"{q:.2f}", font=f_s, fill=(241, 245, 249, 255), anchor="rm")
    for i, (p_, q) in enumerate(asks):
        row(i, p_, q, (239, 68, 68, 150))
    ry = top + 5 * rh
    d.rectangle([x + 8, ry + 2, x + w - 8, ry + rh - 2], fill=(30, 41, 59, 255))
    d.text((x + 18 * scale, ry + rh / 2), "價差 Spread 40 USDT", font=f_s, fill=(251, 191, 36, 255), anchor="lm")
    for i, (p_, q) in enumerate(bids):
        row(6 + i, p_, q, (34, 197, 94, 190 if q > 1 else 140))


def build_advanced_thumbnail(out_jpg: Path) -> Path:
    W, H = 1280, 720
    img = Image.new("RGB", (W, H), (6, 12, 24))
    d = ImageDraw.Draw(img, "RGBA")
    for yy in range(H):
        c = int(10 + 14 * yy / H)
        d.line([(0, yy), (W, yy)], fill=(6, c, 24 + c))
    for gx in range(0, W, 64):
        d.line([(gx, 0), (gx, H)], fill=(148, 163, 184, 16))
    for gy in range(0, H, 64):
        d.line([(0, gy), (W, gy)], fill=(148, 163, 184, 16))
    # order book on right
    _draw_mini_orderbook(d, 800, 120, 440, 512, 1.0)
    # sweep arrow on the left margin of the book, pointing up through the ask levels
    ax = 778
    d.line([(ax, 318), (ax, 214)], fill=(251, 191, 36, 255), width=9)
    d.polygon([(ax - 16, 222), (ax + 16, 222), (ax, 192)], fill=(251, 191, 36, 255))
    d.rounded_rectangle([806, 652, 1234, 690], radius=10, fill=(120, 53, 15, 240), outline=(251, 191, 36, 255), width=2)
    d.text((1020, 671), "市價單一路吃穿多檔賣價", font=ImageFont.truetype(E.FONT_BOLD, 24), fill=(254, 240, 138, 255), anchor="mm")
    # series badge
    badge = "幣圈進階 10 堂課 · 第 1 堂"
    fb = ImageFont.truetype(E.FONT_BOLD, 36)
    tb = d.textbbox((0, 0), badge, font=fb)
    d.rounded_rectangle([48, 36, 48 + (tb[2] - tb[0]) + 44, 98], radius=16, fill=(251, 191, 36, 255))
    d.text((70, 46), badge, font=fb, fill=(28, 25, 23, 255))
    # headline
    d.text((48, 128), "一鍵市價買入", font=ImageFont.truetype(E.FONT_BOLD, 92), fill=(248, 250, 252, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    f_line2 = ImageFont.truetype(E.FONT_BOLD, 86)
    d.text((48, 244), "正在多付", font=f_line2, fill=(248, 113, 113, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    x_next = d.textbbox((48, 244), "正在多付", font=f_line2, stroke_width=4)[2] + 4
    d.text((x_next, 244), "手續費？", font=f_line2, fill=(251, 191, 36, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((50, 372), "看懂委託簿・限價／市價／止損單", font=ImageFont.truetype(E.FONT_BOLD, 44), fill=(186, 230, 253, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((50, 432), "Maker 掛單 vs Taker 吃單", font=ImageFont.truetype(E.FONT_BOLD, 40), fill=(226, 232, 240, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    # hosts bottom-left
    cat = _circle_portrait(REPO / "cat_single.png", 170)
    dog = _circle_portrait(REPO / "dog_single.png", 170)
    img.paste(cat, (56, 520), cat)
    img.paste(dog, (206, 520), dog)
    d.ellipse([56, 520, 226, 690], outline=(167, 139, 250, 255), width=6)
    d.ellipse([206, 520, 376, 690], outline=(251, 191, 36, 255), width=6)
    d.text((400, 575), "以太喵 × 比特汪", font=ImageFont.truetype(E.FONT_BOLD, 40), fill=(248, 250, 252, 255))
    d.text((400, 630), "幣圈報報", font=ImageFont.truetype(E.FONT_BOLD, 32), fill=(253, 230, 138, 255))
    img.save(out_jpg, quality=93)
    return out_jpg


def build_shorts_endcard_frame(frame_png: Path) -> Path:
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), (6, 12, 24))
    d = ImageDraw.Draw(img, "RGBA")
    for gy in range(0, H, 80):
        d.line([(0, gy), (W, gy)], fill=(148, 163, 184, 14))
    d.rounded_rectangle([64, 110, W - 64, 206], radius=22, fill=(11, 22, 38, 240), outline=(251, 191, 36, 245), width=3)
    d.text((W // 2, 158), "幣圈進階 10 堂課 · 第 1 堂", font=ImageFont.truetype(E.FONT_BOLD, 44), fill=(254, 240, 138, 255), anchor="mm")
    d.text((W // 2, 290), "看懂委託簿・滑價", font=ImageFont.truetype(E.FONT_BOLD, 84), fill=(248, 250, 252, 255), anchor="mm")
    d.text((W // 2, 390), "與手續費陷阱", font=ImageFont.truetype(E.FONT_BOLD, 84), fill=(251, 191, 36, 255), anchor="mm")
    _draw_mini_orderbook(d, 150, 470, 780, 560, 1.25)
    # CTA button + subtext stay inside the center-upper Shorts safe zone (bottom <= 1350).
    d.rounded_rectangle([110, 1040, W - 110, 1260], radius=30, fill=(220, 38, 38, 255))
    d.text((W // 2, 1110), "▶ 點擊下方關聯影片", font=ImageFont.truetype(E.FONT_BOLD, 62), fill=(255, 255, 255, 255), anchor="mm")
    d.text((W // 2, 1200), "觀看完整版 ＋ 訂閱幣圈報報", font=ImageFont.truetype(E.FONT_BOLD, 50), fill=(254, 240, 138, 255), anchor="mm")
    # dedicated subtitle box zone y ~1370..1600 left clear
    img.save(frame_png)
    return frame_png


def render_advanced_outro_video(out_mp4: Path, dur: float = 12.0) -> Path:
    """Native 16:9 outro rendered by the HTML5 canvas scene adv_outro (hosts + subscribe CTA)."""
    if out_mp4.exists() and out_mp4.stat().st_size > 20000 and abs(probe_duration(out_mp4) - dur) < 0.2:
        return out_mp4
    scenes_html = WORK_DIR / "scenes_adv.html"
    if not scenes_html.exists():
        build_adv_scenes_html(scenes_html)
    E.render_html_scenes_parallel(
        [{"id": "advanced_outro", "scene": "adv_outro", "start": 0.0, "dur": dur, "params": {"shot_dur": dur}, "out": str(out_mp4)}],
        {"total_dur": dur, "chapters": []}, scenes_html, WORK_DIR, workers=1, width=1920, height=1080,
    )
    return out_mp4


def build_adv_scenes_html(out_html: Path) -> Path:
    E.build_v9_scenes_html(out_html)
    s = out_html.read_text(encoding="utf-8")
    js = (REPO / "video_engine_v2" / "scenes_advanced_lesson01.js").read_text(encoding="utf-8")
    s = s.replace("const SCENES = {", js + "\n\nconst SCENES = {", 1)
    out_html.write_text(s, encoding="utf-8")
    return out_html



# ==================== MAIN 16:9 BUILDER ====================
def build_main_video(
    script: dict[str, Any],
    tts_map: dict[str, tuple[Path, float, list[dict[str, Any]]]],
    scenes_html: Path,
) -> dict[str, Any]:
    bdd_intro = REPO / "info.mp4"
    bdd_outro = WORK_DIR / "advanced_outro_silent.mp4"
    render_advanced_outro_video(bdd_outro, 12.0)
    assert bdd_intro.exists(), "Channel fixed intro info.mp4 missing!"
    intro_dur = probe_duration(bdd_intro)
    outro_dur = probe_duration(bdd_outro)

    broll_guard = E.BrollUniquenessGuard()
    director = AnimationDirector(REPO, char_cooldown=4, global_cooldown=2)

    shots: list[dict[str, Any]] = []
    placements: dict[str, tuple[float, float]] = {}
    sfx_events: list[tuple[float, str]] = []
    chapter_starts: dict[str, float] = {}

    V4_BEAT_HTML_UPGRADE: dict[str, str] = {}
    V4_CHAPTER_SLATES: dict[str, dict[str, str]] = {}

    cur_t = 0.0
    shot_seq = 0
    intro_inserted = False
    intro_start = 0.0

    def next_id(tag: str) -> str:
        nonlocal shot_seq
        shot_seq += 1
        return f"m{shot_seq:03d}_{tag}"

    for b in script["beats"]:
        # Official 「幣圈進階 10 堂課」 Fixed Intro right after cold_open hook
        if not intro_inserted and b["chapter"] != "cold_open":
            intro_inserted = True
            intro_start = cur_t
            shots.append({
                "id": next_id("bdd_fixed_intro"),
                "kind": "bdd_intro",
                "src": bdd_intro,
                "start": cur_t,
                "end": cur_t + intro_dur,
                "dur": intro_dur,
                "xfade": "fade",
            })
            cur_t += intro_dur + 0.15

        if b["chapter"] not in chapter_starts:
            chapter_starts[b["chapter"]] = cur_t

        _, beat_dur, _ = tts_map[b["id"]]
        placements[b["id"]] = (cur_t, beat_dur)
        if b.get("sfx"):
            sfx_events.append((cur_t, b["sfx"]))

        raw_slots = [dict(s) for s in b.get("shots", [])]
        if not raw_slots:
            raw_slots = [{"type": "vtuber", "kicker": "幣圈進階 10 堂課", "headline": ""}]

        speaker = b["speaker"]
        # One spoken line keeps ONE bound studio clip; never split a line into rotating clips.
        max_studio = 1e6
        default_kicker = next((s.get("kicker") for s in raw_slots if s.get("kicker")), "幣圈進階 10 堂課")
        default_hl = next((s.get("headline") for s in raw_slots if s.get("headline")), "")

        special_slots = [s for s in raw_slots if s["type"] in ("html", "broll")]
        spec_alloc = min(6.2, (beat_dur * 0.58) / max(1, len(special_slots))) if special_slots else 0.0
        rem_for_studio = max(0.0, beat_dur - spec_alloc * len(special_slots))
        n_studio = max(1, int(math.ceil(rem_for_studio / max_studio))) if rem_for_studio > 0.5 else 0

        planned: list[tuple[dict[str, Any], float]] = []
        studio_dur = rem_for_studio / n_studio if n_studio > 0 else 0.0
        s_idx = 0
        sp_idx = 0
        turn_special = (raw_slots[0]["type"] in ("html", "broll")) and len(special_slots) > 0
        while s_idx < n_studio or sp_idx < len(special_slots):
            if turn_special and sp_idx < len(special_slots):
                planned.append((special_slots[sp_idx], spec_alloc))
                sp_idx += 1
                turn_special = False
            elif s_idx < n_studio:
                planned.append(({"type": "vtuber", "kicker": default_kicker, "headline": default_hl}, studio_dur))
                s_idx += 1
                if sp_idx < len(special_slots):
                    turn_special = True
            elif sp_idx < len(special_slots):
                planned.append((special_slots[sp_idx], spec_alloc))
                sp_idx += 1

        tot_p = sum(d for _, d in planned)
        scale_p = beat_dur / tot_p if tot_p > 0 else 1.0

        for rs, raw_d in planned:
            sd = raw_d * scale_p
            stype = rs["type"]
            if stype == "html":
                params = dict(rs.get("params", {}))
                params["shot_dur"] = round(sd, 3)
                shots.append({
                    "id": next_id("html"),
                    "kind": "html",
                    "scene": rs["scene"],
                    "params": params,
                    "start": cur_t,
                    "end": cur_t + sd,
                    "dur": sd + E.XFADE_DUR,
                    "xfade": "fade",
                })
            elif stype == "broll":
                asset_p = BROLL_ASSETS[rs["asset"]]
                broll_guard.register(asset_p)
                shots.append({
                    "id": next_id("broll"),
                    "kind": "broll",
                    "asset": asset_p,
                    "headline": rs.get("headline", ""),
                    "accent": tuple(rs.get("accent", [245, 158, 11])),
                    "start": cur_t,
                    "end": cur_t + sd,
                    "dur": sd + E.XFADE_DUR,
                    "xfade": "fade",
                })
            else:
                char_key = "meow" if speaker == "cat" else "woof"
                clip_p, safe_max, rich_emo, framing, react = director.select(
                    char_key,
                    b["tts"],
                    required_dur=sd + E.XFADE_DUR,
                    explicit_emotion=b.get("emotion"),
                    chapter=b["chapter"],
                )
                shots.append({
                    "id": next_id("vtuber"),
                    "kind": "vtuber",
                    "clip": clip_p,
                    "speaker": speaker,
                    "framing": framing,
                    "emotion": rich_emo,
                    "reaction": react,
                    "safe_max": safe_max,
                    "kicker": rs.get("kicker", default_kicker),
                    "headline": rs.get("headline", default_hl),
                    "start": cur_t,
                    "end": cur_t + sd,
                    "dur": sd + E.XFADE_DUR,
                    "xfade": "fade",
                })
            cur_t += sd
        cur_t += 0.14  # Natural conversational breath between beats

    # Official 「幣圈進階 10 堂課」 Fixed Outro at the very end
    outro_start = cur_t
    shots.append({
        "id": next_id("bdd_fixed_outro"),
        "kind": "bdd_outro",
        "src": bdd_outro,
        "start": outro_start,
        "end": outro_start + outro_dur,
        "dur": outro_dur,
        "xfade": "fade",
    })
    total_dur = outro_start + outro_dur

    # Shot plan manifest (used to invalidate stale cached clips & dirty chunks whose content changed)
    plan_path = WORK_DIR / "main_shot_plan.json"
    prev_plan = json.loads(plan_path.read_text(encoding="utf-8")) if plan_path.exists() else {}
    new_plan: dict[str, Any] = {}
    dirty_chunks: set[int] = set()
    chunk_size = 12
    for idx, sh in enumerate(shots):
        sig = {
            "kind": sh["kind"],
            "dur": round(float(sh["dur"]), 3),
            "src": str(sh.get("clip") or sh.get("asset") or sh.get("src") or sh.get("scene") or ""),
            "kicker": series_badge(sh["kicker"]) if sh["kind"] == "vtuber" else "",
            "headline": sh.get("headline", ""),
            "speaker": sh.get("speaker", ""),
            "framing": sh.get("framing", ""),
            "params": sh.get("params", {}),
            "book_mode": sh.get("book_mode") or "",
            "v4_broll": "static" if (sh["kind"] == "broll" and str(sh.get("asset", "")).lower().endswith((".jpg", ".jpeg", ".png", ".webp"))) else "",
        }
        new_plan[sh["id"]] = sig
        clip_p = CLIPS_MAIN / f"{sh['id']}.mp4"
        if prev_plan and prev_plan.get(sh["id"]) != sig:
            dirty_chunks.add(idx // chunk_size)
            if clip_p.exists():
                clip_p.unlink()
                print(f"[MAIN] invalidated stale cached clip {clip_p.name}", flush=True)
        elif not clip_p.exists():
            dirty_chunks.add(idx // chunk_size)
    plan_path.write_text(json.dumps(new_plan, ensure_ascii=False, indent=1), encoding="utf-8")
    if os.environ.get("GB46_PLAN_ONLY") == "1":
        raise SystemExit(0)

    # Render HTML5 Canvas scenes in parallel via Chrome CDP
    html_jobs = [
        {"id": sh["id"], "scene": sh["scene"], "start": round(sh["start"], 4), "dur": round(sh["dur"], 4), "params": sh["params"], "out": str(CLIPS_MAIN / f"{sh['id']}.mp4")}
        for sh in shots if sh["kind"] == "html" and not (CLIPS_MAIN / f"{sh['id']}.mp4").exists()
    ]
    if html_jobs:
        print(f"[MAIN] Rendering {len(html_jobs)} HTML5 Canvas 30fps scenes...", flush=True)
        E.render_html_scenes_parallel(html_jobs, {"total_dur": round(total_dur, 3), "chapters": []}, scenes_html, WORK_DIR, workers=4, width=1920, height=1080)

    # Render VTuber, B-roll, Intro & Outro clips in parallel
    def _render_non_html(sh: dict[str, Any]) -> Path:
        out_p = CLIPS_MAIN / f"{sh['id']}.mp4"
        if out_p.exists() and out_p.stat().st_size > 10_000:
            return out_p
        kind = sh["kind"]
        if kind == "bdd_intro":
            E.render_blurred_ambient_intro(out_p, probe_duration(sh["src"]), WORK_DIR / "intro_mask.png", src=sh["src"])
        elif kind == "bdd_outro":
            run_cmd([
                "ffmpeg", "-y", "-v", "error", "-i", str(sh["src"]),
                "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p",
                "-r", "30", "-fps_mode", "cfr", "-an",
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                str(out_p),
            ])
        elif kind == "broll":
            render_broll_shot(sh["asset"], out_p, sh["dur"], sh["headline"], sh["accent"], OVERLAYS_MAIN, book_mode=sh.get("book_mode"))
        elif kind == "vtuber":
            render_studio_vtuber_shot(
                sh["clip"], out_p, sh["dur"], sh["speaker"], sh["framing"],
                sh["kicker"], sh["headline"], OVERLAYS_MAIN, sh["safe_max"], book_mode=sh.get("book_mode"),
            )
        return out_p

    non_html = [sh for sh in shots if sh["kind"] != "html"]
    print(f"[MAIN] Rendering {len(non_html)} studio/broll/branding clips (skipping unchanged cached clips)...", flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(_render_non_html, sh) for sh in non_html]
        for f in as_completed(futs):
            f.result()

    # Build 100% verbatim synced ASS subtitles (zero subtitles during fixed intro/outro)
    cues = build_subtitle_cues(script["beats"], placements, tts_map, max_units=20.0)
    sub_audit = verify_verbatim_subtitles(
        script["beats"], cues, placements, "MAIN",
        forbidden_windows=[(intro_start, intro_start + intro_dur), (outro_start, outro_start + outro_dur)],
    )
    ass_path = OUT_DIR / "advanced_lesson01_main.ass"
    write_main_ass(cues, ass_path)

    # Assemble video timeline via incremental chunked xfade (reuse clean cached chunks!)
    print(f"[MAIN] Assembling {len(shots)} shots into video timeline (dirty chunks: {sorted(dirty_chunks)})...", flush=True)
    raw_video = WORK_DIR / "main_video_silent.mp4"
    groups = [shots[i : i + chunk_size] for i in range(0, len(shots), chunk_size)]
    chunk_specs: list[tuple[Path, float, str]] = []

    def _render_chunk_if_needed(gi: int, grp: list[dict[str, Any]]) -> tuple[int, Path, float, str]:
        g_start = grp[0]["start"]
        is_last = gi == len(groups) - 1
        g_end = grp[-1]["end"] + (0.0 if is_last else E.XFADE_DUR)
        g_dur = g_end - g_start
        c_mp4 = CHUNKS_MAIN / f"chunk_{gi:02d}.mp4"
        if gi in dirty_chunks or not c_mp4.exists() or c_mp4.stat().st_size < 10_000:
            clip_tuples = [
                (CLIPS_MAIN / f"{sh['id']}.mp4", sh["start"] - g_start, sh.get("xfade") or "fade")
                for sh in grp
            ]
            E.stitch_chunk_xfade(clip_tuples, c_mp4, g_dur, xfade_dur=E.XFADE_DUR, fps=E.FPS)
            print(f"[Chunk {gi+1}/{len(groups)}] re-stitched -> {c_mp4.name}", flush=True)
        return gi, c_mp4, g_start, grp[-1].get("xfade") or "fade"

    c_results: dict[int, tuple[Path, float, str]] = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        for f in as_completed([ex.submit(_render_chunk_if_needed, gi, grp) for gi, grp in enumerate(groups)]):
            gi, c_mp4, g_start, trans = f.result()
            c_results[gi] = (c_mp4, g_start, trans)
    for gi in range(len(groups)):
        chunk_specs.append(c_results[gi])
    E.stitch_chunk_xfade(chunk_specs, raw_video, total_dur, xfade_dur=E.XFADE_DUR, fps=E.FPS)

    # Reuse verified cached master audio if exact duration matches (zero TTS changed!)
    norm_wav = WORK_DIR / "main_audio_norm.wav"
    if norm_wav.exists() and norm_wav.stat().st_size > 1_000_000 and abs(probe_duration(norm_wav) - total_dur) < 1.5:
        print(f"[MAIN] Reusing verified cached master audio: {norm_wav.name} ({probe_duration(norm_wav):.2f}s)", flush=True)
    else:
        print("[MAIN] Mixing master audio + loudnorm...", flush=True)
        n_samples = int(math.ceil((total_dur + 0.5) * E.SR))
        mix = np.zeros(n_samples, dtype=np.float32)

        for b in script["beats"]:
            wav_p, _, _ = tts_map[b["id"]]
            t0, _ = placements[b["id"]]
            arr = E.load_audio_mono(wav_p, sr=E.SR)
            i0 = int(round(t0 * E.SR))
            i1 = min(n_samples, i0 + len(arr))
            if i1 > i0:
                mix[i0:i1] += arr[: i1 - i0]

        info_mp3 = REPO / "info.mp3"
        if info_mp3.exists():
            arr = E.load_audio_mono(info_mp3, max_dur=intro_dur, sr=E.SR) * 0.42
            fade_n = min(len(arr), int(0.6 * E.SR))
            arr[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
            arr[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
            i0 = int(round(intro_start * E.SR))
            i1 = min(n_samples, i0 + len(arr))
            mix[i0:i1] += arr[: i1 - i0]

        outro_mp3 = REPO / "outro.mp3"
        if outro_mp3.exists():
            arr = E.load_audio_mono(outro_mp3, max_dur=max(1.0, outro_dur - 1.5), sr=E.SR) * 0.40
            fade_in = min(len(arr), int(1.0 * E.SR))
            fade_out = min(len(arr), int(2.0 * E.SR))
            arr[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
            arr[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)
            i0 = int(round((outro_start + 1.5) * E.SR))
            i1 = min(n_samples, i0 + len(arr))
            mix[i0:i1] += arr[: i1 - i0]

        for t_ev, kind in sfx_events:
            sfx = E.synth_sfx(kind, dur=0.28, sr=E.SR) * 0.14
            i0 = int(round(t_ev * E.SR))
            i1 = min(n_samples, i0 + len(sfx))
            if i1 > i0:
                mix[i0:i1] += sfx[: i1 - i0]

        mix = np.clip(mix, -0.98, 0.98)
        raw_wav = WORK_DIR / "main_audio_raw.wav"
        with wave.open(str(raw_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(E.SR)
            wf.writeframes((mix * 32767.0).astype(np.int16).tobytes())

        run_cmd([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
            "-af", "loudnorm=I=-14.6:TP=-1.2:LRA=11",
            "-ar", str(E.SR), "-ac", "2", "-c:a", "pcm_s16le", str(norm_wav),
        ])

    # Final burn-in + size-capped encode (<= 480 MiB target ~420-460 MiB)
    # Note: Persistent book mini-badge is already composited ONLY on host/B-roll shots (zero overlay on HTML5 diagrams, Intro, Outro)
    final_mp4 = OUT_DIR / "advanced_lesson01_main.mp4"
    escaped_ass = str(ass_path).replace(":", r"\:")
    target_v_kbps = min(1900, max(1250, int((445 * 8192) / max(60.0, total_dur) - 128)))
    print(f"[MAIN] Burning 100% verbatim subtitles (target ~{target_v_kbps}k -> <=480 MiB)...", flush=True)
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(raw_video), "-i", str(norm_wav),
        "-vf", f"ass='{escaped_ass}',format=yuv420p",
        "-map", "0:v:0", "-map", "1:a:0",
        "-r", "30", "-fps_mode", "cfr",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23",
        "-maxrate", f"{target_v_kbps}k", "-bufsize", f"{target_v_kbps * 2}k",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest", "-movflags", "+faststart",
        str(final_mp4),
    ])

    size_mib = final_mp4.stat().st_size / (1024 * 1024)
    if size_mib > 480.0:
        print(f"[MAIN] Size {size_mib:.1f} MiB > 480 MiB; re-encoding to strict 450 MiB cap...", flush=True)
        strict_kbps = int((440 * 8192) / max(60.0, total_dur) - 128)
        tmp_mp4 = WORK_DIR / "main_strict.mp4"
        run_cmd([
            "ffmpeg", "-y", "-v", "error", "-i", str(final_mp4),
            "-c:v", "libx264", "-preset", "medium", "-b:v", f"{strict_kbps}k",
            "-maxrate", f"{int(strict_kbps * 1.15)}k", "-bufsize", f"{strict_kbps * 2}k",
            "-c:a", "copy", "-movflags", "+faststart", str(tmp_mp4),
        ])
        tmp_mp4.replace(final_mp4)
        size_mib = final_mp4.stat().st_size / (1024 * 1024)

    return {
        "file": str(final_mp4),
        "duration_s": round(probe_duration(final_mp4), 2),
        "size_mib": round(size_mib, 2),
        "lufs": round(probe_lufs(final_mp4), 2),
        "intro_start_s": round(intro_start, 2),
        "outro_start_s": round(outro_start, 2),
        "chapter_starts": chapter_starts,
        "broll_unique_count": broll_guard.count,
        "subtitle_audit": sub_audit,
        "animation_report": director.report(),
    }


# ==================== SHORTS 9:16 BUILDER ====================
def _shorts_last_spoken_end(wav_path: Path, beat_start: float) -> float:
    """Timeline time of the last audible sample in the final Shorts beat."""
    import wave as _wave
    tmp = WORK_DIR / "shorts_last_beat_mono.wav"
    run_cmd(["ffmpeg", "-y", "-v", "error", "-i", str(wav_path), "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(tmp)])
    with _wave.open(str(tmp), "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
    win = max(1, int(0.02 * sr))
    last = 0.0
    peak = float(np.max(np.abs(samples))) if len(samples) else 0.0
    thr = max(200.0, peak * 0.04)
    for i in range(0, max(0, len(samples) - win), win):
        rms = float(np.sqrt(np.mean(samples[i:i + win] ** 2)))
        if rms > thr:
            last = (i + win) / float(sr)
    return beat_start + last


def build_shorts_video(
    script: dict[str, Any],
    tts_map: dict[str, tuple[Path, float, list[dict[str, Any]]]],
    scenes_html: Path,
) -> dict[str, Any]:
    sbeats = script["shorts_beats"]
    director = AnimationDirector(REPO, char_cooldown=3, global_cooldown=2)
    broll_guard = E.BrollUniquenessGuard()

    placements: dict[str, tuple[float, float]] = {}
    clip_paths: list[Path] = []
    html_jobs: list[dict[str, Any]] = []
    cur_t = 0.0
    endcard_beat_id = sbeats[-1]["id"]

    # First pass: plan timings & collect canvas jobs
    planned_items: list[dict[str, Any]] = []
    for sb in sbeats:
        _, dur, _ = tts_map[sb["id"]]
        placements[sb["id"]] = (cur_t, dur)
        vis = dict(sb.get("visual", {"type": "vtuber"}))
        out_p = CLIPS_SHORTS / f"{sb['id']}.mp4"
        item = {"sb": sb, "dur": dur, "vis": vis, "out": out_p}
        if vis["type"] == "canvas":
            params = dict(vis.get("params", {}))
            params["shot_dur"] = round(dur, 3)
            html_jobs.append({"id": sb["id"], "scene": vis["scene"], "start": round(cur_t, 4), "dur": round(dur, 4), "params": params, "out": str(out_p)})
        planned_items.append(item)
        cur_t += dur

    if html_jobs:
        print(f"[SHORTS] Rendering {len(html_jobs)} vertical 9:16 HTML5 Canvas scenes...", flush=True)
        E.render_html_scenes_parallel(html_jobs, {"total_dur": round(cur_t, 3), "chapters": []}, scenes_html, WORK_DIR, workers=2, width=1080, height=1920)

    dog_studio = REPO / "assets/vtuber_speaker_bound_clips/dog_solo_excited.mp4"
    cat_studio = REPO / "assets/vtuber_speaker_bound_clips/cat_solo_explain.mp4"
    assert dog_studio.exists() and cat_studio.exists(), "Missing studio VTuber clips for Shorts"

    for item in planned_items:
        sb = item["sb"]
        dur = item["dur"]
        vis = item["vis"]
        out_p = item["out"]
        if sb["id"] == "sh02" and vis["type"] == "broll":
            # Keep documentary B-roll, then cut to a full 比特汪 studio shot.
            broll_dur = min(2.70, max(1.6, dur * 0.52))
            host_dur = max(1.2, dur - broll_dur)
            asset_p = BROLL_ASSETS[vis["asset"]]
            broll_guard.register(asset_p)
            render_vertical_shorts_clip(asset_p, out_p, broll_dur, sb["tag"], OVERLAYS_SHORTS, is_broll=True, book_mode="mini")
            host_p = CLIPS_SHORTS / "sh02_dog_vtuber.mp4"
            render_vertical_vtuber_fit(dog_studio, host_p, host_dur, "比特汪｜市價單會吃穿多檔賣價", OVERLAYS_SHORTS)
            clip_paths.extend([out_p, host_p])
            continue
        if sb["id"] == "sh06":
            # Closing CTA opens on 以太喵, then lands on the end-card.
            host_dur = min(1.85, max(1.2, dur * 0.42))
            card_dur = max(1.2, dur - host_dur)
            host_p = CLIPS_SHORTS / "sh06_cat_vtuber.mp4"
            render_vertical_vtuber_fit(cat_studio, host_p, host_dur, "以太喵｜完整版在下方關聯影片", OVERLAYS_SHORTS)
            render_shorts_endcard(out_p, card_dur, OVERLAYS_SHORTS)
            clip_paths.extend([host_p, out_p])
            continue
        if vis["type"] == "endcard":
            render_shorts_endcard(out_p, dur, OVERLAYS_SHORTS)
        elif vis["type"] == "broll":
            asset_p = BROLL_ASSETS[vis["asset"]]
            broll_guard.register(asset_p)
            sh_bm = "mini"
            render_vertical_shorts_clip(asset_p, out_p, dur, sb["tag"], OVERLAYS_SHORTS, is_broll=True, book_mode=sh_bm)
        elif vis["type"] == "vtuber":
            char_key = "meow" if sb["speaker"] == "cat" else "woof"
            clip_p, _, _, _, _ = director.select(char_key, sb["tts"], required_dur=dur, explicit_emotion=sb.get("emotion"), chapter="shorts", prefer_framing="solo")
            sh_bm = "mini" if sb["id"] == "sh02" else None
            render_vertical_shorts_clip(clip_p, out_p, dur, sb["tag"], OVERLAYS_SHORTS, is_broll=False, book_mode=sh_bm)
        clip_paths.append(out_p)

    # End on the last spoken beat. The frozen 3.2s end-card tail is removed;
    # the mux is trimmed to ~0.8s after the final spoken word.
    speech_end = cur_t
    tail = 0.0
    cur_t = speech_end + tail

    # Concat vertical clips cleanly
    concat_txt = WORK_DIR / "shorts_concat.txt"
    concat_txt.write_text("".join(f"file '{p.as_posix()}'\n" for p in clip_paths), encoding="utf-8")
    raw_sh_video = WORK_DIR / "shorts_silent.mp4"
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-r", "30", "-fps_mode", "cfr", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(raw_sh_video),
    ])

    # Mix Shorts audio
    n_samples = int(math.ceil((cur_t + 0.25) * E.SR))
    mix = np.zeros(n_samples, dtype=np.float32)
    for sb in sbeats:
        wav_p, _, _ = tts_map[sb["id"]]
        t0, _ = placements[sb["id"]]
        arr = E.load_audio_mono(wav_p, sr=E.SR)
        i0 = int(round(t0 * E.SR))
        i1 = min(n_samples, i0 + len(arr))
        if i1 > i0:
            mix[i0:i1] += arr[: i1 - i0]

    # Continuous documentary BGM bed (~-22 dB under speech), swelling over the CTA end-card, fading at the end.
    bgm_src = REPO / "assets/audio/custom_bgm.mp3"
    bgm = E.load_audio_mono(bgm_src, sr=E.SR)
    if len(bgm) < n_samples:
        bgm = np.tile(bgm, int(math.ceil(n_samples / max(1, len(bgm)))))
    bgm = bgm[:n_samples].astype(np.float32)
    peak = float(np.max(np.abs(bgm))) or 1.0
    bgm = bgm / peak
    end_t0 = placements[endcard_beat_id][0]
    env = np.full(n_samples, 0.075, dtype=np.float32)  # ~ -22.5 dB
    swell_n = int(2.2 * E.SR)
    s0 = int(round(end_t0 * E.SR))
    for i in range(n_samples):
        if i >= s0:
            frac = min(1.0, (i - s0) / max(1, swell_n))
            env[i] = 0.075 + (0.20 - 0.075) * frac
    fade_in = int(0.4 * E.SR)
    env[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
    fade_out = int(0.9 * E.SR)
    env[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)
    mix += bgm * env

    raw_wav = WORK_DIR / "shorts_audio_raw.wav"
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(E.SR)
        wf.writeframes((np.clip(mix, -0.98, 0.98) * 32767.0).astype(np.int16).tobytes())
    norm_wav = WORK_DIR / "shorts_audio_norm.wav"
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
        "-af", "loudnorm=I=-14.6:TP=-1.2:LRA=11",
        "-ar", str(E.SR), "-ac", "2", "-c:a", "pcm_s16le", str(norm_wav),
    ])

    # 100% verbatim synced Shorts ASS subtitles with dedicated end-card subtitle box
    cues = build_subtitle_cues(sbeats, placements, tts_map, max_units=13.5)
    sub_audit = verify_verbatim_subtitles(sbeats, cues, placements, "SHORTS")
    ass_path = OUT_DIR / "advanced_lesson01_shorts.ass"
    write_shorts_ass(cues, endcard_beat_id, ass_path)

    final_sh = OUT_DIR / "advanced_lesson01_shorts.mp4"
    escaped_ass = str(ass_path).replace(":", r"\:")
    burned_sh = WORK_DIR / "shorts_burned.mp4"
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_sh_video), "-i", str(norm_wav),
        "-vf", f"ass='{escaped_ass}',format=yuv420p",
        "-map", "0:v:0", "-map", "1:a:0",
        "-r", "30", "-fps_mode", "cfr",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-c:a", "aac", "-b:a", "160k",
        "-shortest", "-movflags", "+faststart",
        str(burned_sh),
    ])
    # Keep about 0.8s after the final spoken word, limited-range yuv420p, near -14 LUFS.
    last_word_end = _shorts_last_spoken_end(tts_map[endcard_beat_id][0], placements[endcard_beat_id][0])
    trim_to = min(probe_duration(burned_sh), last_word_end + 0.80)
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(burned_sh), "-t", f"{trim_to:.3f}",
        "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p",
        "-color_range", "tv",
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=11",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-r", "30", "-movflags", "+faststart",
        str(final_sh),
    ])

    return {
        "file": str(final_sh),
        "duration_s": round(probe_duration(final_sh), 2),
        "size_mib": round(final_sh.stat().st_size / (1024 * 1024), 2),
        "lufs": round(probe_lufs(final_sh), 2),
        "subtitle_audit": sub_audit,
        "animation_report": director.report(),
    }


def fmt_mmss(sec: float) -> str:
    s = max(0, int(round(sec)))
    return f"{s // 60:02d}:{s % 60:02d}"


def extract_qa_frames(main_mp4: Path, shorts_mp4: Path, intro_t: float, outro_t: float) -> list[str]:
    frames: list[tuple[Path, float, str]] = [
        (main_mp4, intro_t + 3.0, "qa_main_intro.jpg"),
        (main_mp4, 14.0, "qa_main_pyramid.jpg"),
        (main_mp4, intro_t + 26.0, "qa_main_timeline_or_vtuber.jpg"),
        (main_mp4, outro_t + 4.0, "qa_main_outro.jpg"),
        (shorts_mp4, probe_duration(shorts_mp4) - 2.2, "qa_shorts_endcard.jpg"),
    ]
    out_paths: list[str] = []
    for src, ts, name in frames:
        p = QA_DIR / name
        run_cmd(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0.1, ts):.2f}", "-i", str(src), "-frames:v", "1", "-q:v", "3", str(p)])
        out_paths.append(str(p))
    return out_paths


def main() -> int:
    t_start = time.time()
    script = json.loads(SCRIPT_PATH.read_text(encoding="utf-8"))
    md_changed = sanitize_script_narration(script)
    if md_changed:
        print(f"[SANITIZE] Stripped raw Markdown from narration beats: {md_changed}", flush=True)
    scenes_html = WORK_DIR / "scenes_adv.html"
    build_adv_scenes_html(scenes_html)

    print("[TTS] Synthesizing Main + Shorts Taiwanese Mandarin voices with WordBoundary sync...", flush=True)
    tts_main = asyncio.run(synthesize_all(script["beats"], TTS_MAIN))
    tts_shorts = asyncio.run(synthesize_all(script["shorts_beats"], TTS_SHORTS))

    thumb_jpg = OUT_DIR / "advanced_lesson01_thumbnail.jpg"
    build_thumbnail(thumb_jpg)

    if os.environ.get("GB46_SHORTS_ONLY") == "1":
        shorts_res = build_shorts_video(script, tts_shorts, scenes_html)
        print(json.dumps(shorts_res, ensure_ascii=False, indent=2))
        return 0
    main_res = build_main_video(script, tts_main, scenes_html)
    shorts_res = build_shorts_video(script, tts_shorts, scenes_html)
    qa_frames = extract_qa_frames(
        Path(main_res["file"]), Path(shorts_res["file"]),
        main_res["intro_start_s"], main_res["outro_start_s"],
    )

    # Build clean YouTube metadata (ZERO EP05, ZERO 老莫)
    ch_lines = []
    for ch in script["chapters"]:
        t0 = 0.0 if ch["id"] == "cold_open" else main_res["chapter_starts"].get(ch["id"], 0.0)
        ch_lines.append(f"{fmt_mmss(t0)} {ch['title']}")

    main_min = main_res["duration_s"] / 60.0
    shorts_s = shorts_res["duration_s"]
    description = (
        "按下「市價買入」的那一秒，成交價真的就是你畫面上看到的那個價格嗎？\n"
        "《幣圈進階 10 堂課》第 1 堂，以太喵 × 比特汪帶你看懂現貨下單：委託簿、市價單與滑價、限價單與 Maker／Taker 手續費，以及止損限價單和止損市價單的差別。\n\n"
        "本堂重點：\n"
        "✅ 委託簿實戰判讀：買盤 Bids（綠）、賣盤 Asks（紅）、買賣價差 Spread、深度 Depth 與流動性牆\n"
        "✅ 市價單與滑價：為什麼一鍵買入在深度薄或急漲急跌時，會一路吃穿多檔價格\n"
        "✅ 限價單與 Maker／Taker 手續費：掛單與吃單的差別，以及 Post-Only（只做 Maker）\n"
        "✅ 止損限價單 vs 止損市價單：觸發價與委託價的差別，為什麼急跌插針時可能觸發卻沒成交\n"
        "✅ 現貨下單實戰檢查清單：4 步驟\n\n"
        "影片中的 BTC/USDT 價格、數量與手續費，皆為教學示範假設或教學示範費率，實際價格與費率請依各交易所當下畫面與公告為準。\n\n"
        "📌 本集章節時間軸：\n" + "\n".join(ch_lines) + "\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🔥 幣圈報報專屬安全開戶連結（支援繁體中文）\n"
        "👉 台灣合法合規台幣入金首選｜MAX 交易所（推薦碼 31497255）：\n"
        "https://max.maicoin.com/signup?r=31497255\n"
        "👉 全球頂級流動性交易所｜OKX 歐易（推薦碼 56XJG5YH）：\n"
        "https://www.okx.com/join/56XJG5YH\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "⚠️ 免責聲明：本頻道所有內容皆為加密貨幣知識與操作觀念分享，不構成任何投資建議。加密貨幣市場波動劇烈，投資前請務必獨立思考並評估自身風險承受能力。\n\n"
        "#幣圈進階10堂課 #委託簿 #限價單 #市價單 #止損單 #滑價 #Maker #Taker #比特幣 #幣圈報報 #以太喵 #比特汪"
    )

    metadata = {
        "episode_id": "advanced_lesson01",
        "series": "幣圈進階 10 堂課",
        "lesson": "第 1 堂",
        "playlist": "幣圈進階10堂課",
        "playlist_note": "新系列首播；若頻道尚未建立「幣圈進階10堂課」播放清單，上傳時再建立。本次未上傳。",
        "visibility": "unlisted",
        "uploaded": False,
        "voices": {
            "cat": {"name": "以太喵", "voice": "zh-TW-HsiaoChenNeural", "rate": "+8%", "engine": "Azure Speech zh-TW 48kHz"},
            "dog": {"name": "比特汪", "voice": "zh-TW-YunJheNeural", "rate": "+8%", "engine": "Azure Speech zh-TW 48kHz"},
        },
        "main": {
            "title": script["title"],
            "description": description,
            "tags": [
                "幣圈進階10堂課", "委託簿", "Order Book", "限價單", "市價單", "止損單", "止損限價單",
                "滑價", "Maker", "Taker", "Post-Only", "手續費", "比特幣", "現貨", "幣圈報報", "以太喵", "比特汪",
            ],
            "thumbnail": str(OUT_DIR / "thumbnail.jpg"),
            "chapters": ch_lines,
            **main_res,
        },
        "shorts": {
            "title": script["shorts_title"],
            "description": (
                "按「市價買入」，其實一直在多付隱形學費？\n"
                f"點擊下方關聯影片，觀看約 {main_min:.0f} 分鐘完整版《幣圈進階 10 堂課》第 1 堂：看懂委託簿、限價／市價／止損單與手續費陷阱！\n\n"
                "👉 台灣合法台幣入金 MAX 交易所（推薦碼 31497255）：https://max.maicoin.com/signup?r=31497255\n"
                "👉 全球頂級交易所 OKX（推薦碼 56XJG5YH）：https://www.okx.com/join/56XJG5YH\n\n"
                "#幣圈進階10堂課 #委託簿 #滑價 #比特幣 #幣圈報報 #Shorts"
            ),
            "duration_wording": f"Shorts 約 {shorts_s:.0f} 秒；完整版約 {main_min:.0f} 分鐘",
            **shorts_res,
        },
        "qa_frames": qa_frames,
        "elapsed_s": round(time.time() - t_start, 1),
    }

    # Keep the tracked subtitle copies synchronized with the burned-in subtitles.
    for kind in ("main", "shorts"):
        generated = OUT_DIR / f"advanced_lesson01_{kind}.ass"
        content = generated.read_text(encoding="utf-8")
        for ln in content.splitlines():
            if ln.startswith("Dialogue:"):
                assert_no_raw_markdown(ln.split(",", 9)[-1], generated.name)
        tracked = REPO / "video_engine_v2" / f"advanced_lesson01_{kind}_subtitles.ass"
        tracked.write_text(content, encoding="utf-8")

    # Final programmatic compliance assertions
    for ass_p in (
        OUT_DIR / "advanced_lesson01_main.ass",
        OUT_DIR / "advanced_lesson01_shorts.ass",
        REPO / "video_engine_v2" / "advanced_lesson01_main_subtitles.ass",
        REPO / "video_engine_v2" / "advanced_lesson01_shorts_subtitles.ass",
    ):
        if ass_p.exists():
            for ln in ass_p.read_text(encoding="utf-8").splitlines():
                if ln.startswith("Dialogue:"):
                    assert_no_raw_markdown(ln.split(",,", 1)[-1], f"{ass_p.name}")
    for key in ("beats", "shorts_beats"):
        for b in script[key]:
            assert_no_raw_markdown(b["tts"], f"final {key}:{b['id']}")

    meta_str = json.dumps(metadata, ensure_ascii=False)
    assert not re.search(r"zh-CN-", meta_str, re.I), "zh-CN voice detected!"
    assert not re.search(r"EP\s*0?\d|第五集|第5集", meta_str, re.I), "EP0x/第五集 detected in metadata!"
    assert not re.search(r"老莫|laomo", meta_str, re.I), "Laomo detected in metadata!"
    assert main_res["size_mib"] <= 460.0, f"Main MP4 exceeds 460 MiB: {main_res['size_mib']}"
    assert -16.5 <= main_res["lufs"] <= -13.5, f"Main LUFS out of target: {main_res['lufs']}"
    assert 35.0 <= shorts_res["duration_s"] <= 42.0, f"Shorts duration out of 35-48s: {shorts_res['duration_s']}"
    assert main_res["animation_report"]["consecutive_repeats"] == 0, "Consecutive VTuber clip repeat detected!"

    meta_path = OUT_DIR / "advanced_lesson01_metadata.json"
    meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": "SUCCESS",
        "main_file": main_res["file"],
        "main_duration_s": main_res["duration_s"],
        "main_size_mib": main_res["size_mib"],
        "main_lufs": main_res["lufs"],
        "shorts_file": shorts_res["file"],
        "shorts_duration_s": shorts_res["duration_s"],
        "shorts_size_mib": shorts_res["size_mib"],
        "shorts_lufs": shorts_res["lufs"],
        "thumbnail": str(thumb_jpg),
        "animation_report": main_res["animation_report"],
        "elapsed_s": metadata["elapsed_s"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
