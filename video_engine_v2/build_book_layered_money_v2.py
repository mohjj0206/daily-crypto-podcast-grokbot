#!/usr/bin/env python3
"""Production Evolution v2 Builder for 《好書深潛：分層貨幣 Layered Money》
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

from video_engine_v2 import book_cover_overlays as B
from video_engine_v2 import v9_canvas_engine as E
from video_engine_v2.vtuber_emotion_router import AnimationDirector
from video_engine_v2.vtuber_semantic_binding import bound_playback_source

SCRIPT_PATH = REPO / "video_engine_v2" / "book_layered_money_v2_script.json"
OUT_DIR = REPO / "out_book_layered_money_v2"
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
    "broll1_shatter": REPO / "assets/broll_3d/broll1_shatter.mp4",
    "wallstreet_3d": REPO / "assets/broll_3d/broll2_wallstreet.mp4",
    "broll3_vault": REPO / "assets/broll_3d/broll3_vault.mp4",
    "metaphor_bull_vs_bear": REPO / "assets/broll_3d/metaphor_bull_vs_bear.mp4",
    "metaphor_l2_train": REPO / "assets/broll_3d/metaphor_l2_train.mp4",
    "asic_miner": REPO / "assets/scene_library/videos/asic_miner.mp4",
    "federal_reserve_dallas": REPO / "assets/scene_library/videos/federal_reserve_dallas.mp4",
    "manhattan_aerial": REPO / "assets/scene_library/videos/manhattan_aerial.mp4",
    "nyse_columns": REPO / "assets/scene_library/videos/nyse_columns.mp4",
    "phone_trading_btc": REPO / "assets/scene_library/videos/phone_trading_btc.mp4",
    "server_room": REPO / "assets/scene_library/videos/server_room.mp4",
    "ticker_board": REPO / "assets/scene_library/videos/ticker_board.mp4",
    "trading_screens_heatmap": REPO / "assets/scene_library/videos/trading_screens_heatmap.mp4",
    "us_capitol_dome": REPO / "assets/scene_library/videos/us_capitol_dome.mp4",
    "wall_street_nyse_street": REPO / "assets/scene_library/videos/wall_street_nyse_street.mp4",
    "wall_street_sign": REPO / "assets/scene_library/videos/wall_street_sign.mp4",
    "washington_dc_timelapse": REPO / "assets/scene_library/videos/washington_dc_timelapse.mp4",
    "white_house": REPO / "assets/scene_library/videos/white_house.mp4",
    "bank_of_england": REPO / "assets/scene_library/photos/bank_of_england.jpg",
    "bitcoin_atm": REPO / "assets/scene_library/photos/bitcoin_atm.jpg",
    "charging_bull": REPO / "assets/scene_library/photos/charging_bull.jpg",
    "cold_wallet_trezor": REPO / "assets/scene_library/photos/cold_wallet_trezor.jpg",
    "european_central_bank": REPO / "assets/scene_library/photos/european_central_bank.jpg",
    "federal_reserve_eccles_building": REPO / "assets/scene_library/photos/federal_reserve_eccles_building.jpg",
    "gold_bar": REPO / "assets/scene_library/photos/gold_bar.jpg",
    "gold_vault_nara": REPO / "assets/scene_library/photos/gold_vault_nara.jpg",
    "goldman_sachs_200_west_street": REPO / "assets/scene_library/photos/goldman_sachs_200_west_street.jpg",
    "hong_kong_skyline": REPO / "assets/scene_library/photos/hong_kong_skyline.jpg",
    "jerome_powell": REPO / "assets/scene_library/photos/jerome_powell.jpg",
    "michael_saylor_keynote": REPO / "assets/scene_library/photos/michael_saylor_keynote.jpg",
    "mining_facility": REPO / "assets/scene_library/photos/mining_facility.jpg",
    "nasdaq_marketsite": REPO / "assets/scene_library/photos/nasdaq_marketsite.jpg",
    "nyse_building": REPO / "assets/scene_library/photos/nyse_building.jpg",
    "physical_bitcoin": REPO / "assets/scene_library/photos/physical_bitcoin.jpg",
    "sec_headquarters": REPO / "assets/scene_library/photos/sec_headquarters.jpg",
    "taipei_101_skyline": REPO / "assets/scene_library/photos/taipei_101_skyline.jpg",
    "us_capitol_building": REPO / "assets/scene_library/photos/us_capitol_building.jpg",
    "us_dollar_banknotes": REPO / "assets/scene_library/photos/us_dollar_banknotes.jpg",
    "us_treasury_building": REPO / "assets/scene_library/photos/us_treasury_building.jpg",
    "c10_coin_split_rails_3d": REPO / "assets/evolution_c10/c10_coin_split_rails_3d.mp4",
    "c10_wallet_return_coins_3d": REPO / "assets/evolution_c10/c10_wallet_return_coins_3d.mp4",
    "c9_wallstreet_etf_tides_3d": REPO / "assets/evolution_c9/c9_wallstreet_etf_tides_3d.jpg",
    "c9_zoom_lens_macro_desk_3d": REPO / "assets/evolution_c9/c9_zoom_lens_macro_desk_3d.jpg",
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
SERIES_NAME = "好書深潛"
BOOK_NAME = "分層貨幣"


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
async def _tts_one(text: str, speaker: str, out_wav: Path) -> tuple[float, list[dict[str, Any]]]:
    assert_no_raw_markdown(text, f"TTS input {out_wav.name}")
    wb_json = out_wav.with_suffix(".wb.json")
    if out_wav.exists() and out_wav.stat().st_size > 2000 and wb_json.exists():
        return probe_duration(out_wav), json.loads(wb_json.read_text(encoding="utf-8"))
    voice, rate, pitch = VOICES[speaker]
    assert voice.startswith("zh-TW-"), f"Non zh-TW voice blocked: {voice}"
    tmp_mp3 = out_wav.with_suffix(".mp3")
    target_tempo = 1.0 + (float(rate.replace("%", "").replace("+", "")) / 100.0 if rate else 0.0)
    boundaries: list[dict[str, Any]] = []
    used_native_rate = True
    for attempt in range(8):
        try:
            use_rate = rate if attempt < 4 else None
            used_native_rate = bool(use_rate)
            kw: dict[str, Any] = {"boundary": "WordBoundary", "connect_timeout": 10, "receive_timeout": 20}
            if use_rate:
                kw["rate"] = use_rate
            comm = edge_tts.Communicate(text, voice=voice, **kw)
            ab = bytearray()
            wb_local: list[dict[str, Any]] = []
            async for chunk in comm.stream():
                ctype = chunk.get("type")
                if ctype == "audio":
                    ab.extend(chunk["data"])
                elif ctype in ("WordBoundary", "SentenceBoundary"):
                    wb_local.append({
                        "offset": round(float(chunk["offset"]) / 1e7, 4),
                        "duration": round(float(chunk["duration"]) / 1e7, 4),
                        "text": str(chunk["text"]),
                    })
            if len(ab) > 1500:
                tmp_mp3.write_bytes(bytes(ab))
                boundaries = wb_local
                break
        except Exception:
            if attempt == 7:
                raise
            await asyncio.sleep(1.5 * (attempt + 1))

    af = [f"-af", f"atempo={target_tempo:.4f}"] if (not used_native_rate and abs(target_tempo - 1.0) > 0.01) else []
    if af:
        boundaries = [
            {"offset": round(w["offset"] / target_tempo, 4), "duration": round(w["duration"] / target_tempo, 4), "text": w["text"]}
            for w in boundaries
        ]
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(tmp_mp3),
        *af, "-ar", str(E.SR), "-ac", "1", "-c:a", "pcm_s16le", str(out_wav),
    ])
    tmp_mp3.unlink(missing_ok=True)
    wb_json.write_text(json.dumps(boundaries, ensure_ascii=False), encoding="utf-8")
    return probe_duration(out_wav), boundaries


async def synthesize_all(beats: list[dict[str, Any]], out_dir: Path) -> dict[str, tuple[Path, float, list[dict[str, Any]]]]:
    sem = asyncio.Semaphore(3)
    results: dict[str, tuple[Path, float, list[dict[str, Any]]]] = {}

    async def worker(b: dict[str, Any]) -> None:
        async with sem:
            wav_p = out_dir / f"{b['id']}_{b['speaker']}.wav"
            dur, wb = await _tts_one(b["tts"], b["speaker"], wav_p)
            results[b["id"]] = (wav_p, dur, wb)

    await asyncio.gather(*(worker(b) for b in beats))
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
        r"(?:分層貨幣|貨幣金字塔|佛羅倫斯|阿姆斯特丹|英格蘭銀行|尼克森衝擊|美國國債|聯準會|比特幣|穩定幣|泰達幣|現貨ETF|貝萊德|冷錢包|交易所|銀行存款|第二層|第一層|第三層|欠條|資產負債表|幣圈報報|好書深潛|以太喵|比特汪|小鈴鐺|三尺配置法)"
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
Style: ShortSub,Noto Sans CJK TC,58,&H00FFFFFF,&H0000FFFF,&H0008111E,&HC8050B16,-1,0,0,0,100,100,1,0,3,3,0,2,72,72,410,1
Style: EndCardSub,Noto Sans CJK TC,48,&H00FEF08A,&H0000FFFF,&H0008111E,&HD807111C,-1,0,0,0,100,100,1,0,3,3,0,2,88,88,335,1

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
    speaker_badge = "以太喵 × 比特汪" if framing == "dual" else ("以太喵｜好書拆解室" if speaker == "cat" else "比特汪｜好書拆解室")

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

    if book_mode in ("full", "compact", "persistent"):
        B.draw_main_book_showcase(img, mode=book_mode)

    img.save(ov_png)

    # Smooth forward-only 30fps playback with subtle cinematic push-in (ZERO reverse/boomerang!)
    n_frames = max(1, int(round(dur * E.FPS)))
    sw, sh = 2016, 1134
    vf = (
        f"[0:v]trim=start=0:duration={eff_dur:.4f},setpts=PTS-STARTPTS,fps={E.FPS},"
        f"tpad=stop_mode=clone:stop_duration={max(0.05, dur - eff_dur + 0.15):.4f},"
        f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
        f"crop=w='round({sw}/(1+0.03*min(1,n/{max(1, n_frames - 1)})))':"
        f"h='round({sh}/(1+0.03*min(1,n/{max(1, n_frames - 1)})))':"
        f"x='(iw-ow)/2':y='(ih-oh)/2',scale={W}:{H}:flags=bilinear,setsar=1,setdar=16/9[bg];"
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

    if book_mode in ("full", "compact", "persistent"):
        B.draw_main_book_showcase(img, mode=book_mode)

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
    B.build_shorts_endcard_frame(frame_png)
    n_frames = max(30, int(round(dur * E.FPS)) + 4)
    vf = (
        f"scale=1134:2016,zoompan=z='min(1.0+0.0003*on,1.04)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        f":d={n_frames}:s={W}x{H}:fps={E.FPS},setsar=1,format=yuv420p"
    )
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(frame_png),
        "-vf", vf, "-t", f"{dur:.4f}", "-r", str(E.FPS), "-fps_mode", "cfr", "-an",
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
    if book_mode in ("hero", "mini"):
        B.draw_shorts_book_showcase(ov, mode=book_mode)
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
            f"crop=w='round({sw}/(1+0.04*min(1,n/{max(1, n_frames - 1)})))':"
            f"h='round({sh}/(1+0.04*min(1,n/{max(1, n_frames - 1)})))':"
            f"x='(iw-ow)/2':y='(ih-oh)/2',scale={W}:{H}:flags=bilinear,setsar=1[bg];"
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
    B.build_layered_money_thumbnail(out_jpg)
    repo_thumb = REPO / "assets/book_layered_money_v2/book_layered_money_v2_thumbnail.jpg"
    if out_jpg.resolve() != repo_thumb.resolve():
        repo_thumb.write_bytes(out_jpg.read_bytes())
    return out_jpg


# ==================== MAIN 16:9 BUILDER ====================
def build_main_video(
    script: dict[str, Any],
    tts_map: dict[str, tuple[Path, float, list[dict[str, Any]]]],
    scenes_html: Path,
) -> dict[str, Any]:
    bdd_intro = REPO / "assets/branding/book_deep_dive_intro.mp4"
    bdd_outro = REPO / "assets/branding/book_deep_dive_outro.mp4"
    assert bdd_intro.exists() and bdd_outro.exists(), "Official Book Deep Dive branding MP4s missing!"
    intro_dur = probe_duration(bdd_intro)
    outro_dur = probe_duration(bdd_outro)

    broll_guard = E.BrollUniquenessGuard()
    director = AnimationDirector(REPO, char_cooldown=4, global_cooldown=2)

    shots: list[dict[str, Any]] = []
    placements: dict[str, tuple[float, float]] = {}
    sfx_events: list[tuple[float, str]] = []
    chapter_starts: dict[str, float] = {}

    # ==================== V4 PRESTIGE DOCUMENTARY SCENE UPGRADES ====================
    V4_BEAT_HTML_UPGRADE: dict[str, str] = {
        "b03": "bm4_ch1_florin_pyramid",
        "b12": "bm4_ch2_amsterdam_ftx",
        "b19": "bm4_ch3_fedwire_pyramid",
        "b25": "bm4_ch4_1971_nixon_shock",
        "b33b": "bm4_ch5_eurodollar_repo",
        "b37": "bm4_ch6_btc_renaissance",
        "b43": "bm4_ch7_2021_vs_2026",
        "b48": "bm4_ch8_dual_pyramid_2026",
        "b55": "bm4_ch9_three_tier_matrix",
        "b58": "bm4_ch10_checklist_kinetic",
    }
    V4_CHAPTER_SLATES: dict[str, dict[str, str]] = {
        "b10": {"chapter_num": "CHAPTER 02 · 信用票據與擠兌危機", "chapter_title": "1609 阿姆斯特丹銀行破產啟示\n與 FTX 跨越 400 年的同一場騙局", "takeaway": "當託管機構偷挪客戶儲備，100% 承諾如何瞬間歸零？"},
        "b18": {"chapter_num": "CHAPTER 03 · 央行體系誕生", "chapter_title": "英格蘭銀行到 1913 聯準會\nFedwire 與四層貨幣金字塔", "takeaway": "你的商業銀行存款，為何只是第三層欠條？"},
        "b24": {"chapter_num": "CHAPTER 04 · 黃金退位與美債登基", "chapter_title": "1933 沒收黃金 → 1971 尼克森衝擊\n美國公債如何篡位當上 Layer 1？", "takeaway": "脫鉤黃金後，全球金融如何改以美國公債作為底層抵押品？"},
        "b31": {"chapter_num": "CHAPTER 05 · 失修的美元大廈", "chapter_title": "歐洲美元影子系統、2008 海嘯\n與 2019 回購利率暴衝 10% 驚魂", "takeaway": "為什麼聯準會每隔幾年就被迫出手無限印鈔救市？"},
        "b36": {"chapter_num": "CHAPTER 06 · 貨幣文藝復興", "chapter_title": "2,100 萬枚絕對稀缺上限\n比特幣如何成為新世代 Layer 1？", "takeaway": "零對手風險與每 10 分鐘最終結算的數位黃金架構"},
        "b41": {"chapter_num": "CHAPTER 07 · 2021 書中 vs. 2026 現實", "chapter_title": "美國禁 CBDC、GENIUS Act 落地\n與 Tether 狂買 $1,410 億美債", "takeaway": "民間美元穩定幣如何逆轉劇本，成為美債最強輸血管？"},
        "b47": {"chapter_num": "CHAPTER 08 · 2026 比特幣雙金字塔", "chapter_title": "貝萊德 IBIT 77 萬+ BTC 現貨 ETF\n對決主權自託管閃電網路 L2", "takeaway": "華爾街合規流動性 vs. 抗審查主權自託管的雙軌時代"},
        "b54": {"chapter_num": "CHAPTER 09 · 實戰風控對談", "chapter_title": "普通投資人的跨層級資產盤點\n與「三尺配置法」防禦矩陣", "takeaway": "把核心資產留在 L1，永遠不替單一機構的破產買單"},
    }

    cur_t = 0.0
    shot_seq = 0
    intro_inserted = False
    intro_start = 0.0

    def next_id(tag: str) -> str:
        nonlocal shot_seq
        shot_seq += 1
        return f"m{shot_seq:03d}_{tag}"

    for b in script["beats"]:
        # Official 「好書深潛」 Fixed Intro right after cold_open hook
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
            raw_slots = [{"type": "vtuber", "kicker": "好書深潛", "headline": ""}]

        # V4 Native 3D Animated Book Reveals (Cold Open, Ch1 Book Intro, Closing Book Recap)
        bid = b["id"]
        if bid == "b01" and raw_slots and raw_slots[0]["type"] == "broll":
            raw_slots[0] = {"type": "html", "scene": "bm4_3d_book_reveal", "params": {"mode": "cold_open"}}
        elif bid == "b03":
            # Lead Ch1 with Native 3D Book Intro, then Ch1 Florin Pyramid infographic
            raw_slots = [{"type": "html", "scene": "bm4_3d_book_reveal", "params": {"mode": "ch1_intro"}}] + raw_slots
        elif bid == "b60":
            raw_slots = [{"type": "html", "scene": "bm4_3d_book_reveal", "params": {"mode": "closing_recap"}}] + [s for s in raw_slots if s["type"] != "broll"]
        elif bid in V4_CHAPTER_SLATES:
            # Lead chapter with crisp Book-Page Editorial Chapter Slate
            raw_slots = [{"type": "html", "scene": "bm4_chapter_slate", "params": V4_CHAPTER_SLATES[bid]}] + raw_slots

        # Upgrade each chapter's flagship HTML slot to its bespoke bm4_ch* infographic
        if bid in V4_BEAT_HTML_UPGRADE:
            for _s in raw_slots:
                if _s.get("type") == "html" and not str(_s.get("scene", "")).startswith("bm4_"):
                    _s["scene"] = V4_BEAT_HTML_UPGRADE[bid]
                    break

        speaker = b["speaker"]
        # One spoken line keeps ONE bound studio clip; never split a line into rotating clips.
        max_studio = 1e6
        default_kicker = next((s.get("kicker") for s in raw_slots if s.get("kicker")), "好書深潛")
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

    # Official 「好書深潛」 Fixed Outro at the very end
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

    # V4 Book Showcase policy:
    # - Cold Open, Ch1 Intro, and Closing Recap use NATIVE 30fps 3D animated hardcover book HTML5 Canvas scenes!
    # - Sleek minimal translucent persistent book mini-badge appears ONLY on host/B-roll shots (97.8s..outro-25s)
    # - ZERO pasted overlays on HTML5 Canvas diagrams, Fixed Intro, or Fixed Outro!
    persist_t0 = intro_start + intro_dur + 24.0
    persist_t1 = outro_start - 25.0
    for sh in shots:
        if sh["kind"] in ("vtuber", "broll") and persist_t0 <= sh["start"] <= persist_t1:
            sh["book_mode"] = "persistent"
        else:
            sh["book_mode"] = None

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
        if kind in ("bdd_intro", "bdd_outro"):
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

    # Composite real book cover showcase onto key opening/Ch1 HTML5 Canvas clips
    for sh in shots:
        if sh["kind"] == "html" and sh.get("book_mode"):
            clip_p = CLIPS_MAIN / f"{sh['id']}.mp4"
            if clip_p.exists():
                print(f"[MAIN] Overlaying book showcase ({sh['book_mode']}) on HTML scene {clip_p.name}...", flush=True)
                overlay_book_on_html_clip(clip_p, sh["book_mode"], OVERLAYS_MAIN)

    # Build 100% verbatim synced ASS subtitles (zero subtitles during fixed intro/outro)
    cues = build_subtitle_cues(script["beats"], placements, tts_map, max_units=20.0)
    sub_audit = verify_verbatim_subtitles(
        script["beats"], cues, placements, "MAIN",
        forbidden_windows=[(intro_start, intro_start + intro_dur), (outro_start, outro_start + outro_dur)],
    )
    ass_path = OUT_DIR / "book_layered_money_v2_main.ass"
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
    final_mp4 = OUT_DIR / "book_layered_money_v2_main.mp4"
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
        if sb["id"] == "sh01":
            vis = {"type": "canvas", "scene": "bm4_3d_book_reveal_shorts", "params": {}}
        elif sb["id"] == "sh02b":
            vis = {"type": "canvas", "scene": "bm4_shorts_pyramid_vertical", "params": {}}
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

    for item in planned_items:
        sb = item["sb"]
        dur = item["dur"]
        vis = item["vis"]
        out_p = item["out"]
        if vis["type"] == "endcard":
            render_shorts_endcard(out_p, dur, OVERLAYS_SHORTS)
        elif vis["type"] == "broll":
            asset_p = BROLL_ASSETS[vis["asset"]]
            broll_guard.register(asset_p)
            sh_bm = "hero" if sb["id"] == "sh01" else None
            render_vertical_shorts_clip(asset_p, out_p, dur, sb["tag"], OVERLAYS_SHORTS, is_broll=True, book_mode=sh_bm)
        elif vis["type"] == "vtuber":
            char_key = "meow" if sb["speaker"] == "cat" else "woof"
            clip_p, _, _, _, _ = director.select(char_key, sb["tts"], required_dur=dur, explicit_emotion=sb.get("emotion"), chapter="shorts", prefer_framing="solo")
            sh_bm = "mini" if sb["id"] == "sh02" else None
            render_vertical_shorts_clip(clip_p, out_p, dur, sb["tag"], OVERLAYS_SHORTS, is_broll=False, book_mode=sh_bm)
        clip_paths.append(out_p)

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
    ass_path = OUT_DIR / "book_layered_money_v2_shorts.ass"
    write_shorts_ass(cues, endcard_beat_id, ass_path)

    final_sh = OUT_DIR / "book_layered_money_v2_shorts.mp4"
    escaped_ass = str(ass_path).replace(":", "\\:")
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_sh_video), "-i", str(norm_wav),
        "-vf", f"ass='{escaped_ass}',format=yuv420p",
        "-map", "0:v:0", "-map", "1:a:0",
        "-r", "30", "-fps_mode", "cfr",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest", "-movflags", "+faststart",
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
    scenes_html = WORK_DIR / "scenes_book_v2.html"
    E.build_v9_scenes_html(scenes_html)

    print("[TTS] Synthesizing Main + Shorts Taiwanese Mandarin voices with WordBoundary sync...", flush=True)
    tts_main = asyncio.run(synthesize_all(script["beats"], TTS_MAIN))
    tts_shorts = asyncio.run(synthesize_all(script["shorts_beats"], TTS_SHORTS))

    thumb_jpg = OUT_DIR / "book_layered_money_v2_thumbnail.jpg"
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

    description = (
        "你以為存在銀行帳戶裡的台幣或美金，都是你口袋裡實打實的錢嗎？\n"
        "今天《好書深潛》，以太喵 × 比特汪帶你一口氣深度拆解前華爾街美債交易員 Nik Bhatia（尼克・巴提亞）的金融經典神書——《分層貨幣 Layered Money：從黃金和美元到比特幣和央行數位貨幣》！\n\n"
        "我們不只完整剖析原著 10 章的「貨幣金字塔」架構，更把【2021 年書中預言】與【2025–2026 真實金融現況】清楚區分、直球對決：\n"
        "✅ 1252 年佛羅倫斯金弗羅林為何成為歐洲第一代 Layer 1？\n"
        "✅ 1609 年阿姆斯特丹銀行怎麼從 100% 儲備走向秘密挪用破產（四百年前的 FTX）？\n"
        "✅ 1971 年尼克森關閉黃金窗口後，美國國債如何篡位坐上 Layer 1 寶座？\n"
        "✅ 【2026 現實大反轉】美國禁發 CBDC、簽署《GENIUS Act》，Tether 美債曝險衝破 1,410 億美元！\n"
        "✅ 【2026 現實大反轉】貝萊德 IBIT 囤逾 77 萬顆 BTC，現貨 ETF 成了華爾街版「比特幣 Layer 2」？\n"
        "✅ 以太喵 × 比特汪跨層級實戰對談：普通投資人必學的「風險分層體檢表」與「三尺配置法」！\n\n"
        "📌 本集章節時間軸：\n" + "\n".join(ch_lines) + "\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🔥 幣圈報報專屬安全開戶連結（支援繁體中文）\n"
        "👉 台灣合法合規台幣入金首選｜MAX 交易所（推薦碼 31497255）：\n"
        "https://max.maicoin.com/signup?r=31497255\n"
        "👉 全球頂級流動性交易所｜OKX 歐易（推薦碼 56XJG5YH）：\n"
        "https://www.okx.com/join/56XJG5YH\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "⚠️ 免責聲明：本頻道所有內容皆為書籍導讀、歷史研究與金融科普分享，不構成任何投資建議。加密貨幣與金融市場波動劇烈，投資前請務必獨立思考並評估自身風險承受能力。\n\n"
        "#好書深潛 #分層貨幣 #LayeredMoney #比特幣 #穩定幣 #USDT #美國國債 #現貨ETF #IBIT #幣圈報報 #以太喵 #比特汪"
    )

    metadata = {
        "episode_id": "book_layered_money_v2",
        "playlist": "好書深潛",
        "visibility": "unlisted",
        "voices": VOICES,
        "main": {
            "title": script["title"],
            "description": description,
            "tags": [
                "好書深潛", "分層貨幣", "Layered Money", "Nik Bhatia", "比特幣", "Bitcoin",
                "穩定幣", "USDT", "USDC", "GENIUS Act", "美國國債", "貝萊德", "IBIT",
                "比特幣現貨ETF", "閃電網路", "CBDC", "貨幣金字塔", "聯準會",
                "幣圈報報", "以太喵", "比特汪", "加密貨幣說書",
            ],
            "thumbnail": str(thumb_jpg),
            **main_res,
        },
        "shorts": {
            "title": script["shorts_title"],
            "description": (
                "你的銀行存款，其實只是金融金字塔的「第二層欠條」？\n"
                "點擊下方關聯影片看 30 分鐘完整版《好書深潛：分層貨幣 Layered Money》！\n\n"
                "👉 台灣合法台幣入金 MAX 交易所（推薦碼 31497255）：https://max.maicoin.com/signup?r=31497255\n"
                "👉 全球頂級交易所 OKX（推薦碼 56XJG5YH）：https://www.okx.com/join/56XJG5YH\n\n"
                "#好書深潛 #分層貨幣 #比特幣 #穩定幣 #USDT #現貨ETF #幣圈報報 #Shorts"
            ),
            **shorts_res,
        },
        "qa_frames": qa_frames,
        "elapsed_s": round(time.time() - t_start, 1),
    }

    # Keep the tracked subtitle copies synchronized with the burned-in subtitles.
    for kind in ("main", "shorts"):
        generated = OUT_DIR / f"book_layered_money_v2_{kind}.ass"
        content = generated.read_text(encoding="utf-8")
        for ln in content.splitlines():
            if ln.startswith("Dialogue:"):
                assert_no_raw_markdown(ln.split(",", 9)[-1], generated.name)
        tracked = REPO / "video_engine_v2" / f"book_layered_money_v2_{kind}_subtitles.ass"
        tracked.write_text(content, encoding="utf-8")

    # Final programmatic compliance assertions
    for ass_p in (
        OUT_DIR / "book_layered_money_v2_main.ass",
        OUT_DIR / "book_layered_money_v2_shorts.ass",
        REPO / "video_engine_v2" / "book_layered_money_v2_main_subtitles.ass",
        REPO / "video_engine_v2" / "book_layered_money_v2_shorts_subtitles.ass",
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
    assert main_res["size_mib"] <= 480.0, f"Main MP4 exceeds 480 MiB: {main_res['size_mib']}"
    assert -16.5 <= main_res["lufs"] <= -13.5, f"Main LUFS out of target: {main_res['lufs']}"
    assert 35.0 <= shorts_res["duration_s"] <= 48.0, f"Shorts duration out of 35-48s: {shorts_res['duration_s']}"
    assert main_res["animation_report"]["consecutive_repeats"] == 0, "Consecutive VTuber clip repeat detected!"

    meta_path = OUT_DIR / "book_layered_money_v2_metadata.json"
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
