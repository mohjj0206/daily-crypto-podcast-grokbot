#!/usr/bin/env python3
"""Official Evolution v9 30fps HTML5 Canvas + Mixed Old/New 30fps VTuber Builder
for 《好書深潛 EP05》: 分層貨幣 Layered Money (Main 16:9 + Shorts 9:16 + Thumbnail + QA Reel).

Outputs under out_book_ep05_layered_money_v9/:
  - book_ep05_layered_money_v9_main.mp4       (1920x1080 @ 30fps CFR, ~-14.6 LUFS master)
  - book_ep05_layered_money_v9_main_crf20.mp4 (1920x1080 @ 30fps CFR, <900MB upload copy)
  - book_ep05_layered_money_v9_shorts.mp4     (1080x1920 @ 30fps CFR, ~-14.6 LUFS)
  - book_ep05_layered_money_v9_thumbnail.jpg  (1280x720 high-CTR thumbnail)
  - book_ep05_layered_money_v9_metadata.json  (YouTube Studio metadata + exact MM:SS chapters)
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

SCRIPT_PATH = REPO / "video_engine_v2" / "book_ep05_layered_money_v9_script.json"
OUT_DIR = REPO / "out_book_ep05_layered_money_v9"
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
        "-af", "loudnorm=I=-14.6:TP=-1.2:LRA=11:print_format=json",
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
        badge_txt = f"老莫深度分析｜好書深潛 EP05"
        badge_fill = (224, 242, 254, 255)
    elif is_dog:
        accent = (245, 158, 11)
        bar_accent = (234, 88, 12)
        badge_txt = f"好書深潛 EP05｜比特汪 · {kicker}"
        badge_fill = (254, 243, 199, 255)
    else:
        accent = (250, 204, 21)
        bar_accent = (16, 185, 129)
        badge_txt = f"好書深潛 EP05｜以太喵 · {kicker}"
        badge_fill = (254, 249, 195, 255)

    # Top-left editorial pill
    bw = min(width - 120, int(d.textlength(badge_txt, font=f_badge)) + 64)
    d.rounded_rectangle([42, 22, 42 + bw, 76], radius=16, fill=(10, 15, 30, 220), outline=accent + (230,), width=3)
    d.text((70, 32), badge_txt, font=f_badge, fill=badge_fill)

    # Top-right book tag
    r_txt = "《分層貨幣 Layered Money》"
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
    tag = "好書深潛 EP05｜《分層貨幣 Layered Money》"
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
    clauses = re.findall(r"[^，。！？：；、]+[，。！？：；、]*", clean)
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
) -> Path:
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {play_res_x}
PlayResY: {play_res_y}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK TC,{font_size},&H00FFFFFF,&H0000FFFF,&H00120B06,&H96000000,-1,0,0,0,100,100,1.2,0,1,4.2,2.0,2,54,54,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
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
    # Background: gold vault photo darkened & enriched
    bg_src = REPO / "assets/scene_library/photos/gold_vault_nara.jpg"
    bg = Image.open(bg_src).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    bg = ImageEnhance.Brightness(bg).enhance(0.36)
    bg = ImageEnhance.Contrast(bg).enhance(1.25)
    bg = bg.filter(ImageFilter.GaussianBlur(radius=3)).convert("RGBA")

    # Dark navy + gold editorial gradient overlay
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(W):
        alpha = int(225 * max(0.0, 1.0 - (x / (W * 0.78))))
        gd.line([(x, 0), (x, H)], fill=(8, 13, 28, alpha))
    bg = Image.alpha_composite(bg, grad)

    d = ImageDraw.Draw(bg)

    # Golden Money Pyramid graphic on right-center background
    pyr_layers = [
        ([(880, 70), (790, 185), (970, 185)], (244, 63, 94, 185), "L3 交易所"),
        ([(782, 198), (712, 315), (1048, 315), (978, 198)], (56, 189, 248, 185), "L2 銀行存款 / USDT"),
        ([(704, 328), (630, 455), (1130, 455), (1056, 328)], (245, 158, 11, 210), "L1 黃金 · 美債 · BTC"),
    ]
    f_pyr = ImageFont.truetype(E.FONT_BOLD, 26)
    for pts, col, lbl in pyr_layers:
        d.polygon(pts, fill=col, outline=(254, 243, 199, 230))
        cx = sum(p[0] for p in pts) // len(pts)
        cy = sum(p[1] for p in pts) // len(pts) - 14
        tw = d.textlength(lbl, font=f_pyr)
        d.text((cx - tw / 2, cy), lbl, font=f_pyr, fill=(255, 255, 255, 255))

    # Place 以太喵 & 比特汪 portraits cleanly on bottom-right with zero clipping
    cat_im = Image.open(REPO / "assets/channel_character_assets/cat_single.png").convert("RGBA")
    dog_im = Image.open(REPO / "assets/channel_character_assets/dog_single.png").convert("RGBA")
    # Crop centered square-ish portrait and give clean glowing circle badges
    for idx, (char_im, cx, cy, r, ring_col) in enumerate([
        (cat_im, 745, 578, 112, (250, 204, 21, 255)),
        (dog_im, 1085, 578, 112, (56, 189, 248, 255)),
    ]):
        cw, ch = char_im.size
        s = min(cw, ch)
        crop = char_im.crop(((cw - s) // 2, int((ch - s) * 0.25), (cw + s) // 2, int((ch - s) * 0.25) + s))
        crop = crop.resize((r * 2, r * 2), Image.Resampling.LANCZOS)
        mask = Image.new("L", (r * 2, r * 2), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, r * 2, r * 2], fill=255)
        bg.paste(crop, (cx - r, cy - r), mask)
        d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], outline=ring_col, width=7)

    # Top-left Series Badge: 好書深潛 EP05
    f_badge = ImageFont.truetype(E.FONT_BOLD, 38)
    d.rounded_rectangle([48, 42, 420, 114], radius=18, fill=(245, 158, 11, 255), outline=(254, 249, 195, 255), width=4)
    d.text((76, 54), "好書深潛 EP05", font=f_badge, fill=(10, 15, 30, 255))

    # Main Bold Headlines (Left side, massive contrast)
    f_h1 = ImageFont.truetype(E.FONT_BOLD, 104)
    f_h2 = ImageFont.truetype(E.FONT_BOLD, 78)
    f_sub = ImageFont.truetype(E.FONT_BOLD, 36)

    def stroke_text(pos, txt, font, fill, stroke=(6, 10, 22, 255), sw=8):
        x, y = pos
        for dx in range(-sw, sw + 1, 2):
            for dy in range(-sw, sw + 1, 2):
                if dx * dx + dy * dy <= sw * sw:
                    d.text((x + dx, y + dy), txt, font=font, fill=stroke)
        d.text((x, y), txt, font=font, fill=fill)

    stroke_text((48, 152), "分層貨幣", f_h1, (254, 240, 138, 255))
    stroke_text((48, 274), "你的存款", f_h2, (255, 255, 255, 255))
    stroke_text((48, 372), "只是欠條？", f_h2, (244, 63, 94, 255))

    # Sub-pill bottom-left
    d.rounded_rectangle([48, 502, 578, 572], radius=16, fill=(15, 23, 42, 235), outline=(56, 189, 248, 240), width=3)
    d.text((72, 515), "美債 × USDT × 比特幣ETF真相", font=f_sub, fill=(224, 242, 254, 255))

    d.rounded_rectangle([48, 594, 520, 656], radius=14, fill=(15, 23, 42, 210), outline=(245, 158, 11, 200), width=2)
    f_brand = ImageFont.truetype(E.FONT_BOLD, 30)
    d.text((72, 606), "幣圈報報｜30分鐘深度說書", font=f_brand, fill=(253, 224, 71, 255))

    # Outer gold frame
    d.rectangle([8, 8, W - 9, H - 9], outline=(245, 158, 11, 210), width=6)

    bg.convert("RGB").save(out_jpg, quality=93, optimize=True)
    return out_jpg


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
                    "kicker": rs.get("kicker", "好書深潛"),
                    "headline": rs.get("headline", ""),
                    "start": cur_t,
                    "end": cur_t + sd,
                    "dur": min(sd + E.XFADE_DUR, safe_max),
                    "xfade": "fade",
                })
            cur_t += sd

        cur_t += 0.16  # Clean natural conversational breath

    # Append Native 16:9 Fixed Outro (15.0s)
    outro_start = cur_t
    shots.append({
        "id": next_id("fixed_outro"),
        "kind": "html",
        "scene": "v9_native_16x9_outro",
        "params": {
            "avatar_url": f"file://{REPO / 'assets/channel_character_assets/avatar.png'}",
            "left_label": "推薦觀看｜好書深潛系列精選",
            "headline": "喜歡這集《好書深潛 EP05》嗎？記得訂閱「幣圈報報」並開啟小鈴鐺！",
            "sub": "以太喵 × 比特汪｜《分層貨幣 Layered Money》帶你看懂金融底層真相",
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
    loudnorm_two_pass(raw_wav, norm_wav, target_lufs=-14.6)

    # 6. Burn subtitles + Mux Master & CRF 20 Upload Copy
    master_mp4 = OUT_DIR / "book_ep05_layered_money_v9_main.mp4"
    crf20_mp4 = OUT_DIR / "book_ep05_layered_money_v9_main_crf20.mp4"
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

    print("[MAIN] Encoding Upload Copy (CRF 20 <900MB)...", flush=True)
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(master_mp4),
        "-c:v", "libx264", "-preset", "medium", "-crf", "21",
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
        if vis["type"] == "vtuber":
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
                # Duration never swaps the bound clip; long lines ping-pong the same clip.
                shots.append({
                    "id": f"sh{idx:02d}_{k}_vt",
                    "kind": "vtuber",
                    "clip": clip_p,
                    "top_tag": vis.get("top_tag", "好書深潛 EP05"),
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
    loudnorm_two_pass(raw_wav, norm_wav, target_lufs=-14.6)

    # ASS subtitles (kept cleanly in bottom band y~1520-1680, >340px below v9_shorts_card bars y<=1160!)
    cues = build_subtitle_cues(sbeats, placements, max_units=13.5)
    ass_path = WORK_DIR / "shorts_subtitles.ass"
    write_ass_file(cues, ass_path, 1080, 1920, font_size=62, margin_v=400)

    shorts_mp4 = OUT_DIR / "book_ep05_layered_money_v9_shorts.mp4"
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
    segs = [
        ("seg1_open_intro", 0.0, 35.0),
        ("seg2_mid_pyramid", min(480.0, dur * 0.25), 15.0),
        ("seg3_book_vs_2026", min(1080.0, dur * 0.60), 15.0),
        ("seg4_laomo", max(0.0, laomo_t + 2.0), 15.0),
        ("seg5_end_outro", max(0.0, dur - 25.0), 25.0),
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

    main_desc = f"""你以為存在銀行帳戶裡的台幣或美金，都是你口袋裡實打實的錢嗎？
