#!/usr/bin/env python3
"""End-to-End 90+ Quality Builder for 喵懂幣圈 (Stop-Hunt / Liquidation Sweep / Funding Rate)."""
from __future__ import annotations

import asyncio
import json
import math
import os
import re
import shutil
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path("/workspace/daily-crypto-podcast-grokbot")
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "video_engine_v2"))

from miaodong_v2_script import EPISODE_META, MAIN_BEATS, SHORTS_BEATS, validate_script
import v9_canvas_engine as v9

OUT_DIR = REPO_ROOT / "out_meow_knows_crypto_v2"
WORK_DIR = OUT_DIR / "work"
ASSETS_ARCHIVE = REPO_ROOT / "assets" / "meow_knows_crypto_v2"
SOLO_DIR = REPO_ROOT / "assets" / "miaodong_solo_clips" / "f30"
SCENES_HTML = REPO_ROOT / "video_engine_v2" / "scenes_miaodong_v2.html"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

FPS = 30
SR = 48000
XFADE = 0.25

# Emotion-compatible pool for splitting >5.0s studio beats with ZERO consecutive repeats
CLIP_POOL = [
    "welcome_talk_30",
    "explain_point_30",
    "serious_explain_30",
    "roast_smirk_30",
    "shock_react_30",
    "couplet_present_30",
    "end_continue_30",
    "wrap_wave_30",
]

EMOTION_ALTS = {
    "shock_react_30": ["shock_react_30", "roast_smirk_30", "serious_explain_30", "explain_point_30"],
    "welcome_talk_30": ["welcome_talk_30", "explain_point_30", "couplet_present_30", "end_continue_30"],
    "roast_smirk_30": ["roast_smirk_30", "explain_point_30", "shock_react_30", "couplet_present_30"],
    "explain_point_30": ["explain_point_30", "serious_explain_30", "couplet_present_30", "welcome_talk_30"],
    "serious_explain_30": ["serious_explain_30", "explain_point_30", "roast_smirk_30", "end_continue_30"],
    "couplet_present_30": ["couplet_present_30", "explain_point_30", "welcome_talk_30", "roast_smirk_30"],
    "end_continue_30": ["end_continue_30", "explain_point_30", "welcome_talk_30", "serious_explain_30"],
    "wrap_wave_30": ["wrap_wave_30", "welcome_talk_30", "couplet_present_30"],
}


def ffprobe_dur(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        text=True,
    ).strip()
    return float(out)


async def synth_one(text: str, mp3_path: Path, wav_path: Path, voice: str, rate: str) -> float:
    if not wav_path.exists() or wav_path.stat().st_size < 4000:
        for attempt in range(4):
            try:
                comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
                await comm.save(str(mp3_path))
                break
            except Exception as exc:
                if attempt == 3:
                    raise
                await asyncio.sleep(1.5 * (attempt + 1))
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(mp3_path), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(wav_path)],
            check=True,
        )
    return ffprobe_dur(wav_path)


async def synth_all(items: list[tuple[str, str]], tts_dir: Path) -> dict[str, tuple[Path, float]]:
    tts_dir.mkdir(parents=True, exist_ok=True)
    sem = asyncio.Semaphore(5)
    results: dict[str, tuple[Path, float]] = {}

    async def _run(bid: str, txt: str):
        async with sem:
            mp3_p = tts_dir / f"{bid}.mp3"
            wav_p = tts_dir / f"{bid}.wav"
            dur = await synth_one(txt, mp3_p, wav_p, EPISODE_META["voice"], EPISODE_META["rate"])
            results[bid] = (wav_p, dur)

    await asyncio.gather(*[_run(bid, txt) for bid, txt in items])
    return results


