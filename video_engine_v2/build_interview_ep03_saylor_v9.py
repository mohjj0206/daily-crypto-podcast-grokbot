#!/usr/bin/env python3
"""Official Evolution v9 30fps HTML5 Canvas + Mixed Old/New 30fps VTuber Builder
for 《好書深潛 EP05》: 分層貨幣 Layered Money (Main 16:9 + Shorts 9:16 + Thumbnail + QA Reel).

Outputs under out_interview_ep03_saylor_v9/:
  - interview_ep03_saylor_v9_main.mp4       (1920x1080 @ 30fps CFR, ~-14.6 LUFS master)
  - interview_ep03_saylor_v9_main_upload.mp4 (1920x1080 @ 30fps CFR, <900MB upload copy)
  - interview_ep03_saylor_v9_shorts.mp4     (1080x1920 @ 30fps CFR, ~-14.6 LUFS)
  - interview_ep03_saylor_v9_thumbnail.jpg  (1280x720 high-CTR thumbnail)
  - interview_ep03_saylor_v9_metadata.json  (YouTube Studio metadata + exact MM:SS chapters)
  - qa/qa_main_reel.mp4 + contact sheets + intro/outro/shorts end QA frames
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

import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

REPO = Path("/workspace/daily-crypto-podcast-grokbot")
sys.path.insert(0, str(REPO))

from video_engine_v2 import v9_canvas_engine as E
from video_engine_v2.vtuber_semantic_binding import bound_playback_source
from video_engine_v2.vtuber_emotion_router import (
    forward_safe_max_dur,
    select_mixed_30fps_clip,
)

SCRIPT_PATH = REPO / "video_engine_v2" / "interview_ep03_saylor_v9_script.json"
OUT_DIR = REPO / "out_interview_ep03_saylor_v9"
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

VOICES = {
    "cat": ("zh-TW-HsiaoChenNeural", "+0%", "+2Hz"),
    "dog": ("zh-CN-YunxiNeural", "+3%", "+0Hz"),
    "laomo": ("zh-CN-YunjianNeural", "-14%", "-3Hz"),
}

BROLL_ASSETS: dict[str, Path] = {
    # 3D & Video B-roll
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
    # High-res photos (smooth 30fps Ken Burns motion)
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
    "c9_wallstreet_etf_tides_3d": REPO / "assets/evolution_c9/c9_wallstreet_etf_tides_3d.jpg",
    "c9_zoom_lens_macro_desk_3d": REPO / "assets/evolution_c9/c9_zoom_lens_macro_desk_3d.jpg",
    "metaphor_nokia_vs_eth": REPO / "assets/broll_3d/metaphor_nokia_vs_eth.mp4",
}

LAOMO_30FPS_DIR = REPO / "assets/laomo_v2/clips"
LAOMO_30FPS_CLIPS = [
    "lean-in-grey.mp4",
    "point-screen-grey.mp4",
    "lean-in-grey.mp4",
    "explain-grey.mp4",
]
# Forward-holding sources only. count-fingers / settle-camera retract the hands
# and read as a boomerang, so they are not used. Never reverse Laomo playback.
LAOMO_FORWARD_SAFE_MAX: dict[str, float] = {
    "lean-in-grey.mp4": 4.8,
    "point-screen-grey.mp4": 3.6,
    "explain-grey.mp4": 4.2,
}


def run_cmd(cmd: list[str], cwd: Path | None = None) -> None:
    p = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"Command failed ({p.returncode}): {' '.join(cmd[:8])}\n{p.stderr[-1200:]}")


def probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True).strip()
    return float(out)


def probe_lufs(path: Path) -> float:
    p = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", str(path),
        "-af", "loudnorm=I=-15.0:TP=-1.2:LRA=11:print_format=json",
        "-f", "null", "-",
    ], capture_output=True, text=True)
    m = re.search(r'"input_i"\s*:\s*"([-0-9.]+)"', p.stderr)
    return float(m.group(1)) if m else -99.0


async def _tts_one(text: str, speaker: str, out_wav: Path) -> float:
    if out_wav.exists() and out_wav.stat().st_size > 2000:
        return probe_duration(out_wav)
    voice, rate, pitch = VOICES.get(speaker, VOICES["cat"])
    tmp_mp3 = out_wav.with_suffix(".mp3")
    for attempt in range(4):
        try:
            comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
            await comm.save(str(tmp_mp3))
            break
        except Exception:
            if attempt == 3:
                raise
            await asyncio.sleep(1.5 * (attempt + 1))
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(tmp_mp3),
        "-af", "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB:stop_periods=-1:stop_duration=0.35:stop_threshold=-45dB",
        "-ar", str(E.SR), "-ac", "1", "-c:a", "pcm_s16le", str(out_wav),
    ])
    tmp_mp3.unlink(missing_ok=True)
    return probe_duration(out_wav)


async def generate_all_tts(beats: list[dict[str, Any]], out_dir: Path) -> dict[str, tuple[Path, float]]:
    sem = asyncio.Semaphore(3)
    res: dict[str, tuple[Path, float]] = {}

    async def worker(b: dict[str, Any]) -> None:
        async with sem:
            wav = out_dir / f"{b['id']}.wav"
            dur = await _tts_one(b["tts"], b["speaker"], wav)
            res[b["id"]] = (wav, dur)

    await asyncio.gather(*(worker(b) for b in beats))
    return res


def build_studio_overlay_png(
    out_png: Path,
    kicker: str,
    headline: str,
    speaker: str = "cat",
    width: int = 1920,
    height: int = 1080,
) -> Path:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f_badge = ImageFont.truetype(E.FONT_BOLD, 28)
    f_head = ImageFont.truetype(E.FONT_BOLD, 40)

    is_laomo = (speaker == "laomo")
    is_dog = (speaker == "dog")
    if is_laomo:
        accent = (56, 189, 248)
        bar_accent = (14, 165, 233)
        badge_txt = f"老莫深度分析｜名人訪談 · 喵解讀 EP03"
        badge_fill = (224, 242, 254, 255)
    elif is_dog:
        accent = (245, 158, 11)
        bar_accent = (234, 88, 12)
        badge_txt = f"名人訪談 · 喵解讀 EP03｜比特汪 · {kicker}"
        badge_fill = (254, 243, 199, 255)
    else:
        accent = (250, 204, 21)
        bar_accent = (16, 185, 129)
        badge_txt = f"名人訪談 · 喵解讀 EP03｜以太喵 · {kicker}"
        badge_fill = (254, 249, 195, 255)

    # Top-left editorial pill
    bw = min(width - 120, int(d.textlength(badge_txt, font=f_badge)) + 64)
    d.rounded_rectangle([42, 22, 42 + bw, 76], radius=16, fill=(10, 15, 30, 220), outline=accent + (230,), width=3)
    d.text((70, 32), badge_txt, font=f_badge, fill=badge_fill)

    # Top-right book tag
    r_txt = "麥可・塞勒｜Strategy 比特幣金庫"
    rw = int(d.textlength(r_txt, font=f_badge)) + 48
    d.rounded_rectangle([width - rw - 42, 22, width - 42, 76], radius=16, fill=(10, 15, 30, 205), outline=(148, 163, 184, 150), width=2)
    d.text((width - rw - 18, 32), r_txt, font=f_badge, fill=(226, 232, 240, 255))

    # Bottom news ticker strip (above subtitle safe zone)
    if headline:
        strip_y1 = height - 196
        strip_y2 = height - 126
        d.rounded_rectangle([48, strip_y1, width - 48, strip_y2], radius=14, fill=(8, 13, 28, 212), outline=bar_accent + (185,), width=2)
        d.rectangle([48, strip_y1 + 10, 58, strip_y2 - 10], fill=bar_accent + (255,))
        hl = headline if len(headline) <= 40 else headline[:39] + "…"
        d.text((78, strip_y1 + 14), hl, font=f_head, fill=(248, 250, 252, 255))

    img.save(out_png)
    return out_png


def render_studio_shot_ffmpeg(
    clip_path: Path,
    out_mp4: Path,
    dur: float,
    kicker: str,
    headline: str,
    overlays_dir: Path,
    speaker: str = "cat",
    width: int = 1920,
    height: int = 1080,
) -> Path:
    is_laomo = (speaker == "laomo")
    safe_max = LAOMO_FORWARD_SAFE_MAX.get(clip_path.name, 3.55) if is_laomo else forward_safe_max_dur(clip_path)
    if is_laomo:
        actual_dur = min(dur, safe_max)
    else:
        # Semantic binding: long lines ping-pong the SAME bound clip (no truncation, no swap).
        clip_path = bound_playback_source(clip_path, dur, overlays_dir)
        actual_dur = dur
    ov_png = overlays_dir / f"{out_mp4.stem}_ov.png"
    build_studio_overlay_png(ov_png, kicker, headline, speaker=speaker, width=width, height=height)

    # Subtle 1.00->1.03 forward zoom for lively camera feel, strictly forward-only slice
    zoom_expr = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1,setdar=16/9,fps={E.FPS}"
    if is_laomo:
        # Clean Laomo studio framing
        vf = f"[0:v]{zoom_expr}[bg];[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
    else:
        vf = f"[0:v]{zoom_expr}[bg];[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]"

    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(clip_path), "-i", str(ov_png),
        "-filter_complex", vf,
        "-map", "[v]", "-t", f"{actual_dur:.4f}",
        "-r", str(E.FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-an", str(out_mp4),
    ])
    return out_mp4


def render_broll_shot_ffmpeg(
    asset_path: Path,
    out_mp4: Path,
    dur: float,
    headline: str,
    accent: tuple[int, int, int],
    overlays_dir: Path,
    width: int = 1920,
    height: int = 1080,
) -> Path:
    ov_png = overlays_dir / f"{out_mp4.stem}_br_ov.png"
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f_tag = ImageFont.truetype(E.FONT_BOLD, 26)
    f_hl = ImageFont.truetype(E.FONT_BOLD, 42)
    # Dark gradient vignette at bottom for legibility
    for y in range(height - 260, height):
        alpha = int(195 * ((y - (height - 260)) / 260.0))
        d.line([(0, y), (width, y)], fill=(6, 10, 22, alpha))
    tag = "名人訪談 · 喵解讀 EP03｜麥可・塞勒"
    tw = int(d.textlength(tag, font=f_tag)) + 52
    d.rounded_rectangle([46, 28, 46 + tw, 78], radius=14, fill=(10, 15, 30, 215), outline=accent + (235,), width=3)
    d.text((72, 38), tag, font=f_tag, fill=(248, 250, 252, 255))

    if headline:
        hl = headline if len(headline) <= 38 else headline[:37] + "…"
        d.rounded_rectangle([48, height - 196, width - 48, height - 124], radius=14, fill=(8, 13, 28, 220), outline=accent + (210,), width=2)
        d.rectangle([48, height - 186, 58, height - 134], fill=accent + (255,))
        d.text((78, height - 182), hl, font=f_hl, fill=(255, 255, 255, 255))
    img.save(ov_png)

    is_img = asset_path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
    if is_img:
        n_frames = max(30, int(round(dur * E.FPS)) + 4)
        # Smooth 30fps Ken Burns pan+zoom
        vf = (
            f"[0:v]scale=2304:1296:force_original_aspect_ratio=increase,crop=2304:1296,"
            f"zoompan=z='min(1.0+0.00055*on,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n_frames}:s={width}x{height}:fps={E.FPS},"
            f"setsar=1,setdar=16/9[bg];"
            f"[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
        )
        run_cmd([
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-i", str(asset_path), "-i", str(ov_png),
            "-filter_complex", vf, "-map", "[v]", "-t", f"{dur:.4f}",
            "-r", str(E.FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-an", str(out_mp4),
        ])
    else:
        src_dur = probe_duration(asset_path)
        loop_args = ["-stream_loop", "-1"] if src_dur < dur + 0.5 else []
        vf = (
            f"[0:v]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
            f"setsar=1,setdar=16/9,fps={E.FPS}[bg];"
            f"[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
        )
        run_cmd([
            "ffmpeg", "-y", "-v", "error", *loop_args,
            "-i", str(asset_path), "-i", str(ov_png),
            "-filter_complex", vf, "-map", "[v]", "-t", f"{dur:.4f}",
            "-r", str(E.FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-an", str(out_mp4),
        ])
    return out_mp4


def render_vertical_shorts_clip(
    src_path: Path,
    out_mp4: Path,
    dur: float,
    top_tag: str,
    overlays_dir: Path,
    is_broll: bool = False,
) -> Path:
    sw, sh = 1080, 1920
    ov_png = overlays_dir / f"{out_mp4.stem}_sh_ov.png"
    img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f_tag = ImageFont.truetype(E.FONT_BOLD, 34)
    # Top brand pill
    d.rounded_rectangle([70, 96, sw - 70, 174], radius=22, fill=(10, 15, 30, 228), outline=(245, 158, 11, 240), width=3)
    tw = d.textlength(top_tag, font=f_tag)
    d.text(((sw - tw) / 2, 114), top_tag, font=f_tag, fill=(254, 243, 199, 255))
    # Subtle bottom gradient so subtitles pop
    for y in range(sh - 560, sh):
        alpha = int(205 * ((y - (sh - 560)) / 560.0))
        d.line([(0, y), (sw, y)], fill=(5, 8, 18, alpha))
    img.save(ov_png)

    if not is_broll:
        # Semantic binding: long Shorts host lines ping-pong the SAME bound clip.
        src_path = bound_playback_source(src_path, dur, overlays_dir)
    safe_dur = dur
    vf = (
        f"[0:v]split=2[bg0][fg0];"
        f"[bg0]scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},boxblur=24:4,eq=brightness=-0.16[bg];"
        f"[fg0]scale={sw}:-2:force_original_aspect_ratio=decrease[fg];"
        f"[bg][fg]overlay=(W-w)/2:(H-h)/2-90[comp];"
        f"[comp][1:v]overlay=0:0:format=auto,setsar=1,setdar=9/16,fps={E.FPS},format=yuv420p[v]"
    )
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(src_path), "-i", str(ov_png),
        "-filter_complex", vf, "-map", "[v]", "-t", f"{safe_dur:.4f}",
        "-r", str(E.FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-an", str(out_mp4),
    ])
    return out_mp4


# ==================== SEMANTIC CJK SUBTITLE WRAPPING (ZERO SPLIT WORDS!) ====================
def split_cjk_subtitle_lines(text: str, max_units: float = 15.5) -> list[str]:
    """Semantically split Traditional Chinese subtitles without ever breaking compound words."""
    clean = re.sub(r"\s+", " ", text.strip())
    if not clean:
        return []

    def units(s: str) -> float:
        u = 0.0
        for ch in s:
            if ord(ch) < 128:
                u += 0.56
            elif ch in "，。！？：；、「」『』（）—…":
                u += 0.55
            else:
                u += 1.0
        return u

    # First split by major punctuation while keeping punctuation attached to preceding clause
    clauses = re.findall(r"[^，。！？：；、]+[，。！？：；、]*[」』）]*", clean)
    clauses = [c for c in clauses if c.strip("」』） ")] or clauses
    lines: list[str] = []
    cur = ""
    for cl in clauses:
        cl = cl.strip()
        if not cl:
            continue
        if not cur:
            if units(cl) <= max_units:
                cur = cl
            else:
                # Split long clause at natural boundaries (spaces, quotes, or balanced midpoint >= 3 chars)
                parts = re.split(r"(?<=[」』）\s])|(?=[「『（])", cl)
                parts = [p for p in parts if p]
                for p in parts:
                    if not cur:
                        cur = p
                    elif units(cur + p) <= max_units:
                        cur += p
                    else:
                        lines.append(cur.strip())
                        cur = p
                # If still > max_units, split near balanced boundary avoiding 1-char orphans
                while units(cur) > max_units and len(cur) > 6:
                    mid = len(cur) // 2
                    # Prefer splitting after common particles
                    best = mid
                    for k in range(max(3, mid - 3), min(len(cur) - 3, mid + 4)):
                        if cur[k - 1] in "的是在了和與把被讓從到把於為的":
                            best = k
                            break
                    while best > 1 and best < len(cur) and (cur[best] in "0123456789.,%」』）" and (cur[best-1].isdigit() or cur[best] in "」』）" or cur[best-1] in "「『（.")):
                        best -= 1
                    lines.append(cur[:best].strip())
                    cur = cur[best:].strip()
        elif units(cur + cl) <= max_units:
            cur += cl
        else:
            lines.append(cur.strip())
            cur = cl
            while units(cur) > max_units and len(cur) > 6:
                mid = len(cur) // 2
                best = mid
                for k in range(max(3, mid - 3), min(len(cur) - 3, mid + 4)):
                    if cur[k - 1] in "的是在了和與把被讓從到把於為":
                        best = k
                        break
                while best > 1 and best < len(cur) and (cur[best] in "0123456789.,%」』）" and (cur[best-1].isdigit() or cur[best] in "」』）" or cur[best-1] in "「『（.")):
                    best -= 1
                lines.append(cur[:best].strip())
                cur = cur[best:].strip()
    if cur:
        lines.append(cur.strip())
    return [ln for ln in lines if ln]


def build_subtitle_cues(
    beats: list[dict[str, Any]],
    placements: dict[str, tuple[float, float]],
    max_units: float = 15.5,
) -> list[tuple[float, float, str]]:
    cues: list[tuple[float, float, str]] = []
    for b in beats:
        bid = b["id"]
        if bid not in placements:
            continue
        t0, dur = placements[bid]
        sub_txt = b.get("display_sub") or b["tts"]
        lines = split_cjk_subtitle_lines(sub_txt, max_units=max_units)
        if not lines:
            continue
        weights = [max(2.0, len(ln)) for ln in lines]
        tot_w = sum(weights)
        cur = t0
        for ln, w in zip(lines, weights):
            seg_d = dur * (w / tot_w)
            cues.append((cur, cur + seg_d, ln))
            cur += seg_d
    return cues


def fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass_file(
    cues: list[tuple[float, float, str]],
    out_ass: Path,
    play_res_x: int,
    play_res_y: int,
    font_size: int,
    margin_v: int,
    box: bool = False,
) -> Path:
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {play_res_x}
PlayResY: {play_res_y}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK TC,{font_size},&H00FFFFFF,&H0000FFFF,&H00120B06,{{back}},-1,0,0,0,100,100,1.2,0,{{bstyle}},{{outline}},2.0,2,54,54,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    back = "&HAA000000" if box else "&H96000000"
    bstyle = 3 if box else 1
    outline = "6.0" if box else "4.2"
    header = header.replace("{back}", back).replace("{bstyle}", str(bstyle)).replace("{outline}", outline)
    rows = []
    for t0, t1, txt in cues:
        safe_txt = txt.replace("\n", " ").replace("{", "").replace("}", "")
        rows.append(f"Dialogue: 0,{fmt_ass_time(t0)},{fmt_ass_time(t1)},Default,,0,0,0,,{safe_txt}")
    out_ass.write_text(header + "\n".join(rows) + "\n", encoding="utf-8")
    return out_ass


def synth_warm_editorial_bgm(total_dur: float, sr: int = E.SR) -> np.ndarray:
    """Warm, low-profile documentary ambient pad (non-fatiguing for 30+ min deep dive)."""
    n = int(round(total_dur * sr))
    t = np.arange(n, dtype=np.float32) / float(sr)
    # Slow chord progression (Am - F - C - G) every 8 seconds
    chords = [
        (110.0, 164.81, 220.0, 261.63),
        (87.31, 130.81, 174.61, 220.0),
        (130.81, 196.0, 261.63, 329.63),
        (98.0, 146.83, 196.0, 246.94),
    ]
    out = np.zeros(n, dtype=np.float32)
    step = int(8.0 * sr)
    for i in range(0, n, step):
        seg_n = min(step, n - i)
        tt = np.arange(seg_n, dtype=np.float32) / float(sr)
        ch = chords[(i // step) % len(chords)]
        env = np.minimum(1.0, tt / 1.2) * np.minimum(1.0, (seg_n / float(sr) - tt) / 1.2)
        pad = sum(np.sin(2.0 * np.pi * f * tt) * (0.28 / (k + 1)) for k, f in enumerate(ch))
        out[i : i + seg_n] = (pad * env).astype(np.float32)
    # Gentle pulse
    lfo = 0.85 + 0.15 * np.sin(2.0 * np.pi * 0.25 * t)
    return (out * lfo * 0.18).astype(np.float32)


def write_wav_mono(path: Path, samples: np.ndarray, sr: int = E.SR) -> Path:
    clipped = np.clip(samples, -0.99, 0.99)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return path


def loudnorm_two_pass(in_wav: Path, out_wav: Path, target_lufs: float = -14.6, sr: int = E.SR) -> Path:
    p = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", str(in_wav),
        "-af", f"loudnorm=I={target_lufs}:TP=-1.2:LRA=11:print_format=json",
        "-f", "null", "-",
    ], capture_output=True, text=True)
    m = re.search(r"\{[\s\S]*?\}", p.stderr)
    if m:
        st = json.loads(m.group(0))
        af = (
            f"loudnorm=I={target_lufs}:TP=-1.2:LRA=11:"
            f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
            f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
            f"offset={st['target_offset']}:linear=true"
        )
    else:
        af = f"loudnorm=I={target_lufs}:TP=-1.2:LRA=11"
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(in_wav),
        "-af", af, "-ar", str(sr), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
    ])
    return out_wav


# ==================== HIGH-CTR 1280x720 THUMBNAIL ====================
def build_thumbnail(out_jpg: Path) -> Path:
    W, H = 1280, 720
    # Background: Saylor keynote photo on the right, darkened navy editorial grade
    src = Image.open(REPO / "assets/scene_library/photos/michael_saylor_keynote.jpg").convert("RGB")
    sw, sh = src.size
    # crop to 16:9 around Saylor (upper body), then place on right half
    crop = src.crop((int(sw * 0.30), int(sh * 0.02), int(sw * 0.80), int(sh * 0.02) + int(sw * 0.50 * 9 / 16 * 1.0)))
    bg = Image.new("RGB", (W, H), (8, 13, 28))
    ph = crop.resize((int(H * crop.size[0] / crop.size[1]), H), Image.Resampling.LANCZOS)
    bg.paste(ph, (W - ph.size[0] + 330, 0))
    bg = ImageEnhance.Contrast(bg).enhance(1.15)
    bg = ImageEnhance.Brightness(bg).enhance(0.82).convert("RGBA")
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(W):
        alpha = int(240 * max(0.0, min(1.0, 1.0 - (x - 690) / 260.0)))
        gd.line([(x, 0), (x, H)], fill=(6, 10, 24, alpha))
    bg = Image.alpha_composite(bg, grad)
    d = ImageDraw.Draw(bg)

    f_badge = ImageFont.truetype(E.FONT_BOLD, 36)
    d.rounded_rectangle([48, 40, 520, 110], radius=18, fill=(245, 158, 11, 255), outline=(254, 249, 195, 255), width=4)
    d.text((72, 52), "名人訪談 · 喵解讀 EP03", font=f_badge, fill=(10, 15, 30, 255))

    def stroke_text(pos, txt, font, fill, stroke=(6, 10, 22, 255), sw=8):
        x, y = pos
        for dx in range(-sw, sw + 1, 2):
            for dy in range(-sw, sw + 1, 2):
                if dx * dx + dy * dy <= sw * sw:
                    d.text((x + dx, y + dy), txt, font=font, fill=stroke)
        d.text((x, y), txt, font=font, fill=fill)

    f_h1 = ImageFont.truetype(E.FONT_BOLD, 112)
    f_h2 = ImageFont.truetype(E.FONT_BOLD, 84)
    f_h3 = ImageFont.truetype(E.FONT_BOLD, 70)
    stroke_text((48, 136), "塞勒", f_h1, (254, 240, 138, 255))
    stroke_text((290, 170), "比特幣金庫", f_h2, (255, 255, 255, 255))
    stroke_text((48, 290), "說「不要賣」", f_h3, (255, 255, 255, 255))
    stroke_text((48, 382), "公司卻賣了？", f_h2, (244, 63, 94, 255))

    f_sub = ImageFont.truetype(E.FONT_BOLD, 34)
    d.rounded_rectangle([48, 512, 640, 578], radius=16, fill=(15, 23, 42, 235), outline=(56, 189, 248, 240), width=3)
    d.text((70, 524), "數位資本 × 21條鐵律 × 槓桿風險", font=f_sub, fill=(224, 242, 254, 255))
    f_brand = ImageFont.truetype(E.FONT_BOLD, 30)
    d.rounded_rectangle([48, 600, 470, 660], radius=14, fill=(15, 23, 42, 215), outline=(245, 158, 11, 200), width=2)
    d.text((70, 612), "幣圈報報｜以太喵 × 比特汪", font=f_brand, fill=(253, 224, 71, 255))

    # Host badges bottom-right, clear of text and of Saylor's face
    cat_im = Image.open(REPO / "assets/channel_character_assets/cat_single.png").convert("RGBA")
    dog_im = Image.open(REPO / "assets/channel_character_assets/dog_single.png").convert("RGBA")
    for char_im, cx, cy, r, ring_col in [
        (cat_im, 930, 596, 86, (250, 204, 21, 255)),
        (dog_im, 1140, 596, 86, (56, 189, 248, 255)),
    ]:
        cw, ch = char_im.size
        s = min(cw, ch)
        c = char_im.crop(((cw - s) // 2, int((ch - s) * 0.25), (cw + s) // 2, int((ch - s) * 0.25) + s))
        c = c.resize((r * 2, r * 2), Image.Resampling.LANCZOS)
        mask = Image.new("L", (r * 2, r * 2), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, r * 2, r * 2], fill=255)
        bg.paste(c, (cx - r, cy - r), mask)
        d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], outline=ring_col, width=7)

    d.rectangle([8, 8, W - 9, H - 9], outline=(245, 158, 11, 210), width=6)
    bg.convert("RGB").save(out_jpg, quality=93, optimize=True)
    return out_jpg


# ==================== EP03 SHOT SAFETY PASS (no freezes, no back-to-back Laomo) ====================
FILLER_BROLL = [
    ("nyse_building", "紐約證券交易所：上市公司募資的舞台"),
    ("jerome_powell", "央行政策與現金購買力的長期拉扯"),
    ("bitcoin_atm", "從個人持幣，到上市公司的比特幣金庫"),
    ("hong_kong_skyline", "全球資本市場如何替比特幣定價"),
    ("taipei_101_skyline", "台灣投資人也在關注的美股比特幣金庫"),
    ("mining_facility", "比特幣供給固定，需求卻來自資本市場"),
    ("asic_miner", "工作量證明：塞勒口中的數位財產基礎"),
    ("phone_trading_btc", "買 MSTR，和自己持有比特幣，是不同的風險"),
    ("bank_of_england", "法幣體系下，企業如何重新思考庫存資產"),
    ("european_central_bank", "貨幣寬鬆年代，企業現金的購買力焦慮"),
    ("white_house", "政策與監管，也會影響比特幣金庫公司"),
    ("washington_dc_timelapse", "監管環境改變，資本結構的選擇也跟著變"),
    ("us_capitol_dome", "上市公司的每一筆募資，都有揭露義務"),
    ("us_capitol_building", "公開申報文件，是檢驗說法的第一手資料"),
    ("federal_reserve_dallas", "利率環境，決定借錢買幣的成本"),
    ("c9_wallstreet_etf_tides_3d", "資金在 ETF、股票與比特幣之間流動"),
    ("c9_zoom_lens_macro_desk_3d", "把財報細節放大，才看得清楚風險"),
    ("metaphor_bull_vs_bear", "放大是雙向的：多頭與空頭都一樣"),
    ("metaphor_l2_train", "資本市場這班列車，不會永遠同一速度"),
    ("metaphor_nokia_vs_eth", "企業轉型的賭注，從來不是零風險"),
]

_SRC_DUR_CACHE: dict[str, float] = {}

def source_duration(p: Path) -> float:
    k = str(p)
    if k not in _SRC_DUR_CACHE:
        _SRC_DUR_CACHE[k] = probe_duration(p)
    return _SRC_DUR_CACHE[k]

def studio_limit(sh: dict[str, Any]) -> float:
    """Max rendered clip length: <= source-0.25s, <= router forward-safe max, Laomo <= 3.0s."""
    p = Path(sh["clip"])
    lim = source_duration(p) - 0.25
    if sh["kind"] == "laomo":
        lim = min(lim, LAOMO_FORWARD_SAFE_MAX.get(p.name, 3.0), 3.0)
    else:
        lim = min(lim, forward_safe_max_dur(p))
    return lim

def enforce_shot_safety(shots: list[dict[str, Any]], used_broll: set[str]) -> list[dict[str, Any]]:
    xf = E.XFADE_DUR
    fillers = [(k, h) for k, h in FILLER_BROLL if str(BROLL_ASSETS[k]) not in used_broll and BROLL_ASSETS[k].exists()]
    filler_i = 0
    vt_rot = 0

    def next_filler(dur_total: float) -> dict[str, Any]:
        nonlocal filler_i
        if filler_i >= len(fillers):
            raise RuntimeError("Ran out of unique filler B-roll")
        k, h = fillers[filler_i]
        filler_i += 1
        used_broll.add(str(BROLL_ASSETS[k]))
        return {"kind": "broll", "asset": BROLL_ASSETS[k], "headline": h, "accent": (56, 189, 248), "xfade": "fade"}

    def alt_vtuber_clip(sh: dict[str, Any], need: float) -> tuple[Path, float]:
        nonlocal vt_rot
        ch = "meow" if sh.get("speaker") == "cat" else "woof"
        cands: list[Path] = []
        for emo, pool in MIXED_POOLS_FOR(ch):
            for rel in pool:
                p = REPO / rel
                if p.exists() and p not in cands:
                    cands.append(p)
        vt_rot += 1
        cands = cands[vt_rot % len(cands):] + cands[: vt_rot % len(cands)]
        for p in cands:
            lim = min(source_duration(p) - 0.25, forward_safe_max_dur(p))
            if lim >= need and p.name != Path(sh["clip"]).name:
                return p, lim
        return Path(sh["clip"]), studio_limit(sh)

    # 1) split over-long studio shots
    out: list[dict[str, Any]] = []
    for sh in shots:
        if sh["kind"] not in ("vtuber", "laomo"):
            out.append(sh)
            continue
        sd = sh["end"] - sh["start"]
        lim = studio_limit(sh)
        if sd + xf <= lim + 1e-3:
            sh["dur"] = sd + xf
            out.append(sh)
            continue
        if sh["kind"] == "vtuber":
            # Semantic binding (2026-12-28): never split a line into alternate clips
            # (alt_vtuber_clip rotated through MIXED pools). Keep the bound clip whole;
            # the renderer ping-pongs it when the line is longer than the clip.
            sh["dur"] = sd + xf
            out.append(sh)
            continue
        if False and sh["kind"] == "vtuber":
            # retired: split mid-line into several talking clips
            n = 2
            while sd / n + xf > lim - 0.05 and n < 8:
                n += 1
            piece = sd / n
            for j in range(n):
                cp = dict(sh)
                cp["start"] = sh["start"] + j * piece
                cp["end"] = sh["start"] + (j + 1) * piece
                if j > 0:
                    clip_p, _ = alt_vtuber_clip(sh, piece + xf)
                    cp["clip"] = clip_p
                cp["dur"] = piece + xf
                if piece + xf > studio_limit(cp) + 1e-3:
                    raise RuntimeError(f"vtuber piece too long {piece:.2f} for {Path(cp['clip']).name}")
                out.append(cp)
        else:
            # Laomo: keep each Laomo slice <= 3.0s rendered, separated by unique cutaways
            max_piece = min(lim, 3.0) - xf - 0.02
            n_l = max(2, int(math.ceil(sd / (2 * max_piece))))
            n_c = n_l - 1
            # allocate: cutaways get ~45% if possible, each cutaway 2.2-5.5s
            l_total = min(sd * 0.55, n_l * max_piece)
            c_total = sd - l_total
            while c_total / n_c > 6.0:
                n_l += 1
                n_c += 1
                l_total = min(sd * 0.55, n_l * max_piece)
                c_total = sd - l_total
            lp = l_total / n_l
            cpz = c_total / n_c
            t = sh["start"]
            for j in range(n_l):
                lsh = dict(sh)
                if j > 0:
                    names = [n for n in ("lean-in-grey.mp4", "explain-grey.mp4", "point-screen-grey.mp4")]
                    lsh["clip"] = LAOMO_30FPS_DIR / names[j % len(names)]
                lsh["start"] = t
                lsh["end"] = t + lp
                lsh["dur"] = lp + xf
                if lp + xf > studio_limit(lsh) + 1e-3:
                    raise RuntimeError("laomo piece too long")
                out.append(lsh)
                t += lp
                if j < n_l - 1:
                    f = next_filler(cpz)
                    f["start"] = t
                    f["end"] = t + cpz
                    f["dur"] = cpz + xf
                    out.append(f)
                    t += cpz
    # 2) fix back-to-back Laomo: re-lay every Laomo run as L, C, L, C ... L inside the same time span
    fixed: list[dict[str, Any]] = []
    i = 0
    while i < len(out):
        if out[i]["kind"] != "laomo":
            fixed.append(out[i])
            i += 1
            continue
        j = i
        while j + 1 < len(out) and out[j + 1]["kind"] == "laomo":
            j += 1
        run = out[i : j + 1]
        if len(run) == 1:
            fixed.append(run[0])
            i = j + 1
            continue
        span0 = run[0]["start"]
        span1 = run[-1]["end"]
        span = span1 - span0
        max_l = min(studio_limit(r_) for r_ in run) - xf - 0.02
        max_l = min(max_l, 2.75)
        chosen = None
        for k in range(2, 9):
            max_c = (span - 1.5 * k) / (k - 1)
            if max_c < 2.0:
                continue
            c_each = min(4.2, max_c)
            l_each = (span - c_each * (k - 1)) / k
            if l_each <= max_l + 1e-6 and l_each >= 1.5:
                chosen = (k, l_each, c_each)
                break
        if chosen is None and span <= max_l + xf:
            one = dict(run[0])
            one["end"] = span1
            one["dur"] = span + xf
            fixed.append(one)
            i = j + 1
            continue
        if chosen is None:
            raise RuntimeError(f"Laomo run cannot be alternated: span={span:.2f}")
        k, l_each, c_each = chosen
        names = ["lean-in-grey.mp4", "explain-grey.mp4", "point-screen-grey.mp4"]
        t = span0
        for q in range(k):
            lsh = dict(run[min(q, len(run) - 1)])
            lsh["clip"] = LAOMO_30FPS_DIR / names[q % len(names)]
            lsh["start"] = t
            lsh["end"] = t + l_each
            lsh["dur"] = l_each + xf
            if l_each + xf > studio_limit(lsh) + 1e-3:
                raise RuntimeError("laomo relaid piece too long")
            fixed.append(lsh)
            t += l_each
            if q < k - 1:
                f = next_filler(c_each)
                f["start"] = t
                f["end"] = t + c_each
                f["dur"] = c_each + xf
                fixed.append(f)
                t += c_each
        i = j + 1
    out = fixed

    # 3) renumber ids & verify continuity
    for idx, sh in enumerate(out):
        sh["id"] = f"m{idx + 1:03d}_{sh['kind']}"
        if idx > 0 and abs(sh["start"] - out[idx - 1]["end"]) > 0.2:
            raise RuntimeError(f"timeline gap at {sh['id']}: {out[idx-1]['end']} -> {sh['start']}")
    for i in range(len(out) - 1):
        if out[i]["kind"] == "laomo" and out[i + 1]["kind"] == "laomo":
            raise RuntimeError("back-to-back laomo remains")
    for sh in out:
        if sh["kind"] in ("vtuber", "laomo"):
            if sh["dur"] > studio_limit(sh) + 1e-3:
                raise RuntimeError(f"studio shot exceeds safe limit: {sh['id']} {sh['dur']:.2f} > {studio_limit(sh):.2f}")
    return out

def MIXED_POOLS_FOR(ch: str):
    from video_engine_v2.vtuber_emotion_router import MIXED_30FPS_POOLS
    return list(MIXED_30FPS_POOLS[ch].items())




def rebuild_laomo_section(shots: list[dict[str, Any]], used_broll: set[str]) -> list[dict[str, Any]]:
    """Re-lay the whole Laomo section as L(<=2.75s), cutaway(>=3s), L, cutaway ... with no back-to-back Laomo."""
    xf = E.XFADE_DUR
    idx = [i for i, s in enumerate(shots) if s["kind"] == "laomo"]
    if not idx:
        return shots
    a, b = idx[0], idx[-1]
    seg = shots[a : b + 1]
    span0, span1 = seg[0]["start"], seg[-1]["end"]
    span = span1 - span0
    cuts = [s for s in seg if s["kind"] in ("broll", "html")]
    fillers = [(k, h) for k, h in FILLER_BROLL if str(BROLL_ASSETS[k]) not in used_broll and BROLL_ASSETS[k].exists()]
    laomo_tpl = next(s for s in seg if s["kind"] == "laomo")
    max_l = 2.75
    best = None
    for k in range(3, 30):
        n_c = k - 1
        l_each = 2.5
        c_each = (span - k * l_each) / n_c
        if 3.4 <= c_each <= 5.8:
            best = (k, l_each, c_each)
            break
    if best is None:
        for k in range(3, 30):
            n_c = k - 1
            c_each = 4.2
            l_each = (span - n_c * c_each) / k
            if 1.8 <= l_each <= max_l:
                best = (k, l_each, c_each)
                break
    if best is None:
        raise RuntimeError("Cannot lay out Laomo section")
    k, l_each, c_each = best
    n_c = k - 1
    pool = list(cuts)
    fi = 0
    while len(pool) < n_c:
        if fi >= len(fillers):
            raise RuntimeError("not enough unique cutaways for Laomo section")
        kk, hh = fillers[fi]
        fi += 1
        used_broll.add(str(BROLL_ASSETS[kk]))
        pool.append({"kind": "broll", "asset": BROLL_ASSETS[kk], "headline": hh, "accent": (56, 189, 248), "xfade": "fade"})
    pool = pool[:n_c]
    names = ["lean-in-grey.mp4", "explain-grey.mp4", "point-screen-grey.mp4"]
    new: list[dict[str, Any]] = []
    t = span0
    for q in range(k):
        lsh = dict(laomo_tpl)
        lsh["clip"] = LAOMO_30FPS_DIR / names[q % 3]
        lsh["kicker"] = laomo_tpl.get("kicker", "老莫深度分析")
        lsh["start"] = t
        lsh["end"] = t + l_each
        lsh["dur"] = l_each + xf
        if l_each + xf > studio_limit(lsh) + 1e-3:
            raise RuntimeError("laomo slice too long")
        new.append(lsh)
        t += l_each
        if q < n_c:
            c = dict(pool[q])
            c["start"] = t
            c["end"] = t + c_each
            c["dur"] = c_each + xf
            new.append(c)
            t += c_each
    out = shots[:a] + new + shots[b + 1 :]
    for i, s in enumerate(out):
        s["id"] = f"m{i + 1:03d}_{s['kind']}"
    for i in range(len(out) - 1):
        if out[i]["kind"] == "laomo" and out[i + 1]["kind"] == "laomo":
            raise RuntimeError("back-to-back laomo")
    print(f"[MAIN] Laomo section relaid: {k} Laomo x {l_each:.2f}s, {n_c} cutaways x {c_each:.2f}s", flush=True)
    return out


# ==================== MAIN 16:9 BUILDER ====================
def build_main_video(
    script: dict[str, Any],
    tts_map: dict[str, tuple[Path, float]],
    scenes_html: Path,
) -> dict[str, Any]:
    intro_dur = min(6.5, probe_duration(REPO / "info.mp4"))
    outro_dur = 15.0
    outro_mp3 = REPO / "outro.mp3"

    broll_guard = E.BrollUniquenessGuard()
    shots: list[dict[str, Any]] = []
    placements: dict[str, tuple[float, float]] = {}
    sfx_events: list[tuple[float, str]] = []
    chapter_starts: dict[str, float] = {}
    laomo_start: float | None = None

    cur_t = 0.0
    vt_idx_cat = 0
    vt_idx_dog = 0
    laomo_idx = 0
    shot_seq = 0
    intro_inserted = False
    intro_start = 0.0
    used_vtuber_clips: set[str] = set()

    def next_id(tag: str) -> str:
        nonlocal shot_seq
        shot_seq += 1
        return f"m{shot_seq:03d}_{tag}"

    for b in script["beats"]:
        # Insert fixed brand intro right after cold_open beats!
        if not intro_inserted and b["chapter"] != "cold_open":
            intro_inserted = True
            intro_start = cur_t
            shots.append({
                "id": next_id("fixed_intro"),
                "kind": "intro",
                "start": cur_t,
                "end": cur_t + intro_dur,
                "dur": intro_dur,
                "xfade": "fade",
            })
            cur_t += intro_dur + 0.15

        if b["chapter"] not in chapter_starts:
            chapter_starts[b["chapter"]] = cur_t
        if b["speaker"] == "laomo" and laomo_start is None:
            laomo_start = cur_t

        _, beat_dur = tts_map[b["id"]]
        placements[b["id"]] = (cur_t, beat_dur)
        if b.get("sfx"):
            sfx_events.append((cur_t, b["sfx"]))

        # Plan sub-shots across beat_dur so EVERY shot is 3.3–6.5s (silky pacing!)
        # and VTuber <= 4.35s, Laomo <= 3.35s, zero duplicate B-roll!
        raw_slots = list(b.get("shots", []))
        if not raw_slots:
            raw_slots = [{"type": "laomo" if b["speaker"] == "laomo" else "vtuber", "kicker": "深度解析", "headline": ""}]

        # Calculate desired durations for non-repeating shots (html/broll ~5.8s each)
        # and fill all remaining time with forward-only VTuber or Laomo studio shots!
        speaker = b["speaker"]
        is_laomo = (speaker == "laomo")
        # One spoken line keeps ONE bound studio clip (no rotating sub-shots).
        max_studio = 3.35 if is_laomo else 1e6
        default_kicker = next((s.get("kicker") for s in raw_slots if s.get("kicker")), b["chapter"].upper())
        default_hl = next((s.get("headline") for s in raw_slots if s.get("headline")), b.get("display_sub", "")[:34])

        # Build an ordered list of visual slots totaling beat_dur
        special_slots = [s for s in raw_slots if s["type"] in ("html", "broll")]
        # Reserve up to 6.2s per special slot (capped so at least 1 studio shot fits when beat > 8s)
        spec_alloc = min(6.2, (beat_dur * 0.58) / max(1, len(special_slots))) if special_slots else 0.0
        rem_for_studio = max(0.0, beat_dur - spec_alloc * len(special_slots))
        n_studio = max(1, int(math.ceil(rem_for_studio / max_studio))) if rem_for_studio > 0.5 else 0

        # Interleave studio shots and special slots cleanly
        planned: list[tuple[dict[str, Any], float]] = []
        studio_dur = rem_for_studio / n_studio if n_studio > 0 else 0.0
        s_idx = 0
        sp_idx = 0
        # Start with first shot matching raw_slots[0] type
        start_with_special = (raw_slots[0]["type"] in ("html", "broll")) and len(special_slots) > 0
        turn_special = start_with_special
        while s_idx < n_studio or sp_idx < len(special_slots):
            if turn_special and sp_idx < len(special_slots):
                planned.append((special_slots[sp_idx], spec_alloc))
                sp_idx += 1
                turn_special = False
            elif s_idx < n_studio:
                planned.append(({"type": "laomo" if is_laomo else "vtuber", "kicker": default_kicker, "headline": default_hl}, studio_dur))
                s_idx += 1
                if sp_idx < len(special_slots):
                    turn_special = True
            elif sp_idx < len(special_slots):
                planned.append((special_slots[sp_idx], spec_alloc))
                sp_idx += 1

        # Normalize planned durations to exact beat_dur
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
            elif stype == "laomo":
                clip_name = LAOMO_30FPS_CLIPS[laomo_idx % len(LAOMO_30FPS_CLIPS)]
                laomo_idx += 1
                clip_p = LAOMO_30FPS_DIR / clip_name
                used_vtuber_clips.add(clip_name)
                shots.append({
                    "id": next_id("laomo"),
                    "kind": "laomo",
                    "clip": clip_p,
                    "speaker": "laomo",
                    "kicker": rs.get("kicker", "老莫深度分析"),
                    "headline": rs.get("headline", ""),
                    "start": cur_t,
                    "end": cur_t + sd,
                    "dur": min(sd + E.XFADE_DUR, LAOMO_FORWARD_SAFE_MAX[clip_name]),
                    "xfade": "fade",
                })
            else:
                char_key = "meow" if speaker == "cat" else "woof"
                if char_key == "meow":
                    clip_p, safe_max, _ = select_mixed_30fps_clip("meow", b["tts"], shot_index=vt_idx_cat, explicit=b.get("emotion"), repo_root=REPO)
                    vt_idx_cat += 1
                    fallback = REPO / "assets/vtuber_v3/meow_v3_talk_excited.mp4"
                else:
                    clip_p, safe_max, _ = select_mixed_30fps_clip("woof", b["tts"], shot_index=vt_idx_dog, explicit=b.get("emotion"), repo_root=REPO)
                    vt_idx_dog += 1
                    fallback = REPO / "assets/vtuber_v3/woof_v3_talk_confident.mp4"
                # Duration never swaps the bound clip; long lines ping-pong the same clip.
                used_vtuber_clips.add(clip_p.name)
                shots.append({
                    "id": next_id("vt"),
                    "kind": "vtuber",
                    "clip": clip_p,
                    "speaker": speaker,
                    "kicker": rs.get("kicker", "名人訪談"),
                    "headline": rs.get("headline", ""),
                    "start": cur_t,
                    "end": cur_t + sd,
                    "dur": min(sd + E.XFADE_DUR, safe_max),
                    "xfade": "fade",
                })
            cur_t += sd

        cur_t += 0.16  # Clean natural conversational breath

    used_broll_paths = {str(x["asset"]) for x in shots if x["kind"] == "broll"}
    shots = enforce_shot_safety(shots, used_broll_paths)
    shots = rebuild_laomo_section(shots, used_broll_paths)
    (WORK_DIR / "main_shot_timeline.json").write_text(json.dumps([{k: (str(v) if isinstance(v, Path) else v) for k, v in x.items() if k != "params"} for x in shots], ensure_ascii=False, indent=1), encoding="utf-8")

    # Append Native 16:9 Fixed Outro (15.0s)
    outro_start = cur_t
    shots.append({
        "id": next_id("fixed_outro"),
        "kind": "html",
        "scene": "v9_native_16x9_outro",
        "params": {
            "avatar_url": f"file://{REPO / 'assets/channel_character_assets/avatar.png'}",
            "left_label": "推薦觀看｜名人訪談系列精選",
            "headline": "喜歡這集《名人訪談 · 喵解讀 EP03》嗎？記得訂閱「幣圈報報」！",
            "sub": "以太喵 × 比特汪｜拆解麥可・塞勒的比特幣金庫、數位資本與槓桿風險",
        },
        "start": outro_start,
        "end": outro_start + outro_dur,
        "dur": outro_dur,
        "xfade": "fade",
    })
    total_dur = outro_start + outro_dur

    print(f"[MAIN] Planned {len(shots)} shots, total_dur={total_dur:.2f}s ({total_dur/60:.2f} min), unique B-roll={len(broll_guard._seen_paths)}", flush=True)

    # 1. Render all HTML5 Canvas scenes in parallel via Chrome CDP
    html_manifest = []
    for sh in shots:
        if sh["kind"] == "html":
            out_p = CLIPS_MAIN / f"{sh['id']}.mp4"
            html_manifest.append({
                "id": sh["id"],
                "scene": sh["scene"],
                "start": round(sh["start"], 4),
                "dur": round(sh["dur"], 4),
                "params": sh["params"],
                "out": str(out_p),
            })

    html_manifest_todo = [m for m in html_manifest if not (Path(m["out"]).exists() and Path(m["out"]).stat().st_size > 10000)]
    print(f"[MAIN] Rendering {len(html_manifest_todo)}/{len(html_manifest)} 30fps HTML5 Canvas scenes in parallel...", flush=True)
    if html_manifest_todo:
        E.render_html_scenes_parallel(
            html_manifest_todo,
            {"total_dur": round(total_dur, 3), "chapters": []},
            scenes_html,
            WORK_DIR,
            workers=4,
            width=1920,
            height=1080,
        )

    # 2. Render intro, VTuber, Laomo, and B-roll shots in parallel (6 workers)
    mask_path = WORK_DIR / "intro_foreground_mask.png"

    def _render_non_html(sh: dict[str, Any]) -> str:
        out_p = CLIPS_MAIN / f"{sh['id']}.mp4"
        if out_p.exists() and out_p.stat().st_size > 10000:
            return sh["id"]
        if sh["kind"] == "intro":
            E.render_blurred_ambient_intro(out_p, sh["dur"] + E.XFADE_DUR, mask_path)
        elif sh["kind"] in ("vtuber", "laomo"):
            render_studio_shot_ffmpeg(
                sh["clip"], out_p, sh["dur"], sh["kicker"], sh["headline"],
                OVERLAYS_MAIN, speaker=sh["speaker"],
            )
        elif sh["kind"] == "broll":
            render_broll_shot_ffmpeg(
                sh["asset"], out_p, sh["dur"], sh["headline"], sh["accent"], OVERLAYS_MAIN,
            )
        return sh["id"]

    non_html = [sh for sh in shots if sh["kind"] != "html"]
    print(f"[MAIN] Rendering {len(non_html)} studio/B-roll/intro shots with 6 parallel workers...", flush=True)
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(_render_non_html, sh) for sh in non_html]
        done = 0
        for f in as_completed(futs):
            f.result()
            done += 1
            if done % 60 == 0 or done == len(non_html):
                print(f"  [MAIN] non-html rendered {done}/{len(non_html)}", flush=True)

    # 3. Chunked xfade assembly (16 shots per chunk -> parallel -> stream-copy concat!)
    chunk_size = 16
    chunks: list[tuple[int, list[dict[str, Any]]]] = []
    for ci in range(0, len(shots), chunk_size):
        chunks.append((ci // chunk_size, shots[ci : ci + chunk_size]))

    def _build_chunk(ci: int, ch_shots: list[dict[str, Any]]) -> tuple[int, Path]:
        out_c = CHUNKS_MAIN / f"chunk_{ci:03d}.mp4"
        if out_c.exists() and out_c.stat().st_size > 500000:
            # Verify valid mp4 moov atom via ffprobe
            try:
                if probe_duration(out_c) > 5.0:
                    return ci, out_c
            except Exception:
                out_c.unlink(missing_ok=True)
        t_base = ch_shots[0]["start"]
        ch_dur = ch_shots[-1]["end"] - t_base
        tuples = [(CLIPS_MAIN / f"{s['id']}.mp4", s["start"] - t_base, s.get("xfade", "fade")) for s in ch_shots]
        E.stitch_chunk_xfade(tuples, out_c, ch_dur)
        return ci, out_c

    print(f"[MAIN] Stitching {len(chunks)} chunks via xfade in parallel (4 workers)...", flush=True)
    chunk_paths: dict[int, Path] = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        for ci, cp in ex.map(lambda x: _build_chunk(*x), chunks):
            chunk_paths[ci] = cp

    concat_list = WORK_DIR / "main_chunks_concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{chunk_paths[i]}'" for i in sorted(chunk_paths)) + "\n",
        encoding="utf-8",
    )
    video_only = WORK_DIR / "main_video_only.mp4"
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_list), "-c", "copy", str(video_only),
    ])

    # 4. Build ASS Subtitles
    cues = build_subtitle_cues(script["beats"], placements, max_units=26.0)
    ass_path = WORK_DIR / "main_subtitles.ass"
    write_ass_file(cues, ass_path, 1920, 1080, font_size=46, margin_v=36)

    # 5. Master Audio Mix (Voice + SFX + BGM ducked + info.mp3 + outro.mp3 -> Two-pass -14.6 LUFS)
    print("[MAIN] Mixing master audio & two-pass loudnorm...", flush=True)
    n_samples = int(round(total_dur * E.SR))
    voice_bus = np.zeros(n_samples, dtype=np.float32)
    voice_mask = np.zeros(n_samples, dtype=np.float32)
    for bid, (ts, _) in placements.items():
        arr = E.load_audio_mono(tts_map[bid][0])
        i0 = int(round(ts * E.SR))
        i1 = min(n_samples, i0 + len(arr))
        if i1 > i0:
            voice_bus[i0:i1] += arr[: i1 - i0] * 1.15
            voice_mask[i0:i1] = 1.0

    sfx_bus = np.zeros(n_samples, dtype=np.float32)
    for ts, kind in sfx_events:
        arr = E.synth_sfx(kind)
        i0 = int(round(ts * E.SR))
        i1 = min(n_samples, i0 + len(arr))
        if i1 > i0:
            sfx_bus[i0:i1] += arr[: i1 - i0] * 0.24

    bgm_bus = synth_warm_editorial_bgm(total_dur)
    # Duck BGM under voice & silence during intro/outro
    duck = np.where(voice_mask > 0.5, 0.30, 0.65).astype(np.float32)
    i_in0, i_in1 = int(intro_start * E.SR), min(n_samples, int((intro_start + intro_dur) * E.SR))
    i_out0 = int(outro_start * E.SR)
    duck[i_in0:i_in1] = 0.0
    duck[i_out0:] = 0.0
    bgm_bus *= duck

    # Add signature fixed intro music (info.mp3) & fixed outro music (outro.mp3)
    brand_bus = np.zeros(n_samples, dtype=np.float32)
    info_arr = E.load_audio_mono(REPO / "info.mp3")
    L_in = min(len(info_arr), i_in1 - i_in0)
    if L_in > 0:
        fade_out = np.linspace(1.0, 0.0, min(int(0.4 * E.SR), L_in), dtype=np.float32)
        seg = info_arr[:L_in].copy() * 0.85
        seg[-len(fade_out):] *= fade_out
        brand_bus[i_in0 : i_in0 + L_in] += seg

    outro_arr = E.load_audio_mono(outro_mp3)
    L_out = min(len(outro_arr), n_samples - i_out0)
    if L_out > 0:
        fade_in = np.linspace(0.0, 1.0, min(int(0.5 * E.SR), L_out), dtype=np.float32)
        fade_out = np.linspace(1.0, 0.0, min(int(1.2 * E.SR), L_out), dtype=np.float32)
        seg = outro_arr[:L_out].copy() * 0.85
        seg[:len(fade_in)] *= fade_in
        seg[-len(fade_out):] *= fade_out
        brand_bus[i_out0 : i_out0 + L_out] += seg

    mix = voice_bus + sfx_bus + bgm_bus + brand_bus
    raw_wav = WORK_DIR / "main_master_raw.wav"
    norm_wav = WORK_DIR / "main_master_norm.wav"
    write_wav_mono(raw_wav, mix)
    loudnorm_two_pass(raw_wav, norm_wav, target_lufs=-15.0)

    # 6. Burn subtitles + Mux Master & CRF 20 Upload Copy
    master_mp4 = OUT_DIR / "interview_ep03_saylor_v9_main.mp4"
    crf20_mp4 = OUT_DIR / "interview_ep03_saylor_v9_main_upload.mp4"
    ass_esc = str(ass_path).replace(":", "\\:")
    print("[MAIN] Burning subtitles & encoding Master (CRF 18)...", flush=True)
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(video_only), "-i", str(norm_wav),
        "-vf", f"ass='{ass_esc}',setsar=1,setdar=16/9,format=yuv420p",
        "-map", "0:v:0", "-map", "1:a:0",
        "-r", str(E.FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(E.SR), "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(master_mp4),
    ])

    print("[MAIN] Encoding Upload Copy (CRF 23, <=480MiB)...", flush=True)
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(master_mp4),
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-pix_fmt", "yuv420p", "-color_range", "tv",
        "-c:a", "copy", "-movflags", "+faststart", str(crf20_mp4),
    ])

    return {
        "master_mp4": str(master_mp4),
        "crf20_mp4": str(crf20_mp4),
        "duration_s": round(probe_duration(crf20_mp4), 2),
        "lufs": round(probe_lufs(crf20_mp4), 2),
        "master_mb": round(master_mp4.stat().st_size / 1e6, 1),
        "crf20_mb": round(crf20_mp4.stat().st_size / 1e6, 1),
        "intro_start": round(intro_start, 2),
        "outro_start": round(outro_start, 2),
        "laomo_start": round(laomo_start or (outro_start - 180), 2),
        "chapter_starts": {k: round(v, 2) for k, v in chapter_starts.items()},
        "unique_broll": len(broll_guard._seen_paths),
        "used_vtuber_clips": sorted(used_vtuber_clips),
    }



# ==================== SHORTS VERBATIM WORD-TIMED SUBTITLES ====================
async def _shorts_boundaries(text: str, speaker: str) -> list[dict[str, Any]]:
    import edge_tts as _e
    voice, rate, pitch = VOICES.get(speaker, VOICES["cat"])
    for attempt in range(4):
        try:
            comm = _e.Communicate(text, voice=voice, rate=rate, pitch=pitch, boundary="WordBoundary")
            out = []
            async for ch in comm.stream():
                if ch["type"] == "WordBoundary":
                    out.append({"t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7, "text": ch["text"]})
            return out
        except Exception:
            if attempt == 3:
                raise
            await asyncio.sleep(1.5 * (attempt + 1))
    return []


def _norm_ch(c: str) -> str:
    return c.lower()


def build_shorts_verbatim_cues(
    sbeats: list[dict[str, Any]],
    placements: dict[str, tuple[float, float]],
    tts_dir: Path,
    max_units: float = 10.5,
) -> list[tuple[float, float, str]]:
    cues: list[tuple[float, float, str]] = []
    for b in sbeats:
        bid = b["id"]
        t0, dur = placements[bid]
        text = b["tts"]
        bpath = tts_dir / f"{bid}.boundaries.json"
        if not bpath.exists():
            wb = asyncio.run(_shorts_boundaries(text, b["speaker"]))
            bpath.write_text(json.dumps(wb, ensure_ascii=False), encoding="utf-8")
        wb = json.loads(bpath.read_text(encoding="utf-8"))
        # leading silence trimmed by silenceremove (start_duration=0.02)
        lead = 0.0
        if wb:
            lead = max(0.0, wb[0]["t"] - 0.02)
        # map each boundary token onto character positions in the original text
        spans: list[tuple[int, int, float, float]] = []
        pos = 0
        low = text.lower()
        for w in wb:
            tok = w["text"].lower()
            j = low.find(tok, pos)
            if j < 0:
                continue
            spans.append((j, j + len(tok), max(0.0, w["t"] - lead), max(0.0, w["t"] + w["d"] - lead)))
            pos = j + len(tok)
        # per-character start/end times
        n = len(text)
        cs = [None] * n
        ce = [None] * n
        for (a, z, st, en) in spans:
            m = max(1, z - a)
            for k in range(a, z):
                cs[k] = st + (en - st) * (k - a) / m
                ce[k] = st + (en - st) * (k - a + 1) / m
        # fill gaps (punctuation) with neighbours
        last = 0.0
        for k in range(n):
            if cs[k] is None:
                cs[k] = last
            last = cs[k]
        last = dur
        for k in range(n - 1, -1, -1):
            if ce[k] is None:
                ce[k] = last
            last = ce[k]

        def units(s: str) -> float:
            u = 0.0
            for ch in s:
                if ord(ch) < 128:
                    u += 0.56
                elif ch in "，。！？：；、「」『』（）—…":
                    u += 0.55
                else:
                    u += 1.0
            return u

        # phrase chunks split after punctuation
        chunks: list[tuple[int, int]] = []
        st = 0
        for k, ch in enumerate(text):
            if ch in "，。！？：；、":
                chunks.append((st, k + 1))
                st = k + 1
        if st < n:
            chunks.append((st, n))
        # merge short chunks / split long chunks at word boundaries
        word_starts = {a for (a, z, _, _) in spans}
        lines: list[tuple[int, int]] = []
        cur: tuple[int, int] | None = None
        def quote_open(seg: str) -> bool:
            return seg.count("「") != seg.count("」") or seg.count("『") != seg.count("』")
        merged: list[tuple[int, int]] = []
        for (a, z) in chunks:
            if merged and quote_open(text[merged[-1][0]:merged[-1][1]]):
                merged[-1] = (merged[-1][0], z)
            else:
                merged.append((a, z))
        chunks = merged
        for (a, z) in chunks:
            if cur is None:
                cur = (a, z)
            elif units(text[cur[0]:z].strip()) <= max_units:
                cur = (cur[0], z)
            else:
                lines.append(cur)
                cur = (a, z)
            while cur is not None and units(text[cur[0]:cur[1]].strip()) > max_units:
                a0, z0 = cur
                # candidate split points: word starts inside, prefer near middle, not leaving orphans
                cands = [p for p in sorted(word_starts) if a0 + 2 <= p <= z0 - 2 and not quote_open(text[a0:p])]
                if not cands:
                    break
                mid = (a0 + z0) / 2
                p = min(cands, key=lambda q: abs(q - mid))
                lines.append((a0, p))
                cur = (p, z0)
        if cur is not None:
            lines.append(cur)
        # merge tiny lines (< 3.2 units) into a neighbour when it fits
        ml: list[tuple[int, int]] = []
        for (a, z) in lines:
            if ml and units(text[a:z].strip()) < 3.2 and units(text[ml[-1][0]:z].strip()) <= max_units + 3.0:
                ml[-1] = (ml[-1][0], z)
            else:
                ml.append((a, z))
        if len(ml) >= 2 and units(text[ml[0][0]:ml[0][1]].strip()) < 3.2 and units(text[ml[0][0]:ml[1][1]].strip()) <= max_units + 4.0:
            ml[1] = (ml[0][0], ml[1][1]); ml = ml[1:]
        lines = ml
        if os.environ.get("SUBDBG"):
            print("LINES", b["id"], [text[a:z] for a, z in lines], flush=True)
        beat_cues = []
        for (a, z) in lines:
            raw = text[a:z].strip()
            disp = re.sub(r"[，,、：:。；;]+$", "", raw)
            disp = disp.strip()
            if not disp:
                continue
            # trim index to stripped
            a2 = a + (len(text[a:z]) - len(text[a:z].lstrip()))
            z2 = z - (len(text[a:z]) - len(text[a:z].rstrip()))
            s_t = t0 + max(0.0, cs[a2] - 0.04)
            e_t = t0 + min(dur, ce[z2 - 1] + 0.10)
            beat_cues.append([s_t, e_t, disp, raw])
        for i in range(len(beat_cues) - 1):
            if beat_cues[i][1] > beat_cues[i + 1][0]:
                midt = (beat_cues[i][1] + beat_cues[i + 1][0]) / 2
                beat_cues[i][1] = midt
                beat_cues[i + 1][0] = midt
        for s_t, e_t, disp, raw in beat_cues:
            cues.append((s_t, max(e_t, s_t + 0.3), disp))
        joined = "".join(r for _, _, _, r in beat_cues)
        if re.sub(r"\s", "", joined) != re.sub(r"\s", "", text):
            print(f"[SHORTS][SUB WARN] {bid} coverage mismatch: {joined} vs {text}", flush=True)
    return cues


# ==================== 9:16 COMPANION TRAFFIC SHORTS BUILDER ====================
def build_shorts_video(
    script: dict[str, Any],
    tts_map: dict[str, tuple[Path, float]],
    scenes_html: Path,
) -> dict[str, Any]:
    sbeats = script["shorts_beats"]
    shots: list[dict[str, Any]] = []
    placements: dict[str, tuple[float, float]] = {}
    sfx_events: list[tuple[float, str]] = []

    cur_t = 0.0
    vt_idx_cat = 0
    vt_idx_dog = 0

    for idx, b in enumerate(sbeats):
        _, beat_dur = tts_map[b["id"]]
        placements[b["id"]] = (cur_t, beat_dur)
        if b.get("sfx"):
            sfx_events.append((cur_t, b["sfx"]))
        vis = b["visual"]
        if b["speaker"] == "dog" and vis["type"] == "html" and b["id"] in ("sh02", "sh04"):
            # videoReview fix: live 30fps 比特汪 (vtuber_v3) alternating with the HTML5 Canvas infographic
            if b["id"] == "sh02":
                plan = [
                    ("vtuber", 2.9, REPO / "assets/vtuber_v3/woof_v3_talk_shocked_drama.mp4"),
                    ("html", None, None),
                    ("vtuber", 2.9, REPO / "assets/vtuber_v3/woof_v3_talk_confident.mp4"),
                ]
            else:
                plan = [
                    ("vtuber", 2.8, REPO / "assets/vtuber_v3/woof_v3_talk_confident.mp4"),
                    ("html", None, None),
                ]
            fixed = sum(d for _, d, _ in plan if d is not None)
            html_d = beat_dur - fixed
            t = cur_t
            for k, (kind, d, clip_p) in enumerate(plan):
                dd = html_d if kind == "html" else d
                if kind == "vtuber":
                    lim = min(forward_safe_max_dur(clip_p), probe_duration(clip_p) - 0.25)
                    if dd + E.XFADE_DUR > lim:
                        raise RuntimeError(f"dog shorts shot too long {dd:.2f} > {lim:.2f}")
                    shots.append({"id": f"sh{idx:02d}_{k}_vt", "kind": "vtuber", "clip": clip_p,
                                  "top_tag": vis["params"].get("tag", "名人訪談 · 喵解讀 EP03"),
                                  "start": t, "end": t + dd, "dur": dd + E.XFADE_DUR, "xfade": "fade"})
                else:
                    shots.append({"id": f"sh{idx:02d}_html", "kind": "html", "scene": "v9_shorts_card",
                                  "params": vis["params"], "start": t, "end": t + dd,
                                  "dur": dd + E.XFADE_DUR, "xfade": "fade"})
                t += dd
            cur_t += beat_dur
        elif vis["type"] == "vtuber":
            # Retired: splitting a Shorts line into rotating sub-shots. One bound clip, ping-pong.
            n_sub = 1
            sub_d = beat_dur / n_sub
            for k in range(n_sub):
                char_key = "meow" if b["speaker"] == "cat" else "woof"
                if char_key == "meow":
                    clip_p, safe_max, _ = select_mixed_30fps_clip("meow", b["tts"], shot_index=vt_idx_cat, explicit=b.get("emotion"), repo_root=REPO)
                    vt_idx_cat += 1
                    fb = REPO / "assets/vtuber_v3/meow_v3_talk_excited.mp4"
                else:
                    clip_p, safe_max, _ = select_mixed_30fps_clip("woof", b["tts"], shot_index=vt_idx_dog, explicit=b.get("emotion"), repo_root=REPO)
                    vt_idx_dog += 1
                    fb = REPO / "assets/vtuber_v3/woof_v3_talk_confident.mp4"
                if b["speaker"] == "cat":
                    v3_pool = [REPO / "assets/vtuber_v3/meow_v3_talk_shocked_roast.mp4",
                               REPO / "assets/vtuber_v3/meow_v3_talk_excited.mp4",
                               REPO / "assets/vtuber_v3/meow_v3_talk_serious_warning.mp4",
                               REPO / "assets/vtuber_v3/meow_v3_talk_warm_cta.mp4"]
                    if b.get("emotion") == "serious_warning":
                        v3_pool = [v3_pool[2], v3_pool[1], v3_pool[0], v3_pool[3]]
                    # Retired modulo round-robin across emotions; keep the semantically selected clip.
                    clip_p = clip_p
                    safe_max = forward_safe_max_dur(clip_p)
                lim_clip = min(safe_max, probe_duration(clip_p) - 0.25)
                # Duration never swaps the bound clip; long lines ping-pong the same clip.
                shots.append({
                    "id": f"sh{idx:02d}_{k}_vt",
                    "kind": "vtuber",
                    "clip": clip_p,
                    "top_tag": vis.get("top_tag", "名人訪談 · 喵解讀 EP03"),
                    "start": cur_t,
                    "end": cur_t + sub_d,
                    "dur": sub_d + E.XFADE_DUR,
                    "xfade": "fade",
                })
                cur_t += sub_d
        else:
            shots.append({
                "id": f"sh{idx:02d}_html",
                "kind": "html",
                "scene": "v9_shorts_card",
                "params": vis["params"],
                "start": cur_t,
                "end": cur_t + beat_dur,
                "dur": beat_dur + E.XFADE_DUR,
                "xfade": "fade",
            })
            cur_t += beat_dur
        cur_t += 0.12

    total_dur = cur_t
    html_manifest = []
    for sh in shots:
        if sh["kind"] == "html":
            out_p = CLIPS_SHORTS / f"{sh['id']}.mp4"
            html_manifest.append({
                "id": sh["id"],
                "scene": sh["scene"],
                "start": round(sh["start"], 4),
                "dur": round(sh["dur"], 4),
                "params": sh["params"],
                "out": str(out_p),
            })

    print(f"[SHORTS] Rendering {len(html_manifest)} 9:16 HTML5 Canvas scenes...", flush=True)
    E.render_html_scenes_parallel(
        html_manifest, {"total_dur": round(total_dur, 3), "chapters": []},
        scenes_html, WORK_DIR, workers=3, width=1080, height=1920,
    )

    for sh in shots:
        if sh["kind"] == "vtuber":
            render_vertical_shorts_clip(
                sh["clip"], CLIPS_SHORTS / f"{sh['id']}.mp4",
                sh["dur"], sh["top_tag"], OVERLAYS_SHORTS, is_broll=False,
            )

    stitched_mp4 = WORK_DIR / "shorts_video_xfade.mp4"
    clip_tuples = [(CLIPS_SHORTS / f"{sh['id']}.mp4", sh["start"], sh.get("xfade", "fade")) for sh in shots]
    E.stitch_chunk_xfade(clip_tuples, stitched_mp4, total_dur)

    # Audio mix
    n_samples = int(round(total_dur * E.SR))
    voice_bus = np.zeros(n_samples, dtype=np.float32)
    for bid, (ts, _) in placements.items():
        arr = E.load_audio_mono(tts_map[bid][0])
        i0 = int(round(ts * E.SR))
        i1 = min(n_samples, i0 + len(arr))
        if i1 > i0:
            voice_bus[i0:i1] += arr[: i1 - i0] * 1.18
    sfx_bus = np.zeros(n_samples, dtype=np.float32)
    for ts, kind in sfx_events:
        arr = E.synth_sfx(kind)
        i0 = int(round(ts * E.SR))
        i1 = min(n_samples, i0 + len(arr))
        if i1 > i0:
            sfx_bus[i0:i1] += arr[: i1 - i0] * 0.28
    bgm = synth_warm_editorial_bgm(total_dur) * 0.35
    raw_wav = WORK_DIR / "shorts_master_raw.wav"
    norm_wav = WORK_DIR / "shorts_master_norm.wav"
    write_wav_mono(raw_wav, voice_bus + sfx_bus + bgm)
    loudnorm_two_pass(raw_wav, norm_wav, target_lufs=-15.0)

    # ASS subtitles (kept cleanly in bottom band y~1520-1680, >340px below v9_shorts_card bars y<=1160!)
    cues = build_shorts_verbatim_cues(sbeats, placements, TTS_SHORTS, max_units=10.5)
    # videoReview fixes: natural break "Strategy 官方帳本顯示" / "截至 2026 年 12 月 21 日";
    # MarginV 430 safe zone; no burned subtitles on the final end-card.
    fixed_cues: list[tuple[float, float, str]] = []
    ci = 0
    while ci < len(cues):
        a, b_, txt = cues[ci]
        if txt == "Strategy" and ci + 1 < len(cues) and cues[ci + 1][2].startswith("官方帳本顯示"):
            fixed_cues.append((a, cues[ci + 1][1], "Strategy 官方帳本顯示"))
            if ci + 2 < len(cues) and cues[ci + 2][2].startswith("2026 年 12 月 21 日"):
                fixed_cues.append((cues[ci + 2][0], cues[ci + 2][1], "截至 " + cues[ci + 2][2]))
                ci += 3
            else:
                ci += 2
            continue
        if txt == "截至" and ci + 1 < len(cues):
            fixed_cues.append((a, cues[ci + 1][1], "截至 " + cues[ci + 1][2]))
            ci += 2
            continue
        fixed_cues.append((a, b_, txt))
        ci += 1
    endcard_start = placements[sbeats[-1]["id"]][0]
    cues = [(a, min(b_, endcard_start), t) for a, b_, t in fixed_cues if a < endcard_start - 0.05]
    print(f"[SHORTS] end-card starts at {endcard_start:.2f}s; subtitles hidden from there", flush=True)
    ass_path = WORK_DIR / "shorts_subtitles.ass"
    write_ass_file(cues, ass_path, 1080, 1920, font_size=72, margin_v=430, box=True)

    shorts_mp4 = OUT_DIR / "interview_ep03_saylor_v9_shorts.mp4"
    ass_esc = str(ass_path).replace(":", "\\:")
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(stitched_mp4), "-i", str(norm_wav),
        "-vf", f"ass='{ass_esc}',setsar=1,setdar=9/16,format=yuv420p",
        "-map", "0:v:0", "-map", "1:a:0",
        "-r", str(E.FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(E.SR), "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(shorts_mp4),
    ])

    return {
        "shorts_mp4": str(shorts_mp4),
        "duration_s": round(probe_duration(shorts_mp4), 2),
        "lufs": round(probe_lufs(shorts_mp4), 2),
        "size_mb": round(shorts_mp4.stat().st_size / 1e6, 1),
        "ass_path": str(ass_path),
    }


# ==================== QA REEL & CONTACT SHEETS ====================
def build_qa_artifacts(main_info: dict[str, Any], shorts_info: dict[str, Any]) -> dict[str, str]:
    main_mp4 = Path(main_info["crf20_mp4"])
    shorts_mp4 = Path(shorts_info["shorts_mp4"])
    dur = main_info["duration_s"]
    laomo_t = main_info["laomo_start"]

    # 1. QA Main Reel (~105s, 5 exact segments)
    intro_s = main_info["intro_start"]
    segs = [
        ("seg1_cold_open", 0.0, 20.0),
        ("seg2_fixed_intro", max(0.0, intro_s - 1.5), 9.0),
        ("seg3_mid_a", dur * 0.30, 15.0),
        ("seg4_mid_b", dur * 0.58, 15.0),
        ("seg5_laomo", max(0.0, laomo_t - 0.5), 20.0),
        ("seg6_end_outro", max(0.0, dur - 20.0), 20.0),
    ]
    seg_files = []
    for name, ss, dd in segs:
        p = QA_DIR / f"{name}.mp4"
        run_cmd([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{ss:.2f}", "-i", str(main_mp4), "-t", f"{dd:.2f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(E.SR), "-ac", "2",
            "-pix_fmt", "yuv420p", str(p),
        ])
        seg_files.append(p)

    qa_list = QA_DIR / "qa_concat.txt"
    qa_list.write_text("\n".join(f"file '{p}'" for p in seg_files) + "\n", encoding="utf-8")
    qa_reel = QA_DIR / "qa_main_reel.mp4"
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(qa_list), "-c", "copy", "-movflags", "+faststart", str(qa_reel),
    ])

    # 2. Key single QA frames (intro, outro, shorts end)
    intro_jpg = QA_DIR / "qa_intro_frame.jpg"
    outro_jpg = QA_DIR / "qa_outro_frame.jpg"
    shorts_end_jpg = QA_DIR / "qa_shorts_end.jpg"

    run_cmd(["ffmpeg", "-y", "-v", "error", "-ss", f"{main_info['intro_start'] + 2.5:.2f}", "-i", str(main_mp4), "-frames:v", "1", "-q:v", "2", str(intro_jpg)])
    run_cmd(["ffmpeg", "-y", "-v", "error", "-ss", f"{main_info['outro_start'] + 4.0:.2f}", "-i", str(main_mp4), "-frames:v", "1", "-q:v", "2", str(outro_jpg)])
    run_cmd(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(1.0, shorts_info['duration_s'] - 2.5):.2f}", "-i", str(shorts_mp4), "-frames:v", "1", "-q:v", "2", str(shorts_end_jpg)])

    # 3. Contact sheets (12-frame main 4x3, 6-frame shorts 3x2)
    contact_main = QA_DIR / "contact_main.jpg"
    contact_shorts = QA_DIR / "contact_shorts.jpg"
    main_fps_step = 12.0 / max(60.0, dur)
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(main_mp4),
        "-vf", f"fps={main_fps_step:.6f},scale=480:270,tile=4x3",
        "-frames:v", "1", "-q:v", "3", str(contact_main),
    ])
    sh_fps_step = 6.0 / max(10.0, shorts_info["duration_s"])
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(shorts_mp4),
        "-vf", f"fps={sh_fps_step:.6f},scale=360:640,tile=3x2",
        "-frames:v", "1", "-q:v", "3", str(contact_shorts),
    ])

    return {
        "qa_main_reel": str(qa_reel),
        "qa_main_reel_dur": f"{probe_duration(qa_reel):.2f}s",
        "contact_main": str(contact_main),
        "qa_intro_frame": str(intro_jpg),
        "qa_outro_frame": str(outro_jpg),
        "contact_shorts": str(contact_shorts),
        "qa_shorts_end": str(shorts_end_jpg),
    }


def fmt_mmss(sec: float) -> str:
    m = int(sec // 60)
    s = int(round(sec % 60))
    if s == 60:
        m += 1
        s = 0
    return f"{m:02d}:{s:02d}"


def write_metadata(script: dict[str, Any], main_info: dict[str, Any], shorts_info: dict[str, Any]) -> Path:
    ch_lines = []
    for ch in script["chapters"]:
        t = main_info["chapter_starts"].get(ch["id"], 0.0)
        ch_lines.append(f"{fmt_mmss(t)} {ch['title']}")
    chapters_block = "\n".join(ch_lines)

    main_desc = f"""塞勒說「你不要賣你的比特幣」，可是 2026 年，他的公司 Strategy 真的賣了比特幣？