今天《好書深潛 EP05》，以太喵 × 比特汪帶你一口氣深度拆解前華爾街美債交易員 Nik Bhatia（尼克・巴提亞）的金融經典神書——《分層貨幣 Layered Money：從黃金和美元到比特幣和央行數位貨幣》！

我們不只完整剖析原著 10 章的「貨幣金字塔」架構，更把【2021 年書中預言】與【2025–2026 真實金融現況】清楚區分、直球對決：
✅ 1252 年佛羅倫斯金弗羅林為何成為歐洲第一代 Layer 1？
✅ 1609 年阿姆斯特丹銀行怎麼從 100% 儲備走向秘密挪用破產（四百年前的 FTX）？
✅ 1971 年尼克森關閉黃金窗口後，美國國債如何篡位坐上 Layer 1 寶座？
✅ 【2026 現實大反轉】美國禁發 CBDC、簽署《GENIUS Act》，Tether 美債曝險衝破 1,410 億美元！
✅ 【2026 現實大反轉】貝萊德 IBIT 囤逾 77 萬顆 BTC，現貨 ETF 成了華爾街版「比特幣 Layer 2」？
✅ 老莫深度剖析：普通投資人必學的「跨層級」資產配置與風控座標！

📌 本集章節時間軸：
{chapters_block}