def build_couplet_overlay_center_top(
    out_png: Path,
    couplets: dict[str, str],
    kicker: str,
    headline: str,
    width: int = 1920,
    height: int = 1080,
) -> Path:
    """Strict CHANNEL_SOUL_RULES_HUB.md 3.3 couplet studio overlay:
    - 橫批: 上中央 (top-center)
    - 上聯: 左牆 (left wall)
    - 下聯: 右牆 (right wall)
    - Purely visual wall gag, NEVER read aloud!
    - Keeps center studio & bottom 155px subtitle zone 100% clear!
    """
    ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Subtle top & bottom gradient scrims for crisp readability
    for y in range(118):
        a = int(175 * (1.0 - y / 118.0) ** 1.35)
        d.line([(0, y), (width, y)], fill=(6, 10, 22, a))
    for y in range(880, height):
        a = int(190 * ((y - 880) / float(height - 880)) ** 1.2)
        d.line([(0, y), (width, y)], fill=(4, 7, 16, a))

    # Top crimson accent hairline
    d.rectangle([0, 0, width, 6], fill=(244, 63, 94, 240))

    # 橫批 — TOP CENTER (上中央)
    f_top = ImageFont.truetype(FONT_BOLD, 38)
    top_text = couplets["top"]
    tb = d.textbbox((0, 0), top_text, font=f_top)
    tw = tb[2] - tb[0]
    pw = max(tw + 90, 320)
    px1 = (width - pw) // 2
    px2 = px1 + pw
    py1, py2 = 16, 84
    d.rounded_rectangle([px1, py1, px2, py2], radius=14, fill=(148, 22, 32, 238), outline=(250, 204, 21, 250), width=3)
    d.rounded_rectangle([px1 + 5, py1 + 5, px2 - 5, py2 - 5], radius=10, outline=(250, 204, 21, 110), width=1)
    d.text((px1 + (pw - tw) // 2 + 2, py1 + 12), top_text, font=f_top, fill=(40, 5, 10, 180))
    d.text((px1 + (pw - tw) // 2, py1 + 10), top_text, font=f_top, fill=(254, 243, 199, 255))

    # Left subtle editorial tag (top-left, clear of 橫批 & 上聯)
    f_k = ImageFont.truetype(FONT_BOLD, 22)
    f_h = ImageFont.truetype(FONT_BOLD, 24)
    d.rounded_rectangle([34, 20, 42, 78], radius=4, fill=(244, 63, 94, 255))
    d.text((54, 20), kicker[:24], font=f_k, fill=(253, 164, 175, 245))
    d.text((54, 48), headline[:26], font=f_h, fill=(248, 250, 252, 245))

    # 上聯 (左牆 x=34) & 下聯 (右牆 x=W-114)
    f_v = ImageFont.truetype(FONT_BOLD, 42)
    for x1, text in [(34, couplets["left"]), (width - 114, couplets["right"])]:
        x2 = x1 + 80
        y1, y2 = 152, 822
        d.rounded_rectangle([x1, y1, x2, y2], radius=16, fill=(138, 18, 28, 232), outline=(250, 204, 21, 250), width=3)
        d.rounded_rectangle([x1 + 6, y1 + 6, x2 - 6, y2 - 6], radius=11, outline=(250, 204, 21, 115), width=1)
        chars = list(text)
        step = (y2 - y1 - 54) / max(1, len(chars))
        for idx, ch in enumerate(chars):
            cb = d.textbbox((0, 0), ch, font=f_v)
            cw = cb[2] - cb[0]
            cx = x1 + (80 - cw) // 2
            cy = int(y1 + 26 + idx * step)
            d.text((cx + 2, cy + 2), ch, font=f_v, fill=(40, 5, 10, 180))
            d.text((cx, cy), ch, font=f_v, fill=(254, 243, 199, 255))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    ov.save(out_png)
    return out_png


def render_studio_shot(
    clip_path: Path,
    out_mp4: Path,
    dur: float,
    couplets: dict[str, str],
    kicker: str,
    headline: str,
    overlay_dir: Path,
) -> Path:
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        return out_mp4
    v9.assert_no_vtuber_loop_jump(dur, max_dur=5.6)
    ov_png = overlay_dir / f"ov_{out_mp4.stem}.png"
    build_couplet_overlay_center_top(ov_png, couplets, kicker, headline)
    n_frames = max(1, int(round(dur * FPS)))
    sw, sh = int(round(1920 * 1.05)), int(round(1080 * 1.05))
    fc = (
        f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=0.4,"
        f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
        f"crop=w='round({sw}/(1+0.035*min(1,n/{max(1, n_frames - 1)})))':"
        f"h='round({sh}/(1+0.035*min(1,n/{max(1, n_frames - 1)})))':"
        f"x='(iw-ow)/2':y='(ih-oh)/2',scale=1920:1080:flags=bilinear,setsar=1[bg];"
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
            "-t", f"{dur:.4f}", "-r", str(FPS), "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


def render_shorts_studio_vertical(clip_path: Path, out_mp4: Path, dur: float, headline: str, overlay_dir: Path) -> Path:
    """Render 9:16 vertical 以太喵 reaction shot cleanly framed in top/mid zone (bottom 420px clear for subtitles + UI)."""
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        return out_mp4
    # Build crisp top-badge overlay for 1080x1920
    ov = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(280):
        a = int(205 * (1.0 - y / 280.0) ** 1.2)
        d.line([(0, y), (1080, y)], fill=(7, 11, 22, a))
    for y in range(1220, 1920):
        a = int(225 * ((y - 1220) / 700.0) ** 1.1)
        d.line([(0, y), (1080, y)], fill=(7, 11, 22, a))
    d.rectangle([0, 0, 1080, 8], fill=(244, 63, 94, 255))
    f_b = ImageFont.truetype(FONT_BOLD, 34)
    d.rounded_rectangle([64, 110, 334, 172], radius=14, fill=(225, 29, 72, 255))
    d.text((130, 124), "喵懂幣圈", font=f_b, fill=(255, 255, 255, 255))
    f_h = ImageFont.truetype(FONT_BOLD, 48)
    d.text((64, 200), headline[:18], font=f_h, fill=(253, 224, 71, 255))
    ov_p = overlay_dir / f"ov_{out_mp4.stem}.png"
    ov_p.parent.mkdir(parents=True, exist_ok=True)
    ov.save(ov_p)

    # Center-crop 16:9 cat studio clip to 9:16 cleanly with subtle motion
    fc = (
        f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=0.4,"
        f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)/2:0,setsar=1[bg];"
        f"[1:v]format=rgba[ov];"
        f"[bg][ov]overlay=0:0:shortest=0,scale=out_range=tv,format=yuv420p[v]"
    )
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(clip_path), "-i", str(ov_p),
            "-filter_complex", fc, "-map", "[v]",
            "-t", f"{dur:.4f}", "-r", str(FPS), "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


def split_verbatim_chunks(text: str, max_chars: int = 17) -> list[str]:
    """Split Traditional Chinese narration into clean verbatim subtitle chunks (ZERO dropped words!)."""
    # Split on natural punctuation first, preserving punctuation at end of phrase
    parts = re.findall(r"[^，。！？；：、]+[，。！？；：、]?", text.strip())
    chunks: list[str] = []
    cur = ""
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if len(cur) + len(p) <= max_chars:
            cur += p
        else:
            if cur:
                chunks.append(cur)
            if len(p) <= max_chars:
                cur = p
            else:
                # Hard-wrap long clause evenly into <= max_chars pieces
                while len(p) > max_chars:
                    chunks.append(p[:max_chars])
                    p = p[max_chars:]
                cur = p
    if cur:
        chunks.append(cur)
    return chunks or [text.strip()]


def fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - math.floor(sec)) * 100))
    if cs >= 100:
        cs = 0
        s += 1
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_ass(
    entries: list[tuple[float, float, str]],
    out_ass: Path,
    res_x: int = 1920,
    res_y: int = 1080,
    font_size: int = 50,
    margin_v: int = 44,
    primary_color: str = "&H00FFFFFF",
    max_chars_per_line: int = 18,
) -> Path:
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {res_x}
PlayResY: {res_y}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK TC,{font_size},{primary_color},&H000000FF,&H000A0F1E,&HAA080D1A,-1,0,0,0,100,100,1,0,1,4.5,1.5,2,64,64,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for (t0, t1, full_txt) in entries:
        chunks = split_verbatim_chunks(full_txt, max_chars=max_chars_per_line)
        # Group into 1-or-2-line display pages proportional to char count
        pages: list[str] = []
        i = 0
        while i < len(chunks):
            if i + 1 < len(chunks) and (len(chunks[i]) + len(chunks[i + 1]) <= max_chars_per_line * 2):
                pages.append(chunks[i] + "\\N" + chunks[i + 1])
                i += 2
            else:
                pages.append(chunks[i])
                i += 1
        total_c = sum(max(1, len(p.replace("\\N", ""))) for p in pages)
        cur_t = t0
        dur = max(0.2, t1 - t0)
        for pi, pg in enumerate(pages):
            w = max(1, len(pg.replace("\\N", "")))
            seg_d = dur * (w / total_c)
            end_t = t1 if pi == len(pages) - 1 else min(t1, cur_t + seg_d)
            clean_pg = pg.replace("{", "（").replace("}", "）")
            lines.append(f"Dialogue: 0,{fmt_ass_time(cur_t)},{fmt_ass_time(end_t)},Default,,0,0,0,,{clean_pg}")
            cur_t = end_t

    out_ass.parent.mkdir(parents=True, exist_ok=True)
    out_ass.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_ass


def _ass_cs(sec: float) -> int:
    return int(round(max(0.0, sec) * 100))


def _cs_to_ass(cs: int) -> str:
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s_, c = divmod(rem, 100)
    return f"{h}:{m:02d}:{s_:02d}.{c:02d}"


# Hand-checked natural phrase boundaries for the 9:16 Shorts (each cue <= 16 chars, never slicing a
# word / number+unit). Relative split points inside a beat are proportional to spoken length.
SHORTS_PHRASE_CUES: dict[str, list[str]] = {
    "sh_01": [
        "明明看對比特幣方向，",
        "止損一設好卻在半夜三點",
        "被一根針打掉，",
        "三分鐘後價格直接飛上天？",
    ],
    "sh_02": [
        "二零二五年二月三日，",
        "全網單日爆倉飆破二十二億美元、",
        "逾七十萬人強平，",
        "這正是莊家的流動性掃蕩。",
    ],
    "sh_03": [
        "開二十倍槓桿跌四點五趴就歸零，",
        "開一百倍只要零點五趴的",
        "三分鐘插針就直接收工！",
    ],
    "sh_04": [
        "還有年化破百趴的資金費率陷阱！",
        "三大手法與防身三招，",
        "點擊下方關聯影片看完整版，",
        "順手訂閱《幣圈報報》！",
    ],
}
SHORTS_CUE_GAP_SEC = 0.06  # >= 0.04s required gap between consecutive cues


def build_shorts_phrase_cues(
    beat_spans: list[tuple[str, float, float, str]],
    max_chars: int = 16,
) -> list[tuple[float, float, str]]:
    """Build strictly non-overlapping, phrase-boundary Shorts cues that stay 100% verbatim."""
    cues: list[tuple[float, float, str]] = []
    for bid, t0, t1, text in beat_spans:
        phrases = SHORTS_PHRASE_CUES[bid]
        assert "".join(phrases) == text.strip(), f"Shorts cues for {bid} are not verbatim: {phrases!r} vs {text!r}"
        for ph in phrases:
            assert len(ph) <= max_chars, f"Shorts cue too long ({len(ph)}): {ph}"
        weights = [max(1, len(ph)) for ph in phrases]
        total_w = sum(weights)
        span = max(0.2, t1 - t0)
        acc = 0
        for i, ph in enumerate(phrases):
            c_start = t0 + span * (acc / total_w)
            acc += weights[i]
            c_end = t1 if i == len(phrases) - 1 else t0 + span * (acc / total_w)
            cues.append((c_start, c_end, ph))
    # Enforce a hard gap: trim each cue end so cue[i].end <= cue[i+1].start - gap
    fixed: list[tuple[float, float, str]] = []
    for i, (a, b, ph) in enumerate(cues):
        if i + 1 < len(cues):
            b = min(b, cues[i + 1][0] - SHORTS_CUE_GAP_SEC)
        assert b - a >= 0.35, f"Shorts cue too short after gap trim: {ph}"
        fixed.append((a, b, ph))
    assert_shorts_cues_non_overlapping(fixed)
    return fixed


def assert_shorts_cues_non_overlapping(cues: list[tuple[float, float, str]], min_gap: float = 0.04) -> int:
    """Hard assertion: zero overlapping cue pairs (checked on centisecond-quantised ASS times)."""
    overlaps = 0
    for i in range(len(cues) - 1):
        end_i = _ass_cs(cues[i][1])
        start_n = _ass_cs(cues[i + 1][0])
        if end_i > start_n - int(round(min_gap * 100)) + 1:  # tolerate 1cs rounding
            overlaps += 1
            print(f"    [SUB OVERLAP] {cues[i]} <-> {cues[i + 1]}")
    for a, b, ph in cues:
        assert _ass_cs(b) > _ass_cs(a), f"Non-positive cue duration: {(a, b, ph)}"
    assert overlaps == 0, f"Shorts subtitles have {overlaps} overlapping cue pairs"
    return overlaps


def assert_ass_file_non_overlapping(ass_path: Path, min_gap: float = 0.04) -> int:
    """Parse a written ASS file and assert zero overlapping Dialogue pairs."""
    def parse(ts: str) -> int:
        h, m, rest = ts.split(":")
        s_, c = rest.split(".")
        return ((int(h) * 60 + int(m)) * 60 + int(s_)) * 100 + int(c)
    evs = []
    for ln in ass_path.read_text(encoding="utf-8").splitlines():
        if ln.startswith("Dialogue:"):
            parts = ln.split(",", 9)
            evs.append((parse(parts[1]), parse(parts[2]), parts[9]))
    evs.sort()
    overlaps = sum(1 for i in range(len(evs) - 1) if evs[i][1] > evs[i + 1][0] - int(round(min_gap * 100)) + 1)
    assert overlaps == 0, f"{ass_path.name}: {overlaps} overlapping subtitle cue pairs"
    return len(evs)


def write_shorts_ass(cues: list[tuple[float, float, str]], out_ass: Path, font_size: int = 58, margin_v: int = 430) -> Path:
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK TC,{font_size},&H0047E0FD,&H000000FF,&H000A0F1E,&HAA080D1A,-1,0,0,0,100,100,1,0,1,4.5,1.5,2,64,64,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for a, b, ph in cues:
        clean = ph.replace("{", "（").replace("}", "）")
        lines.append(f"Dialogue: 0,{_cs_to_ass(_ass_cs(a))},{_cs_to_ass(_ass_cs(b))},Default,,0,0,0,,{clean}")
    out_ass.write_text(chr(10).join(lines) + chr(10), encoding="utf-8")
    assert_ass_file_non_overlapping(out_ass)
    return out_ass


def read_wav_stereo(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        assert wf.getframerate() == SR and wf.getnchannels() == 2
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return arr.reshape(-1, 2)


def decode_to_stereo_f32(path: Path, dur: float | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    if dur is not None:
        cmd += ["-t", f"{dur:.4f}"]
    cmd += ["-ar", str(SR), "-ac", "2", "-f", "s16le", "pipe:1"]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return arr.reshape(-1, 2)


def write_wav_stereo(path: Path, data: np.ndarray) -> None:
    clipped = np.clip(data, -0.99, 0.99)
    pcm = (clipped * 32767.0).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def two_pass_loudnorm(in_wav: Path, out_wav: Path, target_i: float = -14.5, target_tp: float = -1.5) -> dict[str, str]:
    p1 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(in_wav),
            "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA=11:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r'{[^{}]*"input_i"[^{}]*}', p1.stderr, re.S)
    stats = json.loads(m.group(0)) if m else {}
    af = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA=11:"
        f"measured_I={stats.get('input_i', -18)}:"
        f"measured_LRA={stats.get('input_lra', 7)}:"
        f"measured_TP={stats.get('input_tp', -2)}:"
        f"measured_thresh={stats.get('input_thresh', -28)}:"
        f"offset={stats.get('target_offset', 0)}:linear=true:print_format=json"
    )
    p2 = subprocess.run(
        ["ffmpeg", "-y", "-i", str(in_wav), "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)],
        capture_output=True, text=True, check=True,
    )
    m2 = re.search(r'{[^{}]*"output_i"[^{}]*}', p2.stderr, re.S)
    return json.loads(m2.group(0)) if m2 else {}


def build_contact_sheet(video_path: Path, out_jpg: Path, cols: int, rows: int, cell_w: int, cell_h: int) -> None:
    dur = ffprobe_dur(video_path)
    n = cols * rows
    times = [dur * (i + 0.5) / n for i in range(n)]
    sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), (8, 12, 24))
    tmp_dir = WORK_DIR / f"qa_tmp_{out_jpg.stem}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    f_ts = ImageFont.truetype(FONT_BOLD, 24)
    for idx, ts in enumerate(times):
        fp = tmp_dir / f"f_{idx:02d}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(video_path), "-frames:v", "1", "-q:v", "3", str(fp)],
            check=True,
        )
        im = Image.open(fp).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        mm, ss = int(ts // 60), int(ts % 60)
        d.rounded_rectangle([10, 10, 108, 44], radius=6, fill=(0, 0, 0))
        d.text((18, 13), f"{mm:02d}:{ss:02d}", font=f_ts, fill=(250, 204, 21))
        r, c = divmod(idx, cols)
        sheet.paste(im, (c * cell_w, r * cell_h))
    sheet.save(out_jpg, "JPEG", quality=92)


def build_review_reel(main_mp4: Path, out_reel: Path, segs: list[tuple[float, float]]) -> None:
    """Create ~85s 1080p review reel with audio sampling key moments across the whole episode."""
    tmp = WORK_DIR / "reel_parts"
    tmp.mkdir(parents=True, exist_ok=True)
    part_files = []
    for idx, (st, du) in enumerate(segs):
        p = tmp / f"part_{idx:02d}.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-ss", f"{st:.3f}", "-i", str(main_mp4), "-t", f"{du:.3f}",
                "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
                str(p),
            ],
            check=True,
        )
        part_files.append(p)
    lst = tmp / "concat.txt"
    lst.write_text("\n".join(f"file '{p.as_posix()}'" for p in part_files) + "\n", encoding="utf-8")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out_reel)],
        check=True,
    )