今天《名人訪談 · 喵解讀 EP03》，以太喵 × 比特汪帶你深度解讀麥可・塞勒（Michael Saylor）的重磅長篇訪談：他為什麼敢把一家上市公司變成「比特幣金庫」？

我們把【塞勒在訪談中的主張】與【2026 年真實市場的風險與批評】清楚分開：
✅ Lex Fridman 長篇訪談：塞勒怎麼把錢說成「貨幣能量」，把比特幣說成「數位財產」？
✅ 2020 年 8 月首次買進 21,454 顆 BTC，現金為什麼被他形容成「正在融化的冰塊」？
✅ 塞勒 2026 年 9 月的說法：Bitcoin is Digital Capital、MSTR is Digital Equity、STRC is Digital Credit
✅ 2024 年 BTC Prague「21 條比特幣鐵律」：每個人都用應得的價格買到比特幣、你不要賣你的比特幣
✅ 2026 現實帳本：截至 12/21 持有 855,000 顆 BTC，平均成本 75,340 美元；6 月起賣幣支付特別股股息
✅ 塞勒在 2026 年 BTC Prague 的回應：「我從來沒說過公司不能賣比特幣」
✅ 批評者視角：mNAV、稀釋、每年約 13.4 億美元利息與股息
✅ 老莫深度分析：把「信念」和「槓桿」分開看的三個檢查點