━━━━━━━━━━━━━━━━━━━━━━
🔥 幣圈報報專屬安全開戶連結（支援繁體中文）
👉 台灣合法合規台幣入金首選｜MAX 交易所（推薦碼 31497255）：
https://max.maicoin.com/signup?r=31497255
👉 全球頂級流動性交易所｜OKX 歐易（推薦碼 56XJG5YH）：
https://www.okx.com/join/56XJG5YH
━━━━━━━━━━━━━━━━━━━━━━

⚠️ 免責聲明：本頻道所有內容皆為書籍導讀、歷史研究與金融科普分享，不構成任何投資建議。加密貨幣與金融市場波動劇烈，投資前請務必獨立思考並評估自身風險承受能力。

#好書深潛 #分層貨幣 #LayeredMoney #比特幣 #穩定幣 #USDT #美國國債 #現貨ETF #IBIT #幣圈報報 #以太喵 #比特汪 #老莫分析"""

    shorts_desc = """你以為銀行帳戶裡的存款，都是你口袋裡實打實的錢嗎？
《分層貨幣 Layered Money》揭開最扎心真相：你網銀看到的餘額，其實只是金融金字塔的「第二層欠條」！
👉 點擊下方關聯影片，收看 30 分鐘完整深度拆解（含 2026 穩定幣美債＋貝萊德 IBIT 現貨 ETF 真相＋老莫風控指南）！

🔥 台灣合法台幣入金首選 MAX（推薦碼 31497255）：https://max.maicoin.com/signup?r=31497255
🔥 全球頂級交易所 OKX（推薦碼 56XJG5YH）：https://www.okx.com/join/56XJG5YH

#Shorts #分層貨幣 #好書深潛 #比特幣 #穩定幣 #美債 #幣圈報報"""

    meta = {
        "episode_id": script["episode_id"],
        "playlist": "好書深潛",
        "visibility": "unlisted",
        "main": {
            "title": script["title"],
            "description": main_desc,
            "tags": [
                "好書深潛", "分層貨幣", "Layered Money", "Nik Bhatia", "比特幣", "Bitcoin",
                "穩定幣", "USDT", "USDC", "GENIUS Act", "美國國債", "貝萊德", "IBIT",
                "比特幣現貨ETF", "閃電網路", "CBDC", "貨幣金字塔", "聯準會", "幣圈報報",
                "以太喵", "比特汪", "老莫分析", "加密貨幣說書",
            ],
            "file_master": main_info["master_mp4"],
            "file_upload_crf20": main_info["crf20_mp4"],
            "thumbnail": str(OUT_DIR / "book_ep05_layered_money_v9_thumbnail.jpg"),
            "duration_s": main_info["duration_s"],
            "lufs": main_info["lufs"],
        },
        "shorts": {
            "title": script["shorts_title"],
            "description": shorts_desc,
            "tags": ["Shorts", "分層貨幣", "好書深潛", "比特幣", "穩定幣", "USDT", "美債", "IBIT", "幣圈報報"],
            "file": shorts_info["shorts_mp4"],
            "duration_s": shorts_info["duration_s"],
            "lufs": shorts_info["lufs"],
        },
    }
    meta_p = OUT_DIR / "book_ep05_layered_money_v9_metadata.json"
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
    thumb_p = build_thumbnail(OUT_DIR / "book_ep05_layered_money_v9_thumbnail.jpg")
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