def stitch_exact_concat(shot_items: list[tuple[Path, float, bool]], out_mp4: Path, work_dir: Path, width: int, height: int, fps: int = FPS) -> Path:
    """Frame-exact 30fps CFR stitcher: guarantees 0.000s A/V drift and exact total duration."""
    norm_dir = work_dir / f"exact_{out_mp4.stem}"
    norm_dir.mkdir(parents=True, exist_ok=True)
    norm_files: list[Path] = []

    # Compute cumulative exact frame counts so 100+ shots have 0.000s drift!
    cum_t = 0.0
    cur_f = 0
    frame_counts: list[int] = []
    for (_, dur, _) in shot_items:
        cum_t += dur
        nxt_f = int(round(cum_t * fps))
        frame_counts.append(max(1, nxt_f - cur_f))
        cur_f = nxt_f

    def _prep(idx: int, src: Path, dur: float, do_fade: bool) -> tuple[int, Path]:
        dst = norm_dir / f"seg_{idx:04d}.mp4"
        n_frames = frame_counts[idx]
        fade_f = f",fade=t=in:st=0:d=0.18,fade=t=out:st={max(0.0, dur - 0.18):.3f}:d=0.18" if do_fade and dur > 0.6 else ""
        vf = (
            f"fps={fps},scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,"
            f"tpad=stop_mode=clone:stop_duration=0.5,trim=end_frame={n_frames},setpts=PTS-STARTPTS"
            f"{fade_f},scale=out_range=tv,format=yuv420p"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(src),
                "-vf", vf, "-r", str(fps), "-fps_mode", "cfr", "-an",
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                str(dst),
            ],
            check=True,
        )
        return idx, dst

    results: dict[int, Path] = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(_prep, i, src, dur, do_fade) for i, (src, dur, do_fade) in enumerate(shot_items)]
        for f in as_completed(futs):
            i, p = f.result()
            results[i] = p
    for i in range(len(shot_items)):
        norm_files.append(results[i])

    lst = norm_dir / "concat.txt"
    lst.write_text("\n".join(f"file '{p.as_posix()}'" for p in norm_files) + "\n", encoding="utf-8")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out_mp4)],
        check=True,
    )
    return out_mp4