📌 本集章節時間軸：
{chapters_block}

📚 資料來源：Lex Fridman Podcast #276 逐字稿、BTC Prague 2024〈21 Rules of Bitcoin〉、Strategy 官方比特幣帳本與投資人簡報（2026/12/6）、Strategy 2026/9/29〈How Strategy Engineers Digital Credit〉、Bitcoin.com 與 Quartz 2026 年報導、CoinDesk 2026/6/27 報導、《時代》雜誌 2021 年專訪。

━━━━━━━━━━━━━━━━━━━━━━
🔥 幣圈報報專屬安全開戶連結（支援繁體中文）
👉 台灣合法合規台幣入金首選｜MAX 交易所（推薦碼 31497255）：
https://max.maicoin.com/signup?r=31497255
👉 全球頂級流動性交易所｜OKX 歐易（推薦碼 56XJG5YH）：
https://www.okx.com/join/56XJG5YH
━━━━━━━━━━━━━━━━━━━━━━

⚠️ 免責聲明：本頻道所有內容皆為名人訪談整理、公開資料研究與金融科普分享，不構成任何投資建議。加密貨幣與相關股票波動劇烈，投資前請務必獨立思考並評估自身風險承受能力。

#名人訪談 #喵解讀 #MichaelSaylor #塞勒 #Strategy #MSTR #比特幣 #比特幣金庫 #幣圈報報 #以太喵 #比特汪 #老莫分析"""

    shorts_desc = """塞勒說「你不要賣你的比特幣」，可是 2026 年，他的公司 Strategy 真的賣了！
Strategy 官方帳本：截至 2026/12/21 持有 855,000 顆 BTC，平均成本 75,340 美元。
👉 點擊下方關聯影片，收看完整《名人訪談 · 喵解讀 EP03》：數位資本、21 條鐵律與華爾街槓桿風險！

🔥 台灣合法台幣入金首選 MAX（推薦碼 31497255）：https://max.maicoin.com/signup?r=31497255
🔥 全球頂級交易所 OKX（推薦碼 56XJG5YH）：https://www.okx.com/join/56XJG5YH

⚠️ 本內容僅為公開資料整理與科普分享，不構成投資建議。

#Shorts #MichaelSaylor #塞勒 #Strategy #MSTR #比特幣 #名人訪談 #幣圈報報"""

    meta = {
        "episode_id": script["episode_id"],
        "playlist": "名人訪談 · 喵解讀",
        "visibility": "unlisted",
        "main": {
            "title": script["title"],
            "description": main_desc,
            "tags": [
                "名人訪談", "喵解讀", "Michael Saylor", "麥可塞勒", "塞勒", "Strategy", "MSTR",
                "MicroStrategy", "比特幣", "Bitcoin", "比特幣金庫", "數位資本", "Digital Capital",
                "STRC", "特別股", "可轉債", "21 Rules of Bitcoin", "mNAV", "幣圈報報",
                "以太喵", "比特汪", "老莫分析",
            ],
            "file_master": main_info["master_mp4"],
            "file_upload": main_info["crf20_mp4"],
            "thumbnail": str(OUT_DIR / "interview_ep03_saylor_v9_thumbnail.jpg"),
            "duration_s": main_info["duration_s"],
            "lufs": main_info["lufs"],
        },
        "shorts": {
            "title": script["shorts_title"],
            "description": shorts_desc,
            "tags": ["Shorts", "Michael Saylor", "塞勒", "Strategy", "MSTR", "比特幣", "名人訪談", "喵解讀", "幣圈報報"],
            "file": shorts_info["shorts_mp4"],
            "duration_s": shorts_info["duration_s"],
            "lufs": shorts_info["lufs"],
        },
    }
    meta_p = OUT_DIR / "interview_ep03_saylor_v9_metadata.json"
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta_p


