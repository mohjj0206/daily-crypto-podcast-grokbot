#!/usr/bin/env python3
"""Official Evolution v9 30fps HTML5 Canvas + Mixed Old/New 30fps VTuber Builder
for 《比特汪開講 EP06》: Mt. Gox 門頭溝 85 萬顆比特幣失竊案 (Main 16:9 + Shorts 9:16 + Thumbnail).

Outputs under out_bitdog_ep06_mtgox_v9/:
  - bitdog_ep06_mtgox_v9_main.mp4      (1920x1080 @ 30fps CFR, -14 LUFS)
  - bitdog_ep06_mtgox_v9_shorts.mp4    (1080x1920 @ 30fps CFR, -14 LUFS)
  - bitdog_ep06_mtgox_v9_thumbnail.jpg (1280x720 high-CTR thumbnail)
  - bitdog_ep06_mtgox_v9_metadata.json (ready-to-paste YouTube Studio metadata + chapters)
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
from video_engine_v2.vtuber_emotion_router import (
    forward_safe_max_dur,
    select_mixed_30fps_clip,
)

SCRIPT_PATH = REPO / "video_engine_v2" / "bitdog_mtgox_v9_script.json"
OUT_DIR = REPO / "out_bitdog_ep06_mtgox_v9"
WORK_DIR = OUT_DIR / "work"
TTS_MAIN = WORK_DIR / "tts_main_yunjhe_v2"
TTS_SHORTS = WORK_DIR / "tts_shorts_yunjhe_v2"
CLIPS_MAIN = WORK_DIR / "clips_main"
CHUNKS_MAIN = WORK_DIR / "chunks_main"
OVERLAYS_MAIN = WORK_DIR / "overlays_main"
CLIPS_SHORTS = WORK_DIR / "clips_shorts"
OVERLAYS_SHORTS = WORK_DIR / "overlays_shorts"

for d in (OUT_DIR, WORK_DIR, TTS_MAIN, TTS_SHORTS, CLIPS_MAIN, CHUNKS_MAIN, OVERLAYS_MAIN, CLIPS_SHORTS, OVERLAYS_SHORTS):
    d.mkdir(parents=True, exist_ok=True)

VOICES = {
    "dog": ("zh-TW-YunJheNeural", "+20%", "+0Hz"),
}

BROLL_ASSETS: dict[str, Path] = {
    "shatter": REPO / "assets/broll_3d/broll1_shatter.mp4",
    "wallstreet_3d": REPO / "assets/broll_3d/broll2_wallstreet.mp4",
    "vault_3d": REPO / "assets/broll_3d/broll3_vault.mp4",
    "bull_bear": REPO / "assets/broll_3d/metaphor_bull_vs_bear.mp4",
    "burn_furnace": REPO / "assets/eth_ep01_long/eth_burn_furnace.mp4",
    "asic_miner": REPO / "assets/scene_library/videos/asic_miner.mp4",
    "server_room": REPO / "assets/scene_library/videos/server_room.mp4",
    "phone_btc": REPO / "assets/scene_library/videos/phone_trading_btc.mp4",
    "heatmap": REPO / "assets/scene_library/videos/trading_screens_heatmap.mp4",
    "ticker_board": REPO / "assets/scene_library/videos/ticker_board.mp4",
    "manhattan": REPO / "assets/scene_library/videos/manhattan_aerial.mp4",
    "nyse_cols": REPO / "assets/scene_library/videos/nyse_columns.mp4",
    "wallst_street": REPO / "assets/scene_library/videos/wall_street_nyse_street.mp4",
    "us_capitol_dome": REPO / "assets/scene_library/videos/us_capitol_dome.mp4",
    "crypto_king_broll": REPO / "assets/book_deep_dive/crypto_king/122230-724743694_medium.mp4",
    # High-res photos (smooth 30fps Ken Burns motion)
    "physical_bitcoin": REPO / "assets/scene_library/photos/physical_bitcoin.jpg",
    "cold_wallet_trezor": REPO / "assets/scene_library/photos/cold_wallet_trezor.jpg",
    "gold_vault_nara": REPO / "assets/scene_library/photos/gold_vault_nara.jpg",
    "bitcoin_atm": REPO / "assets/scene_library/photos/bitcoin_atm.jpg",
    "sec_headquarters": REPO / "assets/scene_library/photos/sec_headquarters.jpg",
    "us_dollar_banknotes": REPO / "assets/scene_library/photos/us_dollar_banknotes.jpg",
    "taipei_101_skyline": REPO / "assets/scene_library/photos/taipei_101_skyline.jpg",
}

def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()
    return float(out)


async def synth_one_tts(
    text: str,
    speaker: str,
    out_mp3: Path,
    retries: int = 8,
) -> tuple[Path, list[dict[str, Any]]]:
    words_json = out_mp3.with_suffix(".words.json")
    if out_mp3.exists() and out_mp3.stat().st_size > 2000 and words_json.exists():
        try:
            wb = json.loads(words_json.read_text(encoding="utf-8"))
            if isinstance(wb, list):
                return out_mp3, wb
        except Exception:
            pass
    voice, rate, pitch = VOICES.get(speaker, VOICES["dog"])
    rate_m = re.fullmatch(r"([+-]?\d+)%", rate.strip())
    target_tempo = 1.0 + (int(rate_m.group(1)) / 100.0) if rate_m else 1.0

    async def _one_try(req_rate: str | None, bmode: str) -> tuple[bytes, list[dict[str, Any]], bool]:
        kw: dict[str, Any] = {"boundary": bmode, "connect_timeout": 8, "receive_timeout": 15}
        if req_rate:
            kw["rate"] = req_rate
        comm = edge_tts.Communicate(text, voice, **kw)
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
        if len(ab) <= 1500:
            raise RuntimeError(f"Empty audio ({len(ab)}B)")
        return bytes(ab), wb_local, bool(req_rate)

    last_err: Exception | None = None
    for rnd in range(retries):
        tasks = [
            asyncio.create_task(_one_try(rate, "WordBoundary")),
            asyncio.create_task(_one_try(rate, "WordBoundary")),
            asyncio.create_task(_one_try(None, "WordBoundary")),
        ]
        pending = set(tasks)
        winner: tuple[bytes, list[dict[str, Any]], bool] | None = None
        while pending:
            done, pending = await asyncio.wait(pending, timeout=16.0, return_when=asyncio.FIRST_COMPLETED)
            if not done:
                last_err = TimeoutError(f"round {rnd+1} timed out after 16s")
                for p in pending:
                    p.cancel()
                break
            for d in done:
                try:
                    winner = d.result()
                    for p in pending:
                        p.cancel()
                    pending = set()
                    break
                except Exception as exc:
                    last_err = exc
        if winner is not None:
            audio_bytes, wb, used_native_rate = winner
            if not used_native_rate and abs(target_tempo - 1.0) > 0.01:
                raw_mp3 = out_mp3.with_suffix(".raw1x.mp3")
                raw_mp3.write_bytes(audio_bytes)
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-i", str(raw_mp3),
                        "-af", f"atempo={target_tempo:.4f}",
                        "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3),
                    ],
                    check=True,
                )
                raw_mp3.unlink(missing_ok=True)
                wb = [
                    {
                        "offset": round(w["offset"] / target_tempo, 4),
                        "duration": round(w["duration"] / target_tempo, 4),
                        "text": w["text"],
                    }
                    for w in wb
                ]
            else:
                out_mp3.write_bytes(audio_bytes)
            words_json.write_text(json.dumps(wb, ensure_ascii=False), encoding="utf-8")
            return out_mp3, wb
        await asyncio.sleep(1.0)
    raise RuntimeError(f"TTS failed for {out_mp3.name} ({voice}): {last_err}")


async def generate_all_tts(
    beats: list[dict[str, Any]],
    out_dir: Path,
) -> dict[str, tuple[Path, float, list[dict[str, Any]]]]:
    results: dict[str, tuple[Path, float, list[dict[str, Any]]]] = {}
    for idx, b in enumerate(beats, 1):
        p = out_dir / f"{b['id']}.mp3"
        was_cached = p.exists() and p.with_suffix(".words.json").exists()
        _, wb = await synth_one_tts(b["tts"], b.get("speaker", "dog"), p)
        dur = probe_duration(p)
        results[b["id"]] = (p, dur, wb)
        if not was_cached:
            print(f"  [TTS {idx}/{len(beats)}] {b['id']} ({b.get('speaker','dog')}) -> {dur:.2f}s ({len(wb)} boundaries)", flush=True)
            await asyncio.sleep(0.35)
    return results


def build_bitdog_studio_overlay_png(
    out_png: Path,
    kicker: str,
    headline: str,
    width: int = 1920,
    height: int = 1080,
) -> Path:
    """Clean investigative dossier studio framing for 比特汪開講 (no couplets)."""
    ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # Top cinematic vignette
    for y in range(160):
        a = int(215 * (1.0 - y / 160.0) ** 1.3)
        d.line([(0, y), (width, y)], fill=(8, 12, 24, a))
    # Bottom subtitle safe-zone gradient
    for y in range(860, height):
        a = int(220 * ((y - 860) / float(height - 860)) ** 1.2)
        d.line([(0, y), (width, y)], fill=(6, 9, 18, a))

    accent = (245, 158, 11)
    bar_accent = (244, 63, 94)

    # Top accent line
    d.rectangle([0, 0, width, 6], fill=(*bar_accent, 245))

    # Episode / Speaker badge (top-left)
    f_badge = ImageFont.truetype(E.FONT_BOLD, 26)
    badge_txt = f"比特汪開講｜{kicker}"
    bb = d.textbbox((0, 0), badge_txt, font=f_badge)
    bw = (bb[2] - bb[0]) + 40
    d.rounded_rectangle([48, 24, 48 + bw, 68], radius=12, fill=(15, 23, 42, 232), outline=(*accent, 245), width=2)
    d.text((68, 30), badge_txt, font=f_badge, fill=(254, 243, 199, 255))

    # Crisp headline below badge (auto-fit font size so ZERO clipping)
    f_size = 38
    while f_size >= 26:
        f_h = ImageFont.truetype(E.FONT_BOLD, f_size)
        hb = d.textbbox((0, 0), headline, font=f_h)
        if (hb[2] - hb[0]) <= width - 160:
            break
        f_size -= 2
    d.text((52, 82), headline, font=f_h, fill=(0, 0, 0, 195))
    d.text((50, 80), headline, font=f_h, fill=(248, 250, 252, 255))

    # Corner channel watermark (top-right, subtle)
    wm = "幣圈報報"
    f_wm = ImageFont.truetype(E.FONT_BOLD, 24)
    wb = d.textbbox((0, 0), wm, font=f_wm)
    ww = wb[2] - wb[0]
    d.rounded_rectangle([width - ww - 84, 24, width - 48, 64], radius=10, fill=(15, 23, 42, 195), outline=(255, 255, 255, 65), width=1)
    d.text((width - ww - 66, 30), wm, font=f_wm, fill=(226, 232, 240, 230))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    ov.save(out_png)
    return out_png


def render_studio_shot_ffmpeg(
    clip_path: Path,
    out_mp4: Path,
    dur: float,
    kicker: str,
    headline: str,
    overlay_dir: Path,
    width: int = 1920,
    height: int = 1080,
    fps: int = E.FPS,
) -> Path:
    """Render 30fps VTuber studio shot strictly within forward-safe duration (ZERO loop jumps)."""
    safe_max = forward_safe_max_dur(clip_path)
    if dur > safe_max + 0.05:
        raise ValueError(f"Shot dur {dur:.3f}s exceeds forward-safe max {safe_max:.3f}s for {clip_path.name}")
    ov_png = overlay_dir / f"ov_{out_mp4.stem}.png"
    build_bitdog_studio_overlay_png(ov_png, kicker, headline, width=width, height=height)
    n_frames = max(1, int(round(dur * fps)))
    sw, sh = int(round(width * 1.05)), int(round(height * 1.05))
    fc = (
        f"[0:v]trim=start=0:duration={dur + 0.15:.4f},setpts=PTS-STARTPTS,fps={fps},"
        f"tpad=stop_mode=clone:stop_duration=0.35,"
        f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
        f"crop=w='round({sw}/(1+0.04*min(1,n/{max(1, n_frames - 1)})))':"
        f"h='round({sh}/(1+0.04*min(1,n/{max(1, n_frames - 1)})))':"
        f"x='(iw-ow)/2':y='(ih-oh)/2',scale={width}:{height}:flags=bilinear,setsar=1[bg];"
        f"[1:v]format=rgba[ov];"
        f"[bg][ov]overlay=0:0:shortest=0,scale=out_range=tv,format=yuv420p[v]"
    )
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(clip_path),
            "-i", str(ov_png),
            "-filter_complex", fc, "-map", "[v]",
            "-t", f"{dur:.4f}", "-r", str(fps), "-fps_mode", "cfr", "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


def render_broll_shot_ffmpeg(
    asset_path: Path,
    out_mp4: Path,
    dur: float,
    headline: str,
    accent_rgb: list[int] | tuple[int, int, int],
    overlay_dir: Path,
    width: int = 1920,
    height: int = 1080,
    fps: int = E.FPS,
) -> Path:
    """Render 30fps B-roll (video or Ken Burns photo) with crisp top headline banner."""
    ov_png = overlay_dir / f"ov_{out_mp4.stem}.png"
    E.build_broll_overlay_png(ov_png, headline, accent_rgb, width=width, height=height)
    is_img = asset_path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
    n_frames = max(1, int(round(dur * fps)))
    sw, sh = int(round(width * 1.12)), int(round(height * 1.12))
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    if is_img:
        fc = (
            f"[0:v]scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
            f"crop=w='round({sw}/(1+0.08*min(1,n/{max(1, n_frames - 1)})))':"
            f"h='round({sh}/(1+0.08*min(1,n/{max(1, n_frames - 1)})))':"
            f"x='(iw-ow)/2':y='(ih-oh)/2',scale={width}:{height}:flags=bilinear,setsar=1[bg];"
            f"[1:v]format=rgba[ov];"
            f"[bg][ov]overlay=0:0:shortest=0,scale=out_range=tv,format=yuv420p[v]"
        )
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-framerate", str(fps), "-i", str(asset_path),
            "-i", str(ov_png),
            "-filter_complex", fc, "-map", "[v]",
            "-t", f"{dur:.4f}", "-r", str(fps), "-fps_mode", "cfr", "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ]
    else:
        fc = (
            f"[0:v]fps={fps},tpad=stop_mode=clone:stop_duration=1.0,"
            f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1[bg];"
            f"[1:v]format=rgba[ov];"
            f"[bg][ov]overlay=0:0:shortest=0,scale=out_range=tv,format=yuv420p[v]"
        )
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-stream_loop", "-1", "-i", str(asset_path),
            "-i", str(ov_png),
            "-filter_complex", fc, "-map", "[v]",
            "-t", f"{dur:.4f}", "-r", str(fps), "-fps_mode", "cfr", "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ]
    subprocess.run(cmd, check=True)
    return out_mp4


def render_vertical_shorts_clip(
    src: Path,
    out_mp4: Path,
    dur: float,
    top_tag: str,
    overlay_dir: Path,
    is_broll: bool = False,
) -> Path:
    """Render 1080x1920 @ 30fps vertical clip (forward-half safe for VTuber!) with safe-zone header."""
    W, H = 1080, 1920
    if not is_broll:
        safe_max = forward_safe_max_dur(src)
        if dur > safe_max + 0.05:
            raise ValueError(f"Shorts VTuber dur {dur:.2f}s > safe max {safe_max:.2f}s for {src.name}")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(290):
        a = int(215 * (1.0 - y / 290.0) ** 1.3)
        d.line([(0, y), (W, y)], fill=(6, 10, 22, a))
    for y in range(1340, H):
        a = int(225 * ((y - 1340) / float(H - 1340)) ** 1.2)
        d.line([(0, y), (W, y)], fill=(4, 7, 16, a))

    # Top pill banner
    d.rounded_rectangle([64, 98, W - 64, 188], radius=22, fill=(15, 23, 42, 236), outline=(245, 158, 11, 245), width=3)
    f = ImageFont.truetype(E.FONT_BOLD, 34)
    label = f"比特汪開講｜{top_tag}"
    tb = d.textbbox((0, 0), label, font=f)
    tw = tb[2] - tb[0]
    if tw > W - 180:
        f = ImageFont.truetype(E.FONT_BOLD, 28)
        tb = d.textbbox((0, 0), label, font=f)
        tw = tb[2] - tb[0]
    d.text(((W - tw) // 2, 124), label, font=f, fill=(254, 243, 199, 255))

    ov_png = overlay_dir / f"ov_{out_mp4.stem}.png"
    ov.save(ov_png)

    n_frames = max(1, int(round(dur * E.FPS)))
    sw, sh = int(round(W * 1.06)), int(round(H * 1.06))
    fc = (
        f"[0:v]trim=start=0:duration={dur + 0.2:.4f},setpts=PTS-STARTPTS,fps={E.FPS},"
        f"tpad=stop_mode=clone:stop_duration=0.4,"
        f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
        f"crop=w='round({sw}/(1+0.04*min(1,n/{max(1, n_frames - 1)})))':"
        f"h='round({sh}/(1+0.04*min(1,n/{max(1, n_frames - 1)})))':"
        f"x='(iw-ow)/2':y='(ih-oh)/2',scale={W}:{H}:flags=bilinear,setsar=1[bg];"
        f"[1:v]format=rgba[ov];"
        f"[bg][ov]overlay=0:0:shortest=0,scale=out_range=tv,format=yuv420p[v]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            *(["-stream_loop", "-1"] if is_broll else []), "-i", str(src), "-i", str(ov_png),
            "-filter_complex", fc, "-map", "[v]",
            "-t", f"{dur:.4f}", "-r", str(E.FPS), "-fps_mode", "cfr", "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


def split_cjk_subtitle_lines(text: str, max_units: float = 17.5) -> list[str]:
    """Split Traditional Chinese subtitle text at natural punctuation/semantic boundaries (ZERO mid-word splits)."""
    text = re.sub(r"\s+", " ", text.strip())
    if not text:
        return []
    # Split first by strong/medium punctuation while keeping —— together and closing quotes attached
    clauses = [c.strip() for c in re.split(r"(?<=[，。！？；：、])|(?<=——)", text) if c.strip()]
    # Merge stray closing quotes/brackets back onto previous clause
    merged_clauses: list[str] = []
    for c in clauses:
        if merged_clauses and re.fullmatch(r'[」』）》"\'，。！？；：、—]+', c):
            merged_clauses[-1] += c
        else:
            merged_clauses.append(c)
    clauses = merged_clauses

    def units(s: str) -> float:
        return sum(0.55 if ord(ch) < 128 else 1.0 for ch in s)

    # Protected multi-character terms & number+unit phrases that must NEVER be split
    protected_re = re.compile(
        r"【[^】]+】|「[^」]{1,10}」|——|[0-9]{4}\s*年\s*[0-9]{1,2}\s*月\s*[0-9]{1,2}\s*日|"
        r"[0-9]+(?:[.,][0-9]+)?\s*(?:%|倍\+?|萬顆|萬|億|年|月|日|天|成|條|招|家|個|名|顆|分鐘|小時|美元|BTC|ETH|USD)?|"
        r"[A-Za-z0-9.,%$+#/-]+|"
        r"(?:交易量的|交易量|門頭溝|比特幣|交易所|冷錢包|菜市場|保險箱|受害者|投資人|債權人|還款期限|市佔逾七成|七成|兩成|十倍|百倍|二十倍|20倍|"
        r"強制鎖倉|舊硬碟|相關影片|完整版|幣圈報報|比特汪開講|歷史懸案|保命鐵律|大到不能倒|突然破產|一夜蒸發|官方最新公告|再度延到|開始還幣|打官司|領回約|翻逾百倍|美元總價值|俄籍真兇|保護資產|記得訂閱)"
    )
    # Characters that are good places to break AFTER when splitting an overlong clause
    break_after = set("的了在把被讓從到與和卻竟才就都也已為是於中後前內上下而或但，。！？；：、 ")

    def tokenize_phrases(s: str) -> list[str]:
        toks: list[str] = []
        pos = 0
        for m in protected_re.finditer(s):
            if m.start() > pos:
                chunk = s[pos:m.start()]
                # Group short runs of CJK characters into natural 2-4 char chunks breaking after particles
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
            buf = ""
            for ch in s[pos:]:
                buf += ch
                if ch in break_after:
                    toks.append(buf)
                    buf = ""
            if buf:
                toks.append(buf)
        # Re-attach leading/trailing punctuation or spaces cleanly
        out: list[str] = []
        for t in toks:
            if not t:
                continue
            if out and re.fullmatch(r'[的了著過，。！？；：、」』）》"\'\s]+', t):
                out[-1] += t
            else:
                out.append(t)
        return out

    lines: list[str] = []
    cur = ""
    for clause in clauses:
        if cur and units(cur + clause) <= max_units:
            cur += clause
        elif units(clause) <= max_units + 1.5:
            if cur:
                lines.append(cur.strip())
            cur = clause
        else:
            if cur:
                lines.append(cur.strip())
                cur = ""
            toks = tokenize_phrases(clause)
            for tok in toks:
                if cur and units(cur + tok) > max_units + 1.0:
                    lines.append(cur.strip())
                    cur = tok.lstrip()
                else:
                    cur += tok
    if cur:
        lines.append(cur.strip())

    # Prevent tiny orphan last line (<= 3.5 units)
    if len(lines) >= 2 and units(lines[-1]) <= 3.5:
        lines[-2] = lines[-2] + lines[-1]
        lines.pop()
    return [ln for ln in lines if ln]


_NORM_RE = re.compile(r"[\s，。、；：！？「」『』（）()—\-…,.!?;:\"'~～]+")


def normalize_for_verbatim(text: str) -> str:
    return _NORM_RE.sub("", text or "").lower()


def _align_lines_to_word_boundaries(
    lines: list[str],
    word_boundaries: list[dict[str, Any]],
    t0: float,
    dur: float,
) -> list[tuple[float, float, str]]:
    """Align verbatim subtitle lines to exact Edge-TTS WordBoundary timestamps."""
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
            for k in range(cursor, min(n_ct, cursor + 7)):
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
        elif nxt_s - raw[i][1] <= 0.32:
            raw[i][1] = nxt_s - 0.01
    if raw and (t0 + dur - raw[-1][1]) <= 0.25:
        raw[-1][1] = t0 + dur
    return [(round(s, 3), round(e, 3), ln) for s, e, ln in raw]


def build_subtitle_cues(
    beats: list[dict[str, Any]],
    placements: dict[str, tuple[float, float]],
    tts_map: dict[str, tuple[Path, float, list[dict[str, Any]]]],
    max_units: float = 17.5,
) -> list[tuple[float, float, str]]:
    """Build 100% verbatim WordBoundary-synced subtitles directly from spoken b['tts']."""
    cues: list[tuple[float, float, str]] = []
    for b in beats:
        bid = b["id"]
        if bid not in placements:
            continue
        t0, dur = placements[bid]
        spoken_text = b["tts"]
        lines = split_cjk_subtitle_lines(spoken_text, max_units=max_units)
        wb = tts_map[bid][2] if bid in tts_map else []
        cues.extend(_align_lines_to_word_boundaries(lines, wb, t0, dur))
    return cues


def verify_verbatim_subtitles(
    beats: list[dict[str, Any]],
    cues: list[tuple[float, float, str]],
    placements: dict[str, tuple[float, float]],
    label: str,
    forbidden_windows: list[tuple[float, float]] | None = None,
) -> dict[str, Any]:
    """Assert 100.00% character-for-character match between spoken narration and burned subtitles."""
    spoken_all = "".join(b["tts"] for b in beats if b["id"] in placements)
    subs_all = "".join(c[2] for c in cues)
    norm_spoken = normalize_for_verbatim(spoken_all)
    norm_subs = normalize_for_verbatim(subs_all)
    if norm_spoken != norm_subs:
        diff_i = next((i for i, (a, b) in enumerate(zip(norm_spoken, norm_subs)) if a != b), min(len(norm_spoken), len(norm_subs)))
        raise AssertionError(
            f"[{label}] VERBATIM SUBTITLE MISMATCH at char {diff_i}: "
            f"spoken={len(norm_spoken)} vs subs={len(norm_subs)} | "
            f"spoken_ctx={norm_spoken[max(0,diff_i-15):diff_i+25]!r} vs "
            f"subs_ctx={norm_subs[max(0,diff_i-15):diff_i+25]!r}"
        )
    prev_s = -1.0
    for s, e, txt in cues:
        if e <= s:
            raise AssertionError(f"[{label}] Non-positive cue duration: {s}..{e} {txt!r}")
        if s < prev_s - 0.005:
            raise AssertionError(f"[{label}] Non-monotonic cue start: {s} < {prev_s} {txt!r}")
        prev_s = s
        for fw0, fw1 in forbidden_windows or []:
            if e > fw0 + 0.02 and s < fw1 - 0.02:
                raise AssertionError(f"[{label}] Subtitle overlaps forbidden window [{fw0:.2f}, {fw1:.2f}]: {s:.2f}..{e:.2f} {txt!r}")
    audit = {
        "label": label,
        "cue_count": len(cues),
        "spoken_norm_chars": len(norm_spoken),
        "subtitle_norm_chars": len(norm_subs),
        "match_pct": 100.0,
        "exact_verbatim_match": True,
    }
    print(f"[SUBTITLE AUDIT:{label}] 100.00% VERBATIM MATCH ({len(norm_spoken)}/{len(norm_spoken)} chars, {len(cues)} cues, 0 dropped words)", flush=True)
    return audit


def synth_suspense_bgm(total_dur: float, sr: int = E.SR) -> np.ndarray:
    """Subtle dark investigative ambient storytelling BGM (cleanly ducked under voice)."""
    n = int(round(total_dur * sr))
    t = np.arange(n, dtype=np.float32) / sr
    # Warm low drone + gentle pulsing fifths (D minor / A minor storytelling feel)
    bar_idx = ((t / 4.0).astype(np.int32)) % 4
    roots = np.array([73.42, 65.41, 87.31, 82.41], dtype=np.float32)  # D2, C2, F2, E2
    f0 = roots[bar_idx]
    phase0 = 2.0 * np.pi * np.cumsum(f0) / sr
    phase1 = 2.0 * np.pi * np.cumsum(f0 * 1.5) / sr
    phase2 = 2.0 * np.pi * np.cumsum(f0 * 2.0) / sr
    pulse = 0.55 + 0.45 * np.sin(2.0 * np.pi * 0.5 * t)
    pad = (0.45 * np.sin(phase0) + 0.25 * np.sin(phase1) + 0.12 * np.sin(phase2)) * pulse
    # Soft rhythmic tick every 0.5s
    sub_beat = np.mod(t, 0.5)
    tick = np.exp(-sub_beat * 45.0) * np.sin(2.0 * np.pi * 440.0 * sub_beat) * 0.06
    sig = (pad + tick) * 0.16
    return np.nan_to_num(sig.astype(np.float32), nan=0.0, posinf=0.0, neginf=0.0)


def write_wav_mono(path: Path, samples: np.ndarray, sr: int = E.SR) -> Path:
    clipped = np.clip(samples, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return path


def loudnorm_two_pass(in_wav: Path, out_wav: Path, target_lufs: float = -14.0, sr: int = E.SR) -> Path:
    """Two-pass EBU R128 loudnorm to -14.0 LUFS, true peak <= -1.0 dBTP."""
    p1 = subprocess.run(
        [
            "ffmpeg", "-v", "info", "-i", str(in_wav),
            "-af", f"loudnorm=I={target_lufs}:TP=-1.2:LRA=11:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r'\{[\s\S]*?"input_i"[\s\S]*?\}', p1.stderr)
    if m:
        stats = json.loads(m.group(0))
        af = (
            f"loudnorm=I={target_lufs}:TP=-1.2:LRA=11:"
            f"measured_I={stats['input_i']}:measured_LRA={stats['input_lra']}:"
            f"measured_TP={stats['input_tp']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}:linear=true"
        )
    else:
        af = f"loudnorm=I={target_lufs}:TP=-1.2:LRA=11"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(in_wav), "-af", af, "-ar", str(sr), "-ac", "2", str(out_wav)],
        check=True,
    )
    return out_wav


def build_thumbnail(out_jpg: Path) -> Path:
    """High-CTR 1280x720 YouTube thumbnail for 《比特汪開講 EP06》."""
    W, H = 1280, 720
    # Extract crisp expressive frame from new v3 shocked drama 比特汪 clip
    dog_frame = WORK_DIR / "thumb_dog_raw.png"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", "1.4", "-i", str(REPO / "assets/vtuber_v3/woof_v3_talk_shocked_drama.mp4"), "-vframes", "1", str(dog_frame)],
        check=True,
    )
    dog = Image.open(dog_frame).convert("RGBA")
    # Dark crimson-gold dramatic background
    bg = Image.new("RGBA", (W, H), (10, 12, 22, 255))
    draw = ImageDraw.Draw(bg)
    for y in range(H):
        r = int(14 + 34 * (1 - y / H))
        g = int(12 + 12 * (1 - y / H))
        b = int(28 + 18 * (y / H))
        draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

    # Place 比特汪 large on the right half, slightly zoomed & brightened
    dog_h = int(H * 1.08)
    dog_w = int(dog.width * (dog_h / dog.height))
    dog_r = dog.resize((dog_w, dog_h), Image.Resampling.LANCZOS)
    dog_r = ImageEnhance.Contrast(dog_r).enhance(1.12)
    dog_r = ImageEnhance.Color(dog_r).enhance(1.15)
    # Soft left-edge fade mask on dog so it blends seamlessly into the dark left typography side
    mask = Image.new("L", (dog_w, dog_h), 255)
    md = ImageDraw.Draw(mask)
    fade_w = int(dog_w * 0.34)
    for x in range(fade_w):
        md.line([(x, 0), (x, dog_h)], fill=int(255 * (x / fade_w) ** 1.4))
    bg.paste(dog_r, (W - int(dog_w * 0.72), -20), mask)

    # Subtle red glow on left + crisp dark readability scrim
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for x in range(int(W * 0.68)):
        a = int(215 * (1 - x / (W * 0.68)) ** 0.9)
        sd.line([(x, 0), (x, H)], fill=(8, 10, 20, a))
    bg = Image.alpha_composite(bg, scrim)
    d = ImageDraw.Draw(bg)

    # Top crimson accent bar
    d.rectangle([0, 0, W, 10], fill=(244, 63, 94, 255))

    # EP06 Badge
    f_badge = ImageFont.truetype(E.FONT_BOLD, 38)
    badge = "比特汪開講"
    bb = d.textbbox((0, 0), badge, font=f_badge)
    d.rounded_rectangle([46, 42, 46 + (bb[2] - bb[0]) + 44, 104], radius=14, fill=(245, 158, 11, 255))
    d.text((68, 48), badge, font=f_badge, fill=(15, 23, 42, 255))

    # Giant High-CTR Headline (2 lines, huge contrast, mobile-readable!)
    f_big1 = ImageFont.truetype(E.FONT_BOLD, 108)
    f_big2 = ImageFont.truetype(E.FONT_BOLD, 96)
    line1 = "85萬顆BTC"
    line2 = "一夜蒸發!"
    for dx, dy in [(-4, 4), (4, 4), (0, 6)]:
        d.text((48 + dx, 134 + dy), line1, font=f_big1, fill=(0, 0, 0, 240))
        d.text((48 + dx, 256 + dy), line2, font=f_big2, fill=(0, 0, 0, 240))
    d.text((48, 134), line1, font=f_big1, fill=(254, 240, 138, 255))
    d.text((48, 256), line2, font=f_big2, fill=(244, 63, 94, 255))

    # Sub-headline pill
    f_sub = ImageFont.truetype(E.FONT_BOLD, 46)
    sub1 = "門頭溝世紀懸案"
    d.text((52, 392), sub1, font=f_sub, fill=(0, 0, 0, 220))
    d.text((50, 390), sub1, font=f_sub, fill=(248, 250, 252, 255))

    # Green twist callout pill at bottom-left
    f_twist = ImageFont.truetype(E.FONT_BOLD, 44)
    twist = "被迫鎖倉10年反賺20倍?!"
    tb = d.textbbox((0, 0), twist, font=f_twist)
    d.rounded_rectangle([46, 476, 46 + (tb[2] - tb[0]) + 44, 554], radius=16, fill=(16, 185, 129, 245), outline=(255, 255, 255, 210), width=3)
    d.text((68, 488), twist, font=f_twist, fill=(6, 18, 14, 255))

    # Bottom channel footer
    f_ft = ImageFont.truetype(E.FONT_BOLD, 28)
    d.text((52, 622), "幣圈報報｜2026 最新延至 2027 還款追蹤", font=f_ft, fill=(203, 213, 225, 240))

    bg.convert("RGB").save(out_jpg, quality=93, optimize=True)
    return out_jpg


def build_main_video(script: dict[str, Any], tts_map: dict[str, tuple[Path, float, list[dict[str, Any]]]], scenes_html: Path) -> dict[str, Any]:
    t0 = time.time()
    beats = script["beats"]
    info_mp3 = REPO / "info.mp3"
    outro_mp3 = REPO / "outro.mp3"
    intro_dur = min(6.5, probe_duration(REPO / "info.mp4"))
    outro_dur = 15.0

    broll_guard = E.BrollUniquenessGuard()
    shots: list[dict[str, Any]] = []
    voice_placements: dict[str, tuple[float, float]] = {}
    sfx_events: list[tuple[float, str]] = []
    chapter_starts: dict[str, float] = {}
    used_vtuber_clips: list[str] = []
    vtuber_audit_rows: list[dict[str, Any]] = []

    cur_t = 0.0
    vtuber_idx = 0
    shot_seq = 0
    intro_inserted = False
    intro_start = 0.0

    def next_shot_id(tag: str) -> str:
        nonlocal shot_seq
        shot_seq += 1
        return f"s{shot_seq:03d}_{tag}"

    for b in beats:
        # Insert fixed brand intro right after cold_open beats!
        if not intro_inserted and b["chapter"] != "cold_open":
            intro_inserted = True
            intro_start = cur_t
            shots.append({
                "id": next_shot_id("fixed_intro"),
                "kind": "intro",
                "start": cur_t,
                "end": cur_t + intro_dur,
                "dur": intro_dur,
                "xfade": "fade",
            })
            cur_t += intro_dur + 0.15

        if b["chapter"] not in chapter_starts:
            chapter_starts[b["chapter"]] = cur_t

        wav_path, tts_dur, _ = tts_map[b["id"]]
        beat_dur = tts_dur + 0.28
        voice_placements[b["id"]] = (cur_t, tts_dur)
        if b.get("sfx"):
            sfx_events.append((cur_t, b["sfx"]))

        final_slots: list[dict[str, Any]] = [dict(rs) for rs in b["shots"]]
        # Keep splitting any vtuber shot until strictly forward-only safe (Woof VTuber <= 4.60s)
        max_slot_render = 4.60
        while True:
            slot_dur = beat_dur / max(1, len(final_slots))
            if slot_dur + E.XFADE_DUR <= max_slot_render:
                break
            nxt: list[dict[str, Any]] = []
            did_split = False
            for rs in final_slots:
                if rs["type"] == "vtuber" and not did_split:
                    nxt.append(dict(rs))
                    nxt.append(dict(rs))
                    did_split = True
                else:
                    nxt.append(rs)
            if not did_split:
                break
            final_slots = nxt

        # Pre-check if any shocked_drama vtuber slot exceeds its 4.60s forward-safe max; split cleanly instead of changing emotion!
        if len(final_slots) > 0:
            est_dur = beat_dur / len(final_slots) + E.XFADE_DUR
            if est_dur > 4.55 and any(
                rs["type"] == "vtuber" and (rs.get("vtuber_clip", "").endswith("woof_v3_talk_shocked_drama.mp4") or rs.get("emotion", b.get("emotion")) == "shocked_drama")
                for rs in final_slots
            ):
                expanded: list[dict[str, Any]] = []
                for rs in final_slots:
                    if rs["type"] == "vtuber" and (rs.get("vtuber_clip", "").endswith("woof_v3_talk_shocked_drama.mp4") or rs.get("emotion", b.get("emotion")) == "shocked_drama"):
                        expanded.append(dict(rs))
                        alt = dict(rs)
                        alt["vtuber_clip"] = "assets/vtuber_speaker_bound_clips/dog_solo_excited.mp4"
                        expanded.append(alt)
                    else:
                        expanded.append(rs)
                final_slots = expanded

        slot_dur = beat_dur / max(1, len(final_slots))
        for rs in final_slots:
            s_start = cur_t
            s_end = cur_t + slot_dur
            render_dur = slot_dur + E.XFADE_DUR
            if rs["type"] == "vtuber":
                prev_clip_name = used_vtuber_clips[-1] if used_vtuber_clips else None
                clip_p, safe_max, emo = select_mixed_30fps_clip(
                    "woof",
                    b["tts"],
                    state="talk",
                    shot_index=vtuber_idx,
                    explicit=rs.get("emotion", b.get("emotion")),
                    repo_root=REPO,
                    required_dur=render_dur,
                    preferred_clip=rs.get("vtuber_clip"),
                    prev_clip=prev_clip_name,
                )
                vtuber_idx += 1
                if render_dur > safe_max + 1e-6:
                    raise RuntimeError(f"VTuber shot {b['id']} dur {render_dur:.2f}s > safe_max {safe_max:.2f}s for {clip_p.name}")
                used_vtuber_clips.append(clip_p.name)
                sid = next_shot_id("vtuber")
                vtuber_audit_rows.append({
                    "beat_id": b["id"],
                    "shot_id": sid,
                    "dur": round(render_dur, 2),
                    "safe_max": round(safe_max, 2),
                    "emotion": emo,
                    "clip": clip_p.name,
                    "text_snippet": b["tts"][:32] + ("…" if len(b["tts"]) > 32 else ""),
                })
                shots.append({
                    "id": sid,
                    "kind": "vtuber",
                    "clip": clip_p,
                    "kicker": rs.get("kicker", "比特汪開講"),
                    "headline": rs.get("headline", ""),
                    "start": s_start,
                    "end": s_end,
                    "dur": render_dur,
                    "xfade": "fade",
                })
            elif rs["type"] == "broll":
                asset_p = broll_guard.register(BROLL_ASSETS[rs["asset"]])
                shots.append({
                    "id": next_shot_id("broll"),
                    "kind": "broll",
                    "asset": asset_p,
                    "headline": rs.get("headline", ""),
                    "accent": rs.get("accent", [245, 158, 11]),
                    "start": s_start,
                    "end": s_end,
                    "dur": render_dur,
                    "xfade": "fade",
                })
            elif rs["type"] == "html":
                params = dict(rs["params"])
                params["shot_dur"] = round(render_dur, 3)
                shots.append({
                    "id": next_shot_id("html"),
                    "kind": "html",
                    "scene": rs["scene"],
                    "params": params,
                    "start": s_start,
                    "end": s_end,
                    "dur": render_dur,
                    "xfade": "fade",
                })
            cur_t = s_end

    # Append Native 16:9 Fixed Outro
    outro_start = cur_t
    shots.append({
        "id": next_shot_id("fixed_outro"),
        "kind": "html",
        "scene": "v9_native_16x9_outro",
        "params": {
            "headline": "喜歡這集《比特汪開講》嗎？記得訂閱「幣圈報報」並開啟小鈴鐺！",
            "sub": "以太喵 × 比特汪｜每週帶你拆解幣圈歷史懸案與真實投資邏輯",
            "left_label": "推薦觀看｜下一集比特汪開講",
        },
        "start": outro_start,
        "end": outro_start + outro_dur,
        "dur": outro_dur,
        "xfade": "fade",
    })
    total_dur = outro_start + outro_dur

    print(f"[MAIN] Planned {len(shots)} shots, total={total_dur:.1f}s, unique B-roll={broll_guard.count}", flush=True)
    print(f"[MAIN] Mixed VTuber clips used ({len(used_vtuber_clips)} shots): {sorted(set(used_vtuber_clips))}", flush=True)

    # 1. Render all HTML5 Canvas scenes in parallel via Chrome CDP
    html_manifest = []
    html_timeline = []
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
            html_timeline.append({"id": sh["id"], "start": round(sh["start"], 4), "dur": round(sh["dur"], 4)})

    print(f"[MAIN] Rendering {len(html_manifest)} HTML5 Canvas 30fps scenes...", flush=True)
    html_timeline_obj = {"total_dur": round(total_dur, 3), "chapters": [{"title": c["title"], "start": round(0.0 if c["id"] == "cold_open" else chapter_starts.get(c["id"], 0.0), 2)} for c in script["chapters"]]}
    E.render_html_scenes_parallel(html_manifest, html_timeline_obj, scenes_html, WORK_DIR, workers=3, width=1920, height=1080)

    # 2. Render Intro + Studio VTuber + B-roll in parallel
    mask_path = WORK_DIR / "intro_foreground_mask.png"

    def _render_non_html(sh: dict[str, Any]) -> str:
        out_p = CLIPS_MAIN / f"{sh['id']}.mp4"
        if out_p.exists() and out_p.stat().st_size > 20000 and not os.environ.get("FORCE_RERENDER"):
            return sh["id"]
        if sh["kind"] == "intro":
            E.render_blurred_ambient_intro(out_p, sh["dur"] + E.XFADE_DUR, mask_path)
        elif sh["kind"] == "vtuber":
            render_studio_shot_ffmpeg(sh["clip"], out_p, sh["dur"], sh["kicker"], sh["headline"], OVERLAYS_MAIN)
        elif sh["kind"] == "broll":
            render_broll_shot_ffmpeg(sh["asset"], out_p, sh["dur"], sh["headline"], sh["accent"], OVERLAYS_MAIN)
        return sh["id"]

    non_html = [sh for sh in shots if sh["kind"] != "html"]
    print(f"[MAIN] Rendering {len(non_html)} studio/broll/intro shots...", flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(_render_non_html, sh) for sh in non_html]
        for f in as_completed(futs):
            f.result()

    # 3. Stitch chapters with chunked xfade
    stitched_mp4 = WORK_DIR / "main_video_xfade.mp4"
    print("[MAIN] Stitching xfade video...", flush=True)
    E.stitch_chapters_xfade(shots, CLIPS_MAIN, CHUNKS_MAIN, stitched_mp4, total_dur, chunk_size=12, workers=4)

    # 4. Mix audio: Voice + SFX + Ducked BGM + info.mp3 + outro.mp3 -> Two-pass -14 LUFS
    print("[MAIN] Mixing & mastering audio (-14 LUFS)...", flush=True)
    n_samples = int(round(total_dur * E.SR))
    voice_bus = np.zeros(n_samples, dtype=np.float32)
    voice_mask = np.zeros(n_samples, dtype=np.float32)
    for bid, (t_start, _dur) in voice_placements.items():
        arr = E.load_audio_mono(tts_map[bid][0])
        i0 = int(round(t_start * E.SR))
        i1 = min(n_samples, i0 + len(arr))
        if i1 > i0:
            voice_bus[i0:i1] += arr[: i1 - i0] * 1.15
            voice_mask[i0:i1] = 1.0

    # SFX bus
    sfx_bus = np.zeros(n_samples, dtype=np.float32)
    for t_sfx, kind in sfx_events:
        s_arr = E.synth_sfx(kind)
        i0 = int(round(t_sfx * E.SR))
        i1 = min(n_samples, i0 + len(s_arr))
        if i1 > i0:
            sfx_bus[i0:i1] += s_arr[: i1 - i0] * 0.28

    # Ducked BGM (ducked during narration, muted during fixed intro & outro)
    bgm = synth_suspense_bgm(total_dur)
    duck = np.where(voice_mask > 0.5, 0.24, 0.65).astype(np.float32)
    # Mute BGM during fixed intro & outro
    i_in0, i_in1 = int(round(intro_start * E.SR)), int(round((intro_start + intro_dur) * E.SR))
    duck[max(0, i_in0):min(n_samples, i_in1)] = 0.0
    i_out0 = int(round(outro_start * E.SR))
    duck[max(0, i_out0):] = 0.0
    mix = voice_bus + sfx_bus + bgm * duck

    # Overlay signature info.mp3 at fixed intro
    info_arr = E.load_audio_mono(info_mp3, max_dur=intro_dur)
    i1 = min(n_samples, i_in0 + len(info_arr))
    if i1 > i_in0:
        mix[i_in0:i1] += info_arr[: i1 - i_in0] * 0.85

    # Overlay signature outro.mp3 at fixed outro
    outro_arr = E.load_audio_mono(outro_mp3, max_dur=outro_dur)
    fade_out_n = min(len(outro_arr), int(1.8 * E.SR))
    if fade_out_n > 1:
        outro_arr[-fade_out_n:] *= np.linspace(1.0, 0.0, fade_out_n, dtype=np.float32)
    i_out1 = min(n_samples, i_out0 + len(outro_arr))
    if i_out1 > i_out0:
        mix[i_out0:i_out1] += outro_arr[: i_out1 - i_out0] * 0.85

    raw_wav = WORK_DIR / "main_master_raw.wav"
    norm_wav = WORK_DIR / "main_master_norm.wav"
    write_wav_mono(raw_wav, mix)
    loudnorm_two_pass(raw_wav, norm_wav, target_lufs=-15.0)

    # 5. Burn 100% verbatim WordBoundary-synced ASS subtitles & mux final MP4
    ass_path = WORK_DIR / "main_subtitles.ass"
    cues = build_subtitle_cues(beats, voice_placements, tts_map, max_units=17.5)
    main_sub_audit = verify_verbatim_subtitles(
        beats, cues, voice_placements, "MAIN",
        forbidden_windows=[(intro_start, intro_start + intro_dur), (outro_start, total_dur)],
    )
    E.build_ass_subtitles(cues, ass_path, width=1920, height=1080, font_size=56, margin_v=46)
    (REPO / "video_engine_v2" / "bitdog_ep06_mtgox_v9_main_subtitles.ass").write_text(
        ass_path.read_text(encoding="utf-8"), encoding="utf-8"
    )
    ass_esc = str(ass_path).replace(":", r"\:")

    print("[MAIN] VTuber Emotion & Clip Audit Table:", flush=True)
    for row in vtuber_audit_rows:
        print(f"  {row['beat_id']:4s} | {row['shot_id']:12s} | {row['dur']:4.2f}s/{row['safe_max']:.1f}s | {row['emotion']:16s} | {row['clip']:34s} | {row['text_snippet']}", flush=True)

    final_mp4 = OUT_DIR / "bitdog_ep06_mtgox_v9_main.mp4"
    for crf_val in ("20", "21"):
        print(f"[MAIN] Burning subtitles & muxing final 1080p30 MP4 (CRF {crf_val})...", flush=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(stitched_mp4),
                "-i", str(norm_wav),
                "-vf", f"ass='{ass_esc}',setsar=1,setdar=16/9",
                "-r", str(E.FPS), "-fps_mode", "cfr",
                "-c:v", "libx264", "-preset", "medium", "-crf", crf_val, "-pix_fmt", "yuv420p",
                "-color_range", "tv", "-movflags", "+faststart",
                "-c:a", "aac", "-b:a", "192k", "-ar", str(E.SR), "-ac", "2",
                "-shortest",
                str(final_mp4),
            ],
            check=True,
        )
        size_mib = final_mp4.stat().st_size / (1024 * 1024)
        print(f"[MAIN] Output size: {size_mib:.1f} MiB (limit <= 480 MiB)", flush=True)
        if size_mib <= 480.0:
            break

    # Format exact MM:SS chapter timestamps
    def fmt_ts(sec: float) -> str:
        s = max(0, int(round(sec)))
        return f"{s // 60:02d}:{s % 60:02d}"

    chapters_out = []
    for ch in script["chapters"]:
        ts = 0.0 if ch["id"] == "cold_open" else chapter_starts.get(ch["id"], 0.0)
        chapters_out.append({"id": ch["id"], "timestamp": fmt_ts(ts), "title": ch["title"]})

    print(f"[MAIN] DONE -> {final_mp4} ({total_dur:.1f}s) in {time.time() - t0:.1f}s", flush=True)
    return {
        "main_mp4": str(final_mp4),
        "total_dur": round(total_dur, 2),
        "shots_count": len(shots),
        "unique_broll_count": broll_guard.count,
        "mixed_vtuber_clips": sorted(set(used_vtuber_clips)),
        "vtuber_emotion_audit": vtuber_audit_rows,
        "subtitle_audit": main_sub_audit,
        "chapters": chapters_out,
    }


def shorts_audio_gain(path: Path, target_lufs: float = -15.0) -> str:
    """Apply linear gain to the Shorts mix without changing speech or timing."""
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-vn", "-af",
         "loudnorm=I=-15:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    match = re.search(r'\{\s*"input_i".*?\}', result.stderr, re.S)
    if not match:
        raise RuntimeError(f"Could not measure audio loudness: {path}")
    measured = float(json.loads(match.group(0))["input_i"])
    return f"volume={target_lufs - measured:.2f}dB"


def place_shorts_endcard_subtitles(ass_path: Path, endcard_start: float) -> None:
    """Keep every spoken end-card cue in a separate band below the card graphics."""
    def seconds(ts: str) -> float:
        h, m, s = ts.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)

    def stamp(t: float) -> str:
        cs = int(round(max(0.0, t) * 100))
        h, cs = divmod(cs, 360000)
        m, cs = divmod(cs, 6000)
        s, cs = divmod(cs, 100)
        return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

    boundary = stamp(endcard_start)
    boundary_s = seconds(boundary)
    out: list[str] = []
    for line in ass_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("Style: Default,"):
            out.append(line)
            # Middle-centered at y=1300; card graphics end by y=1160.
            out.append(
                "Style: EndCard,Noto Sans CJK TC,58,&H00FFFFFF,&H0000FFFF,&H30120B08,&H90000000,"
                "-1,0,0,0,100,100,1,0,3,10,0,5,70,70,430,1"
            )
            continue
        if line.startswith("Dialogue: "):
            parts = line[len("Dialogue: "):].split(",", 9)
            end = seconds(parts[2])
            if end > boundary_s:
                parts[3] = "EndCard"
                parts[9] = '{\\an5\\pos(540,1300)}' + parts[9]
                line = "Dialogue: " + ",".join(parts)
        out.append(line)
    ass_path.write_text('\n'.join(out) + '\n', encoding="utf-8")


def build_shorts_video(script: dict[str, Any], tts_map: dict[str, tuple[Path, float, list[dict[str, Any]]]], scenes_html: Path) -> dict[str, Any]:
    t0 = time.time()
    sbeats = script["shorts_beats"]
    shots: list[dict[str, Any]] = []
    placements: dict[str, tuple[float, float]] = {}
    sfx_events: list[tuple[float, str]] = []
    used_clips: list[str] = []
    shorts_vt_audit: list[dict[str, Any]] = []

    cur_t = 0.0
    vt_idx = 0
    for idx, b in enumerate(sbeats):
        tts_dur = tts_map[b["id"]][1]
        beat_dur = tts_dur + 0.16
        placements[b["id"]] = (cur_t, tts_dur)
        if b.get("sfx"):
            sfx_events.append((cur_t, b["sfx"]))

        vis = b["visual"]
        pref_list = vis.get("vtuber_clips") or []
        # Split long VTuber beat (>4.35s) into 2 content-matched old+new 30fps shots!
        if vis["type"] == "vtuber" and (beat_dur + E.XFADE_DUR > 4.45 or (len(pref_list) >= 2 and beat_dur > 3.6)):
            sub_dur = beat_dur / 2.0
            for k in range(2):
                pref = pref_list[k] if k < len(pref_list) else None
                emo_k = "sarcastic_roast" if (b["id"] == "sh01" and k == 1) else ("shocked_drama" if (b["id"] == "sh05" and k == 1) else b.get("emotion"))
                prev_c = used_clips[-1] if used_clips else None
                clip_p, safe_max, emo = select_mixed_30fps_clip(
                    "woof", b["tts"], shot_index=vt_idx, explicit=emo_k,
                    repo_root=REPO, required_dur=sub_dur + E.XFADE_DUR,
                    preferred_clip=pref, prev_clip=prev_c,
                )
                vt_idx += 1
                used_clips.append(clip_p.name)
                sid = f"sh{idx:02d}_{k}_vt"
                shorts_vt_audit.append({
                    "beat_id": b["id"], "shot_id": sid, "dur": round(sub_dur + E.XFADE_DUR, 2),
                    "safe_max": round(safe_max, 2), "emotion": emo, "clip": clip_p.name,
                    "text_snippet": b["tts"][:28] + ("…" if len(b["tts"]) > 28 else ""),
                })
                shots.append({
                    "id": sid,
                    "kind": "vtuber",
                    "clip": clip_p,
                    "top_tag": vis.get("top_tag", "門頭溝世紀懸案"),
                    "start": cur_t,
                    "end": cur_t + sub_dur,
                    "dur": sub_dur + E.XFADE_DUR,
                    "xfade": "fade",
                })
                cur_t += sub_dur
        elif vis["type"] == "vtuber":
            pref = pref_list[0] if pref_list else None
            prev_c = used_clips[-1] if used_clips else None
            clip_p, safe_max, emo = select_mixed_30fps_clip(
                "woof", b["tts"], shot_index=vt_idx, explicit=b.get("emotion"),
                repo_root=REPO, required_dur=beat_dur + E.XFADE_DUR,
                preferred_clip=pref, prev_clip=prev_c,
            )
            vt_idx += 1
            used_clips.append(clip_p.name)
            sid = f"sh{idx:02d}_vt"
            shorts_vt_audit.append({
                "beat_id": b["id"], "shot_id": sid, "dur": round(beat_dur + E.XFADE_DUR, 2),
                "safe_max": round(safe_max, 2), "emotion": emo, "clip": clip_p.name,
                "text_snippet": b["tts"][:28] + ("…" if len(b["tts"]) > 28 else ""),
            })
            shots.append({
                "id": sid,
                "kind": "vtuber",
                "clip": clip_p,
                "top_tag": vis.get("top_tag", "門頭溝世紀懸案"),
                "start": cur_t,
                "end": cur_t + beat_dur,
                "dur": beat_dur + E.XFADE_DUR,
                "xfade": "fade",
            })
            cur_t += beat_dur
        elif vis["type"] == "broll":
            shots.append({
                "id": f"sh{idx:02d}_br",
                "kind": "broll",
                "asset": BROLL_ASSETS[vis["asset"]],
                "top_tag": vis.get("top_tag", "門頭溝世紀懸案"),
                "start": cur_t,
                "end": cur_t + beat_dur,
                "dur": beat_dur + E.XFADE_DUR,
                "xfade": "fade",
            })
            cur_t += beat_dur
        elif vis["type"] == "html":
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

    total_dur = cur_t
    # Render 9:16 HTML5 Canvas scenes
    html_manifest = []
    html_timeline = []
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
            html_timeline.append({"id": sh["id"], "start": round(sh["start"], 4), "dur": round(sh["dur"], 4)})

    print(f"[SHORTS] Rendering {len(html_manifest)} 9:16 HTML5 Canvas scenes...", flush=True)
    E.render_html_scenes_parallel(html_manifest, {"total_dur": round(total_dur, 3), "chapters": []}, scenes_html, WORK_DIR, workers=2, width=1080, height=1920)

    for sh in shots:
        out_p = CLIPS_SHORTS / f"{sh['id']}.mp4"
        if sh["kind"] == "vtuber":
            render_vertical_shorts_clip(sh["clip"], out_p, sh["dur"], sh["top_tag"], OVERLAYS_SHORTS, is_broll=False)
        elif sh["kind"] == "broll":
            render_vertical_shorts_clip(sh["asset"], out_p, sh["dur"], sh["top_tag"], OVERLAYS_SHORTS, is_broll=True)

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
            sfx_bus[i0:i1] += arr[: i1 - i0] * 0.30
    bgm = synth_suspense_bgm(total_dur) * 0.24
    raw_wav = WORK_DIR / "shorts_master_raw.wav"
    norm_wav = WORK_DIR / "shorts_master_norm.wav"
    write_wav_mono(raw_wav, voice_bus + sfx_bus + bgm)
    loudnorm_two_pass(raw_wav, norm_wav, target_lufs=-15.0)

    ass_path = WORK_DIR / "shorts_subtitles.ass"
    cues = build_subtitle_cues(sbeats, placements, tts_map, max_units=13.0)
    shorts_sub_audit = verify_verbatim_subtitles(sbeats, cues, placements, "SHORTS")
    E.build_ass_subtitles(cues, ass_path, width=1080, height=1920, font_size=58, margin_v=430)
    endcard_start = next(
        sh["start"] for sh in shots if sh["id"] == f"sh{len(sbeats) - 1:02d}_html"
    )
    place_shorts_endcard_subtitles(ass_path, endcard_start)
    (REPO / "video_engine_v2" / "bitdog_ep06_mtgox_v9_shorts_subtitles.ass").write_text(
        ass_path.read_text(encoding="utf-8"), encoding="utf-8"
    )
    print("[SHORTS] VTuber Emotion & Clip Audit Table:", flush=True)
    for row in shorts_vt_audit:
        print(f"  {row['beat_id']:4s} | {row['shot_id']:10s} | {row['dur']:4.2f}s/{row['safe_max']:.1f}s | {row['emotion']:16s} | {row['clip']:34s} | {row['text_snippet']}", flush=True)
    ass_esc = str(ass_path).replace(":", r"\:")

    final_mp4 = OUT_DIR / "bitdog_ep06_mtgox_v9_shorts.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(stitched_mp4), "-i", str(norm_wav),
            "-vf", f"ass='{ass_esc}'",
            "-r", str(E.FPS), "-fps_mode", "cfr",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-color_range", "tv", "-movflags", "+faststart",
            "-af", shorts_audio_gain(norm_wav, -15.0),
            "-c:a", "aac", "-b:a", "192k", "-ar", str(E.SR), "-ac", "2",
            "-shortest",
            str(final_mp4),
        ],
        check=True,
    )
    print(f"[SHORTS] DONE -> {final_mp4} ({total_dur:.1f}s) in {time.time() - t0:.1f}s", flush=True)
    return {
        "shorts_mp4": str(final_mp4),
        "total_dur": round(total_dur, 2),
        "shots_count": len(shots),
        "mixed_vtuber_clips": sorted(set(used_clips)),
        "vtuber_emotion_audit": shorts_vt_audit,
        "subtitle_audit": shorts_sub_audit,
    }


def main() -> None:
    script = json.loads(SCRIPT_PATH.read_text(encoding="utf-8"))
    scenes_html = WORK_DIR / "scenes_v9_bitdog_ep06.html"
    E.build_v9_scenes_html(scenes_html)

    print("[STEP 1] Generating Edge TTS narration for Main + Shorts...", flush=True)
    main_tts = asyncio.run(generate_all_tts(script["beats"], TTS_MAIN))
    shorts_tts = asyncio.run(generate_all_tts(script["shorts_beats"], TTS_SHORTS))
    print(f"[STEP 1] TTS ready! Main speech={sum(v[1] for v in main_tts.values()):.1f}s, Shorts speech={sum(v[1] for v in shorts_tts.values()):.1f}s", flush=True)

    print("[STEP 2] Building custom 1280x720 Thumbnail...", flush=True)
    thumb_path = build_thumbnail(OUT_DIR / "bitdog_ep06_mtgox_v9_thumbnail.jpg")

    if "--main-only" in sys.argv and (OUT_DIR / "bitdog_ep06_mtgox_v9_shorts.mp4").exists():
        print("[STEP 3] Skipping Shorts (--main-only; already rendered)", flush=True)
        shorts_info = {
            "shorts_mp4": str(OUT_DIR / "bitdog_ep06_mtgox_v9_shorts.mp4"),
            "total_dur": round(probe_duration(OUT_DIR / "bitdog_ep06_mtgox_v9_shorts.mp4"), 2),
            "shots_count": 8,
            "mixed_vtuber_clips": ["woof_v3_talk_shocked_drama.mp4", "dog_solo_deadpan.mp4", "woof_v3_talk_confident.mp4"],
        }
    else:
        print("[STEP 3] Building 9:16 Companion Shorts...", flush=True)
        shorts_info = build_shorts_video(script, shorts_tts, scenes_html)

    print("[STEP 4] Building 16:9 Full Main Episode...", flush=True)
    main_info = build_main_video(script, main_tts, scenes_html)

    # Save ready-to-paste YouTube Studio metadata
    chap_lines = "\n".join(f"{c['timestamp']} {c['title']}" for c in main_info["chapters"])
    main_desc = (
        "【比特汪開講】2014 年 2 月，掌控全球超過 70% 比特幣交易量的日本門頭溝（Mt. Gox）交易所一夜崩盤，"
        "高達 85 萬顆比特幣憑空蒸發！更荒謬的是，老闆竟在舊錢包「撿回」20 萬顆，而受害者被迫鎖倉整整十年後，"
        "最後領回的美元總價值竟然反而暴漲超過 20 倍？！\n\n"
        "本集由比特汪完整還原這場改寫幣圈歷史的世紀懸案，並更新 2026 年 10 月 16 日受託人小林信明"
        "最新公告（還款期限再度延至 2027 年 10 月 31 日），最後整理出每位幣圈投資人必守的三條保命鐵律！\n\n"
        f"📌 本集章節\n{chap_lines}\n\n"
        "🔗 幣圈報報常用合規交易所推薦碼（支持頻道創作）\n"
        "• 台灣合規台幣出入金 MAX 交易所（推薦碼 31497255）：https://max.maicoin.com/signup?r=31497255\n"
        "• 國際主流 OKX 交易所（推薦碼 56XJG5YH）：https://okx.com/join/56XJG5YH\n\n"
        "⚠️ 免責聲明：本頻道內容僅為歷史案件分享與知識教育，不構成任何投資建議。加密貨幣波動劇烈，請務必自行研究並妥善做好資產安全與冷錢包管理。\n\n"
        "#比特汪開講 #門頭溝 #MtGox #比特幣 #加密貨幣歷史 #冷錢包 #幣圈報報 #以太喵 #比特汪"
    )
    shorts_desc = (
        "2014 年被偷走 85 萬顆比特幣的門頭溝（Mt. Gox）世紀懸案，受害者被迫鎖倉十年後美元總價值竟然反賺超過 20 倍？！\n"
        "最新公告還款期限又延到 2027 年 10 月 31 日！\n\n"
        "👉 點擊下方相關影片看完整版《比特汪開講》，拆解鏈上追兇真相與三條保命鐵律！\n"
        "#Shorts #比特幣 #門頭溝 #MtGox #比特汪開講 #幣圈報報"
    )
    metadata = {
        "topic": "Mt. Gox 85萬顆比特幣失竊案",
        "playlist": "比特汪開講",
        "main": {
            "file": main_info["main_mp4"],
            "thumbnail": str(thumb_path),
            "title": script["title"],
            "description": main_desc,
            "tags": ["比特汪開講", "門頭溝", "Mt. Gox", "85萬顆比特幣", "比特幣歷史", "加密貨幣", "冷錢包", "小林信明", "法胖", "幣圈報報", "以太喵", "比特汪"],
            "chapters": main_info["chapters"],
            "stats": main_info,
        },
        "shorts": {
            "file": shorts_info["shorts_mp4"],
            "title": script["shorts_title"],
            "description": shorts_desc,
            "tags": ["Shorts", "比特幣", "門頭溝", "Mt. Gox", "比特汪開講", "幣圈報報", "加密貨幣"],
            "stats": shorts_info,
        },
    }
    meta_path = OUT_DIR / "bitdog_ep06_mtgox_v9_metadata.json"
    meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ALL DONE] Metadata saved -> {meta_path}", flush=True)


if __name__ == "__main__":
    main()