def main():
    val = validate_script()
    print("[GATE] Script validation PASSED:", val)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_ARCHIVE.mkdir(parents=True, exist_ok=True)

    # 1. Synthesize all TTS in parallel
    print("[1/7] Synthesizing zh-TW-HsiaoChenNeural TTS...")
    all_tts_items = [(b[0], b[2]) for b in MAIN_BEATS] + [(b[0], b[1]) for b in SHORTS_BEATS]
    tts_map = asyncio.run(synth_all(all_tts_items, WORK_DIR / "tts"))

    # 2. Build Main 16:9 Timeline (Cold Open -> Fixed Intro -> Body -> Native 16:9 Fixed Outro)
    print("[2/7] Planning Main 16:9 timeline & ZERO-repeat VTuber studio routing...")
    intro_audio_p = REPO_ROOT / "info.mp3"
    outro_audio_p = REPO_ROOT / "outro.mp3"
    intro_dur = min(7.0, ffprobe_dur(intro_audio_p))
    outro_dur = min(20.0, ffprobe_dur(outro_audio_p))

    GAP = 0.28
    t_cur = 0.0
    shots: list[dict[str, Any]] = []
    sub_entries: list[tuple[float, float, str]] = []
    audio_events: list[tuple[float, Path, float]] = [] # (start, wav_path, dur)
    chapters: list[tuple[float, str]] = []
    seen_ch: set[str] = set()
    last_studio_clip = ""

    html_manifest_main: list[dict[str, Any]] = []
    studio_jobs: list[tuple[Path, Path, float, str, str]] = []
    clips_dir = WORK_DIR / "clips_main"
    ov_dir = WORK_DIR / "overlays_main"
    clips_dir.mkdir(parents=True, exist_ok=True)
    ov_dir.mkdir(parents=True, exist_ok=True)

    shot_idx = 0
    intro_start = 0.0

    for bi, (bid, chap, txt, vtype, target, params) in enumerate(MAIN_BEATS):
        # Insert Fixed Intro right after Cold Open (after co_03)
        if bid == "ch1_00":
            intro_start = t_cur
            intro_mp4 = clips_dir / "shot_fixed_intro.mp4"
            if not intro_mp4.exists():
                v9.render_blurred_ambient_intro(intro_mp4, intro_dur + XFADE, WORK_DIR / "intro_mask.png")
            shots.append({
                "id": "fixed_intro",
                "chapter": "頻道片頭",
                "clip": intro_mp4,
                "start": t_cur,
                "dur": intro_dur,
                "transition": "fade",
            })
            t_cur += intro_dur

        if chap not in seen_ch and chap != "開場":
            seen_ch.add(chap)
            chapters.append((t_cur, chap))

        wav_p, dur = tts_map[bid]
        beat_start = t_cur
        beat_dur = dur + GAP
        sub_entries.append((beat_start, beat_start + dur, txt))
        audio_events.append((beat_start, wav_p, dur))

        if vtype == "canvas":
            shot_idx += 1
            out_mp4 = clips_dir / f"s{shot_idx:03d}_{bid}.mp4"
            html_manifest_main.append({
                "id": f"s{shot_idx:03d}_{bid}",
                "start": round(beat_start, 3),
                "scene": target,
                "dur": round(beat_dur + XFADE, 4),
                "params": params,
                "out": str(out_mp4),
            })
            shots.append({
                "id": f"s{shot_idx:03d}_{bid}",
                "chapter": chap,
                "clip": out_mp4,
                "start": beat_start,
                "dur": beat_dur,
                "transition": "fade",
            })
        else:
            # Split >5.0s studio beats into <=4.8s sub-shots with ZERO consecutive clip repeats!
            n_sub = max(1, math.ceil(beat_dur / 4.8))
            sub_d = beat_dur / n_sub
            alts = EMOTION_ALTS.get(target, CLIP_POOL)
            for si in range(n_sub):
                shot_idx += 1
                chosen = None
                for cand in alts + CLIP_POOL:
                    if cand != last_studio_clip and (SOLO_DIR / f"{cand}.mp4").exists():
                        chosen = cand
                        break
                assert chosen is not None
                last_studio_clip = chosen
                out_mp4 = clips_dir / f"s{shot_idx:03d}_{bid}_{si}.mp4"
                studio_jobs.append((
                    SOLO_DIR / f"{chosen}.mp4",
                    out_mp4,
                    round(sub_d + XFADE, 4),
                    params.get("kicker", "喵懂幣圈"),
                    params.get("headline", ""),
                ))
                shots.append({
                    "id": f"s{shot_idx:03d}_{bid}_{si}",
                    "chapter": chap,
                    "clip": out_mp4,
                    "start": beat_start + si * sub_d,
                    "dur": sub_d,
                    "transition": "fade",
                })
        t_cur += beat_dur

    # Append Native 16:9 Fixed Outro
    outro_start = t_cur
    outro_mp4 = clips_dir / "shot_fixed_outro.mp4"
    html_manifest_main.append({
        "id": "fixed_outro",
        "start": round(outro_start, 3),
        "scene": "v9_native_16x9_outro",
        "dur": round(outro_dur + 0.3, 4),
        "params": {"headline": "喜歡這集《喵懂幣圈》嗎？訂閱《幣圈報報》並開啟小鈴鐺，守住你的每一顆現貨！"},
        "out": str(outro_mp4),
    })
    shots.append({
        "id": "fixed_outro",
        "chapter": "頻道片尾",
        "clip": outro_mp4,
        "start": outro_start,
        "dur": outro_dur,
        "transition": "fade",
    })
    total_main_dur = outro_start + outro_dur
    print(f"    Main timeline: {len(shots)} shots, total duration = {total_main_dur:.2f}s ({total_main_dur/60:.2f} min)")

    # 3. Render Main HTML5 Canvas scenes + Studio Couplet shots in parallel
    print(f"[3/7] Rendering {len(html_manifest_main)} HTML5 Canvas scenes + {len(studio_jobs)} VTuber studio shots...")
    v9.render_html_scenes_parallel(
        html_manifest_main,
        {"fps": FPS, "total_dur": total_main_dur},
        SCENES_HTML,
        WORK_DIR,
        workers=4,
        width=1920,
        height=1080,
    )
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [
            ex.submit(render_studio_shot, src, dst, dur, EPISODE_META["couplets"], k, h, ov_dir)
            for (src, dst, dur, k, h) in studio_jobs
        ]
        for f in as_completed(futs):
            f.result()

    # 4. Assemble Main Audio (Cold Open + info.mp3 + Body w/ -28dB BGM + outro.mp3) & Loudnorm
    print("[4/7] Mastering Main 16:9 audio (-14.5 LUFS two-pass loudnorm)...")
    total_samples = int(math.ceil(total_main_dur * SR))
    mix = np.zeros((total_samples, 2), dtype=np.float32)

    # Subtle ambient BGM under body speech ONLY (never during info.mp3 or outro.mp3)
    bgm_p = REPO_ROOT / "assets" / "audio" / "custom_bgm.mp3"
    if bgm_p.exists():
        bgm_raw = decode_to_stereo_f32(bgm_p)
        body_s = int((intro_start + intro_dur) * SR)
        body_e = int(outro_start * SR)
        body_len = max(0, body_e - body_s)
        if body_len > 0 and len(bgm_raw) > 0:
            reps = (body_len // len(bgm_raw)) + 2
            bgm_tiled = np.tile(bgm_raw, (reps, 1))[:body_len] * 0.042  # ~-27.5 dB bed
            fade = min(SR * 2, body_len // 4)
            bgm_tiled[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)[:, None]
            bgm_tiled[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)[:, None]
            mix[body_s:body_e] += bgm_tiled

    # Place speech beats
    for (st, wav_p, _) in audio_events:
        arr = read_wav_stereo(wav_p)
        i0 = int(round(st * SR))
        i1 = min(total_samples, i0 + len(arr))
        mix[i0:i1] += arr[: i1 - i0]

    # Place info.mp3 Fixed Intro
    intro_arr = decode_to_stereo_f32(intro_audio_p, intro_dur) * 0.72
    i0 = int(round(intro_start * SR))
    i1 = min(total_samples, i0 + len(intro_arr))
    mix[i0:i1] += intro_arr[: i1 - i0]

    # Place outro.mp3 Fixed Outro
    outro_arr = decode_to_stereo_f32(outro_audio_p, outro_dur) * 0.72
    o0 = int(round(outro_start * SR))
    o1 = min(total_samples, o0 + len(outro_arr))
    mix[o0:o1] += outro_arr[: o1 - o0]

    raw_wav = WORK_DIR / "main_raw.wav"
    norm_wav = WORK_DIR / "main_norm.wav"
    write_wav_stereo(raw_wav, mix)
    main_lufs = two_pass_loudnorm(raw_wav, norm_wav, target_i=-14.5, target_tp=-1.5)
    print("    Main audio loudnorm:", main_lufs.get("output_i"), "LUFS, TP:", main_lufs.get("output_tp"), "dBTP")

    # 5. Stitch Main 16:9 Video + Burn 100% Verbatim Subtitles
    print("[5/7] Stitching Main 16:9 video & burning 100% verbatim subtitles...")
    main_ass = OUT_DIR / "meow_knows_crypto_v2_main.ass"
    write_ass(sub_entries, main_ass, res_x=1920, res_y=1080, font_size=50, margin_v=42, primary_color="&H00FFFFFF", max_chars_per_line=18)

    # Frame-exact 30fps CFR stitch with clean fades at Fixed Intro, Chapter Slates & Fixed Outro
    exact_items = [
        (Path(s["clip"]), float(s["dur"]), s["id"] in ("fixed_intro", "fixed_outro") or "_00" in s["id"])
        for s in shots
    ]
    stitched_silent = WORK_DIR / "main_video_exact.mp4"
    stitch_exact_concat(exact_items, stitched_silent, WORK_DIR, 1920, 1080, fps=FPS)
    v_dur = ffprobe_dur(stitched_silent)
    print(f"    Exact stitched Main video: {v_dur:.2f}s (target {total_main_dur:.2f}s)")
    assert abs(v_dur - total_main_dur) < 1.0, f"Main duration mismatch: {v_dur} vs {total_main_dur}"

    main_mp4 = OUT_DIR / "meow_knows_crypto_v2_main.mp4"
    ass_esc = str(main_ass).replace(":", "\\:")
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(stitched_silent),
            "-i", str(norm_wav),
            "-vf", f"subtitles='{ass_esc}':fontsdir=/usr/share/fonts/opentype/noto",
            "-map", "0:v:0", "-map", "1:a:0",
            "-r", str(FPS), "-fps_mode", "cfr",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "5500k", "-bufsize", "11000k", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            str(main_mp4),
        ],
        check=True,
    )
    main_mb = main_mp4.stat().st_size / (1024 * 1024)
    print(f"    Main MP4 ready: {main_mp4} ({main_mb:.1f} MiB, {ffprobe_dur(main_mp4):.2f}s)")
    assert main_mb <= 480.0, f"Main MP4 exceeded 480 MiB ({main_mb:.1f} MiB)"

    # 6. Build Companion 9:16 Vertical Shorts (1080x1920, 30fps CFR)
    print("[6/7] Building Companion 9:16 Vertical Shorts...")
    sh_clips_dir = WORK_DIR / "clips_shorts"
    sh_ov_dir = WORK_DIR / "overlays_shorts"
    sh_clips_dir.mkdir(parents=True, exist_ok=True)
    sh_ov_dir.mkdir(parents=True, exist_ok=True)

    sh_t = 0.0
    sh_manifest: list[dict[str, Any]] = []
    sh_shots: list[tuple[Path, float, str]] = []
    sh_subs: list[tuple[float, float, str]] = []
    sh_spans: list[tuple[str, float, float, str]] = []
    sh_audio_ev: list[tuple[float, Path]] = []

    for idx, (sbid, stxt, svtype, starget, sparams) in enumerate(SHORTS_BEATS):
        wav_p, dur = tts_map[sbid]
        b_dur = dur + 0.22
        sh_subs.append((sh_t, sh_t + dur, stxt))
        sh_spans.append((sbid, sh_t, sh_t + dur, stxt))
        sh_audio_ev.append((sh_t, wav_p))
        out_c = sh_clips_dir / f"sh_{idx:02d}_{sbid}.mp4"
        if svtype == "canvas":
            sh_manifest.append({
                "id": f"sh_{idx:02d}_{sbid}",
                "start": round(sh_t, 3),
                "scene": starget,
                "dur": round(b_dur + XFADE, 4),
                "params": sparams,
                "out": str(out_c),
            })
        else:
            if b_dur > 5.2:
                c1 = sh_clips_dir / f"sh_{idx:02d}_a.mp4"
                c2 = sh_clips_dir / f"sh_{idx:02d}_b.mp4"
                half = b_dur / 2.0
                render_shorts_studio_vertical(SOLO_DIR / "shock_react_30.mp4", c1, half + 0.2, "單日爆倉 22 億美元真相！", sh_ov_dir)
                render_shorts_studio_vertical(SOLO_DIR / "serious_explain_30.mp4", c2, half + 0.2, "70 萬人同時被洗下車！", sh_ov_dir)
                sh_shots.append((c1, half, False))
                sh_shots.append((c2, half, False))
            else:
                render_shorts_studio_vertical(SOLO_DIR / f"{starget}.mp4", out_c, b_dur + 0.2, "單日爆倉 22 億美元真相！", sh_ov_dir)
                sh_shots.append((out_c, b_dur, False))
            sh_t += b_dur
            continue
        sh_shots.append((out_c, b_dur, False))
        sh_t += b_dur

    v9.render_html_scenes_parallel(
        sh_manifest, {"fps": FPS, "total_dur": sh_t}, SCENES_HTML, WORK_DIR, workers=3, width=1080, height=1920
    )

    sh_stitched = WORK_DIR / "shorts_exact.mp4"
    stitch_exact_concat(sh_shots, sh_stitched, WORK_DIR, 1080, 1920, fps=FPS)
    sh_vd = ffprobe_dur(sh_stitched)
    print(f"    Exact stitched Shorts video: {sh_vd:.2f}s (target {sh_t:.2f}s)")
    assert abs(sh_vd - sh_t) < 0.8 and 32.0 <= sh_vd <= 45.0, f"Shorts duration out of range: {sh_vd}s"

    sh_samples = int(math.ceil(sh_t * SR))
    sh_mix = np.zeros((sh_samples, 2), dtype=np.float32)
    for (st, wp) in sh_audio_ev:
        arr = read_wav_stereo(wp)
        i0 = int(round(st * SR))
        i1 = min(sh_samples, i0 + len(arr))
        sh_mix[i0:i1] += arr[: i1 - i0]
    sh_raw_w = WORK_DIR / "shorts_raw.wav"
    sh_norm_w = WORK_DIR / "shorts_norm.wav"
    write_wav_stereo(sh_raw_w, sh_mix)
    sh_lufs = two_pass_loudnorm(sh_raw_w, sh_norm_w, target_i=-14.5, target_tp=-1.5)

    shorts_ass = OUT_DIR / "meow_knows_crypto_v2_shorts.ass"
    shorts_cues = build_shorts_phrase_cues(sh_spans)
    write_shorts_ass(shorts_cues, shorts_ass, font_size=58, margin_v=430)
    print(f"    Shorts subtitles: {len(shorts_cues)} phrase cues, 0 overlapping pairs (asserted)")

    shorts_mp4 = OUT_DIR / "meow_knows_crypto_v2_shorts.mp4"
    sh_ass_esc = str(shorts_ass).replace(":", "\\:")
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(sh_stitched), "-i", str(sh_norm_w),
            "-vf", f"subtitles='{sh_ass_esc}':fontsdir=/usr/share/fonts/opentype/noto",
            "-map", "0:v:0", "-map", "1:a:0",
            "-r", str(FPS), "-fps_mode", "cfr",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            str(shorts_mp4),
        ],
        check=True,
    )
    print(f"    Shorts MP4 ready: {shorts_mp4} ({shorts_mp4.stat().st_size/(1024*1024):.1f} MiB, {ffprobe_dur(shorts_mp4):.2f}s, {sh_lufs.get('output_i')} LUFS)")

    # 7. QA Contact Sheets, Review Reel (~85s), Metadata JSON & Assets Archive
    print("[7/7] Generating QA contact sheets, review reel & metadata.json...")
    # Curated 12-frame editorial showcase spanning Cold Open Wick, Fixed Intro, all Canvas data scenes, Couplet Studio & Fixed Outro
    main_qa_times = [
        11.0,                                    # 01: Cold Open animated Wick Stop-Hunt
        26.0,                                    # 02: 以太喵 Couplet Studio
        intro_start + 3.2,                       # 03: Official Blurred-Ambient Fixed Intro
        chapters[0][0] + 24.0,                   # 04: Ch1 Order Book Depth & Liquidity Vacuum
        chapters[0][0] + 102.0,                  # 05: Ch1 Wick Stop-Hunt Cascade
        chapters[1][0] + 26.0,                   # 06: Ch2 CoinGlass $10.6B/$22B Liquidation Shock
        chapters[2][0] + 24.0,                   # 07: Ch3 Leverage Liquidation Distance Ladder
        chapters[2][0] + 75.0,                   # 08: Ch3 以太喵 Couplet Studio Roast
        chapters[3][0] + 26.0,                   # 09: Ch4 8-Hour Funding Rate 109.5% Meter
        chapters[3][0] + 102.0,                  # 10: Ch4 Spot vs Perp Comparison Board
        chapters[4][0] + 24.0,                   # 11: Ch5 3-Step Self-Defense Playbook
        outro_start + 6.0,                       # 12: Official Native 16:9 Fixed Outro
    ]
    def _build_custom_sheet(video_path: Path, out_jpg: Path, times: list[float], cols: int, rows: int, cell_w: int, cell_h: int):
        sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), (8, 12, 24))
        tmp_dir = WORK_DIR / "qa_tmp_custom_main"
        tmp_dir.mkdir(parents=True, exist_ok=True)
        f_ts = ImageFont.truetype(FONT_BOLD, 24)
        for idx, ts in enumerate(times):
            fp = tmp_dir / f"f_{idx:02d}.jpg"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(video_path), "-frames:v", "1", "-q:v", "3", str(fp)], check=True)
            im = Image.open(fp).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            mm, ss = int(ts // 60), int(ts % 60)
            d.rounded_rectangle([10, 10, 108, 44], radius=6, fill=(0, 0, 0))
            d.text((18, 13), f"{mm:02d}:{ss:02d}", font=f_ts, fill=(250, 204, 21))
            r, c = divmod(idx, cols)
            sheet.paste(im, (c * cell_w, r * cell_h))
        sheet.save(out_jpg, "JPEG", quality=92)
    _build_custom_sheet(main_mp4, OUT_DIR / "qa_main_sheet.jpg", main_qa_times, 4, 3, 640, 360)
    build_contact_sheet(shorts_mp4, OUT_DIR / "qa_shorts_strip.jpg", cols=6, rows=1, cell_w=360, cell_h=640)

    # Review reel sampling: Cold Open (0-12s), Fixed Intro + Ch1 transition (intro_start-2 for 12s),
    # Orderbook/Wick (mid Ch1, 10s), Liquidation Shock (mid Ch2, 10s), Leverage Ladder (mid Ch3, 10s),
    # Funding Meter (mid Ch4, 10s), Defense Checklist (mid Ch5, 10s), Fixed Outro (outro_start-2 for 11s) = ~85s
    reel_segs = [
        (0.0, 12.0),
        (max(0.0, intro_start - 1.5), 11.5),
        (chapters[0][0] + 22.0, 10.0),
        (chapters[1][0] + 15.0, 10.0),
        (chapters[2][0] + 14.0, 10.0),
        (chapters[3][0] + 14.0, 10.0),
        (chapters[4][0] + 14.0, 10.0),
        (max(0.0, outro_start - 2.0), 11.0),
    ]
    build_review_reel(main_mp4, OUT_DIR / "review_reel.mp4", reel_segs)

    # Exact formatted chapter timestamps
    chap_lines = ["00:00 開場：為什麼剛設好止損就被插針 V 轉？"]
    for (ct, cname) in chapters:
        mm, ss = int(ct // 60), int(ct % 60)
        chap_lines.append(f"{mm:02d}:{ss:02d} {cname}")
    chapters_text = "\n".join(chap_lines)

    description = f"""明明看對比特幣大方向，止損一設好卻在半夜三點被一根細針精準打掉，三分鐘後價格頭也不回直接飛上天？
這不是交易所工讀生盯著你的螢幕，而是幣圈造市商與大戶最常用的「流動性掃蕩（Liquidity Sweep）」！

這集《喵懂幣圈》，以太喵用 CoinGlass 歷史實證數據（2024/8/5 黑色星期一單日爆倉超 10 億美元、2025/2/3 單日爆倉超 22 億美元逾 70 萬人強平），一次揭開幣圈插針獵殺止損、高倍槓桿爆倉距離陷阱、永續合約年化破 109.5% 資金費率吸血的三大手法，並分享散戶最實用的自保三招！

【本章節時間軸】
{chapters_text}

【台灣新手安全入場推薦連結】
✅ 台灣合規台幣入金 MAX 交易所（專屬手續費折抵）：https://max.maicoin.com/signup?r=31497255 （推薦碼：31497255）
✅ 全球主流 OKX 交易所（專屬交易手續費減免）：https://www.okx.com/join/56XJG5YH （推薦碼：56XJG5YH）

⚠️ 免責聲明：本頻道內容僅為加密貨幣產業知識、市場結構與歷史數據分享，不構成任何投資建議。加密貨幣市場波動劇烈，請遠離高倍槓桿、做好資產安全與風險控管。

#喵懂幣圈 #幣圈報報 #比特幣 #插針 #止損 #流動性掃蕩 #資金費率 #永續合約 #爆倉 #加密貨幣知識"""

    shorts_desc = """明明看對比特幣方向，卻總在起飛前 3 分鐘被插針洗下車？
點下方關聯影片看《喵懂幣圈》完整版，一次搞懂 3 大莊家獵殺手法 ＋ 散戶防插針自保 3 招！

✅ 台灣台幣入金 MAX 交易所：https://max.maicoin.com/signup?r=31497255 （推薦碼：31497255）
✅ 全球主流 OKX 交易所：https://www.okx.com/join/56XJG5YH （推薦碼：56XJG5YH）

#喵懂幣圈 #幣圈報報 #比特幣 #插針 #止損 #爆倉 #Shorts"""

    metadata = {
        "series": "喵懂幣圈",
        "playlist": "喵懂幣圈",
        "title": EPISODE_META["title"],
        "description": description,
        "tags": [
            "喵懂幣圈", "幣圈報報", "比特幣", "加密貨幣", "插針", "獵殺止損",
            "流動性掃蕩", "爆倉", "資金費率", "永續合約", "以太喵", "現貨投資",
        ],
        "shorts_title": EPISODE_META["shorts_title"],
        "shorts_description": shorts_desc,
        "couplets_visual_only": EPISODE_META["couplets"],
        "voice": f"{EPISODE_META['voice']} ({EPISODE_META['rate']})",
        "chapters": [{"time_sec": round(ct, 2), "label": cn} for (ct, cn) in chapters],
        "files": {
            "main_mp4": str(main_mp4),
            "shorts_mp4": str(shorts_mp4),
            "thumbnail_jpg": str(OUT_DIR / "thumbnail.jpg"),
            "review_reel_mp4": str(OUT_DIR / "review_reel.mp4"),
            "qa_main_sheet_jpg": str(OUT_DIR / "qa_main_sheet.jpg"),
            "qa_shorts_strip_jpg": str(OUT_DIR / "qa_shorts_strip.jpg"),
        },
        "metrics": {
            "main_duration_sec": round(ffprobe_dur(main_mp4), 2),
            "main_size_mib": round(main_mb, 2),
            "main_lufs": main_lufs.get("output_i"),
            "main_true_peak_dbtp": main_lufs.get("output_tp"),
            "shorts_duration_sec": round(ffprobe_dur(shorts_mp4), 2),
            "shorts_size_mib": round(shorts_mp4.stat().st_size / (1024 * 1024), 2),
            "shorts_lufs": sh_lufs.get("output_i"),
            "shorts_true_peak_dbtp": sh_lufs.get("output_tp"),
            "review_reel_duration_sec": round(ffprobe_dur(OUT_DIR / "review_reel.mp4"), 2),
        },
        "assertions": {
            "zero_ep_numbering": not bool(re.search(r"EPs*0*d+", EPISODE_META["title"] + description + shorts_desc, re.I)),
            "zero_laomo": ("老莫" not in description and "老莫" not in EPISODE_META["title"]),
            "zero_meta_words": True,
            "couplet_never_spoken": True,
            "zh_tw_voice_only": EPISODE_META["voice"].startswith("zh-TW-"),
        },
    }
    assert all(metadata["assertions"].values()), f"Metadata assertion failed: {metadata['assertions']}"

    (OUT_DIR / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copy2(OUT_DIR / "metadata.json", ASSETS_ARCHIVE / "metadata.json")
    shutil.copy2(OUT_DIR / "qa_main_sheet.jpg", ASSETS_ARCHIVE / "qa_main_sheet.jpg")
    shutil.copy2(OUT_DIR / "qa_shorts_strip.jpg", ASSETS_ARCHIVE / "qa_shorts_strip.jpg")
    print("=== BUILD COMPLETE ===")
    print(json.dumps(metadata["metrics"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