def main() -> None:
    t0 = time.time()
    script = json.loads(SCRIPT_PATH.read_text(encoding="utf-8"))
    scenes_html = E.build_v9_scenes_html(WORK_DIR / "scenes_v9.html")

    print("=== [1/5] Generating Edge TTS for Main (60 beats) & Shorts (5 beats) ===", flush=True)
    tts_main = asyncio.run(generate_all_tts(script["beats"], TTS_MAIN))
    tts_shorts = asyncio.run(generate_all_tts(script["shorts_beats"], TTS_SHORTS))
    main_tts_sum = sum(d for _, d in tts_main.values())
    shorts_tts_sum = sum(d for _, d in tts_shorts.values())
    print(f"Main TTS total: {main_tts_sum:.1f}s ({main_tts_sum/60:.2f} min), Shorts TTS total: {shorts_tts_sum:.1f}s", flush=True)

    print("=== [2/5] Building 1280x720 High-CTR Thumbnail ===", flush=True)
    thumb_p = build_thumbnail(OUT_DIR / "interview_ep03_saylor_v9_thumbnail.jpg")
    print(f"Thumbnail saved: {thumb_p} ({thumb_p.stat().st_size/1024:.1f} KB)", flush=True)

    print("=== [3/5] Building 9:16 Companion Traffic Shorts ===", flush=True)
    shorts_info = build_shorts_video(script, tts_shorts, scenes_html)
    print(f"Shorts ready: {json.dumps(shorts_info, ensure_ascii=False)}", flush=True)

    print("=== [4/5] Building 16:9 Main Deep Dive Episode ===", flush=True)
    main_info = build_main_video(script, tts_main, scenes_html)
    print(f"Main ready: {json.dumps(main_info, ensure_ascii=False)}", flush=True)

    print("=== [5/5] Building QA Reel, Contact Sheets & Metadata ===", flush=True)
    qa_info = build_qa_artifacts(main_info, shorts_info)
    meta_p = write_metadata(script, main_info, shorts_info)

    summary = {
        "elapsed_s": round(time.time() - t0, 1),
        "main": main_info,
        "shorts": shorts_info,
        "qa": qa_info,
        "thumbnail": str(thumb_p),
        "metadata": str(meta_p),
    }
    (OUT_DIR / "build_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n=== BUILD COMPLETE ===", flush=True)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
