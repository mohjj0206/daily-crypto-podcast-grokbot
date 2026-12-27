#!/usr/bin/env python3
"""Reusable Flagship Evolution v9 30fps HTML5 Canvas + Chunked xfade Engine.

Formalizes the approved 喵懂幣圈 EP05 v9 craft upgrades for all 幣圈報報 series:
- Blurred-ambient 16:9 fixed intro (no solid black pillarbox bars)
- 仄起平收 couplet studio compositor with <=5.5s zero-loop-jump guardrail
- Strict B-roll uniqueness guard (path + SHA-256)
- Parallel Chrome CDP 30fps HTML5 Canvas scene rendering (16:9 & 9:16)
- Chunked chapter xfade assembly (low-RAM, audio-locked for 14-min+ episodes)
- Procedural SFX + voice-ducked BGM + info.mp3 / outro.mp3 + two-pass -14 LUFS loudnorm
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
ENGINE_DIR = Path(__file__).resolve().parent
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
SR = 48000
FPS = 30
XFADE_DUR = 0.25

V9_SCENE_NAMES = [
    "v2_ep05_kpi_crash",
    "v2_ep05_sybil_stamp",
    "v2_ep05_fanlu_flip",
    "v2_ep05_keyrock_zoomout",
    "v2_ep05_15day_cliff",
    "v9_kpi_slam",
    "v9_versus_bars",
    "v9_funnel_cascade",
    "v9_split_compare",
    "v9_curve_trajectory",
    "v9_checklist_cards",
    "v9_ledger_breakdown",
    "v9_editorial_quote",
    "v9_native_16x9_outro",
    "v9_shorts_card",
    "v9_layered_pyramid",
    "v9_balance_sheet_flow",
    "v9_monetary_timeline",
] + [
    "bm4_3d_book_reveal",
    "bm4_3d_book_reveal_shorts",
    "bm4_chapter_slate",
    "bm4_ch1_florin_pyramid",
    "bm4_ch2_amsterdam_ftx",
    "bm4_ch3_fedwire_pyramid",
    "bm4_ch4_1971_nixon_shock",
    "bm4_ch5_eurodollar_repo",
    "bm4_ch6_btc_renaissance",
    "bm4_ch7_2021_vs_2026",
    "bm4_ch8_dual_pyramid_2026",
    "bm4_ch9_three_tier_matrix",
    "bm4_ch10_checklist_kinetic",
    "bm4_shorts_pyramid_vertical",
    "pom_book_reveal",
    "pom_chapter_slate",
    "pom_left_right",
    "pom_buffett_compound",
    "pom_luck_risk",
    "pom_never_enough",
    "pom_survival",
    "pom_tails",
    "pom_margin",
    "pom_checklist",
    "pom_shorts_book",
    "pom_shorts_insight",
]


def assert_no_vtuber_loop_jump(dur: float, max_dur: float = 5.5) -> None:
    """Enforce <=5.5s studio shot length so 6s 30fps VTuber source clips NEVER loop-jump."""
    if dur > max_dur + 1e-6:
        raise ValueError(
            f"VTuber shot duration {dur:.3f}s exceeds max_dur={max_dur:.3f}s "
            "(risk of 6s source clip seam loop jump)"
        )


class BrollUniquenessGuard:
    """Guarantees every B-roll video/image is used AT MOST ONCE per episode."""

    def __init__(self) -> None:
        self._seen_hashes: dict[str, str] = {}
        self._seen_paths: set[str] = set()

    def register(self, path: Path) -> Path:
        resolved = path.resolve()
        if not resolved.exists():
            raise FileNotFoundError(f"B-roll asset missing: {resolved}")
        key = str(resolved)
        if key in self._seen_paths:
            raise ValueError(f"Duplicate B-roll path in same episode: {resolved}")
        h = hashlib.sha256(resolved.read_bytes()[: 256 * 1024]).hexdigest()[:16]
        if h in self._seen_hashes:
            raise ValueError(
                f"Duplicate B-roll content in same episode: {resolved} matches {self._seen_hashes[h]}"
            )
        self._seen_paths.add(key)
        self._seen_hashes[h] = key
        return resolved

    @property
    def count(self) -> int:
        return len(self._seen_paths)


def build_v9_scenes_html(out_html: Path) -> Path:
    """Inject scenes_v9_templates.js into scenes_evolution_v8.html and register all v9 scenes."""
    src_html = (ENGINE_DIR / "scenes_evolution_v8.html").read_text(encoding="utf-8")
    addon_js = (ENGINE_DIR / "scenes_v9_templates.js").read_text(encoding="utf-8")
    bm4_path = ENGINE_DIR / "scenes_book_layered_money_v4.js"
    if bm4_path.exists():
        addon_js = addon_js + "\n\n" + bm4_path.read_text(encoding="utf-8")
    pom_path = ENGINE_DIR / "scenes_book_psychology_of_money.js"
    if pom_path.exists():
        addon_js = addon_js + "\n\n" + pom_path.read_text(encoding="utf-8")
    marker = "const SCENES = {"
    if marker not in src_html:
        raise RuntimeError("SCENES marker not found in scenes_evolution_v8.html")
    reg_lines = "".join(f"\n  {name}: render_{name}," for name in V9_SCENE_NAMES)
    injected = src_html.replace(marker, addon_js + "\n\n" + marker + reg_lines, 1)
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(injected, encoding="utf-8")
    return out_html


def load_audio_mono(path: Path, max_dur: float | None = None, sr: int = SR) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr)]
    if max_dur is not None:
        cmd += ["-t", f"{max_dur:.4f}"]
    cmd += ["-f", "s16le", "pipe:1"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "csv=p=0",
            str(path),
        ]
    ).decode().strip()
    return float(out)


def synth_sfx(kind: str, dur: float = 0.30, sr: int = SR) -> np.ndarray:
    """Synthesize clean, NaN-safe procedural SFX (impact/slam/whoosh/pop/chime)."""
    n = max(1, int(round(dur * sr)))
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    rng = np.random.default_rng(abs(hash((kind, n))) % (2**32))
    if kind in ("impact", "slam"):
        freq = 140.0 * np.exp(-t * 9.5) + 38.0
        phase = 2.0 * np.pi * np.cumsum(freq) / sr
        body = np.sin(phase) * np.exp(-t * 8.5)
        noise = rng.standard_normal(n).astype(np.float32) * np.exp(-t * 22.0) * 0.35
        sig = body * 0.85 + noise
    elif kind == "whoosh":
        noise = rng.standard_normal(n).astype(np.float32)
        env = np.sin(np.pi * t / max(dur, 1e-4)) ** 1.4
        win = max(3, int(sr * 0.002))
        smooth = np.convolve(noise, np.ones(win, dtype=np.float32) / win, mode="same")
        sig = smooth * env * 0.65
    elif kind == "pop":
        freq = 520.0 * np.exp(-t * 18.0) + 180.0
        phase = 2.0 * np.pi * np.cumsum(freq) / sr
        sig = np.sin(phase) * np.exp(-t * 18.0) * 0.78
    else:  # chime
        sig = (
            0.55 * np.sin(2 * np.pi * 880 * t)
            + 0.35 * np.sin(2 * np.pi * 1318.5 * t)
            + 0.20 * np.sin(2 * np.pi * 1760 * t)
        ) * np.exp(-t * 6.5)

    a = min(n, int(sr * 0.01))
    r = min(n, int(sr * 0.04))
    env = np.ones(n, dtype=np.float32)
    if a > 1:
        env[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    if r > 1:
        env[-r:] *= np.linspace(1.0, 0.0, r, dtype=np.float32)
    return np.nan_to_num(sig * env, nan=0.0, posinf=0.0, neginf=0.0)


def build_intro_mask(src: Path, mask_path: Path, width: int = 1920, height: int = 1080) -> Path:
    """Mask the dark surround baked into the 16:9 brand intro around its circular artwork."""
    w, h = 1280, 720
    dec = subprocess.Popen(
        [
            "ffmpeg", "-v", "error", "-i", str(src),
            "-vf", f"scale={w}:{h}:force_original_aspect_ratio=decrease",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
        ],
        stdout=subprocess.PIPE,
    )
    assert dec.stdout is not None
    mx = np.zeros((h, w), dtype=np.uint8)
    fb = w * h * 3
    while True:
        raw = dec.stdout.read(fb)
        if len(raw) != fb:
            break
        frame = np.frombuffer(raw, dtype=np.uint8).reshape(h, w, 3)
        np.maximum(mx, frame.max(axis=2), out=mx)
    dec.stdout.close()
    if dec.wait() != 0:
        raise RuntimeError("Could not decode intro for masking")

    dark = Image.fromarray((mx <= 45).astype(np.uint8) * 255).copy()
    for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if dark.getpixel(seed) == 255:
            ImageDraw.floodfill(dark, seed, 128, thresh=0)
    fg = Image.fromarray((np.asarray(dark) != 128).astype(np.uint8) * 255)
    fg = fg.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    mask_path.parent.mkdir(parents=True, exist_ok=True)
    fg.resize((width, height), Image.Resampling.LANCZOS).save(mask_path)
    return mask_path


def render_blurred_ambient_intro(
    out_mp4: Path,
    dur: float,
    mask_path: Path,
    src: Path | None = None,
    width: int = 1920,
    height: int = 1080,
    fps: int = FPS,
) -> Path:
    """Render fixed brand intro (info.mp4) with Gaussian-blurred darkened ambient 16:9 fill."""
    src = src or (REPO_ROOT / "info.mp4")
    if not mask_path.exists():
        build_intro_mask(src, mask_path, width=width, height=height)
    fc = (
        f"[0:v]fps={fps},tpad=stop_mode=clone:stop_duration=0.5,split=3[b0][b1][f0];"
        f"[b0]crop=960:540:176:30,scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1[inner];"
        f"[b1]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1,format=rgba[outer];"
        f"[1:v]fps={fps},format=gray,split=2[m1][m2];"
        "[outer][m1]alphamerge[outera];"
        "[inner][outera]overlay=0:0:shortest=1:format=auto,"
        "gblur=sigma=35,format=rgb24,colorchannelmixer=rr=0.82:gg=0.82:bb=0.82[bg];"
        f"[f0]scale={width}:{height}:force_original_aspect_ratio=decrease,setsar=1,format=rgba[fg];"
        "[fg][m2]alphamerge[fga];"
        f"[bg][fga]overlay=(W-w)/2:(H-h)/2:shortest=1:format=auto,"
        f"scale=out_range=tv,format=yuv420p,setsar=1[v]"
    )
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src),
            "-loop", "1", "-framerate", str(fps), "-i", str(mask_path),
            "-filter_complex", fc, "-map", "[v]",
            "-t", f"{dur:.4f}", "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


def build_couplet_overlay_png(
    out_png: Path,
    couplets: dict[str, str],
    kicker: str,
    headline: str,
    width: int = 1920,
    height: int = 1080,
) -> Path:
    """Create crisp transparent RGBA overlay with traditional 仄起平收 喵懂幣圈 couplets."""
    ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    for y in range(125):
        a = int(185 * (1.0 - y / 125.0) ** 1.35)
        d.line([(0, y), (width, y)], fill=(6, 10, 22, a))
    for y in range(885, height):
        a = int(195 * ((y - 885) / float(height - 885)) ** 1.2)
        d.line([(0, y), (width, y)], fill=(4, 7, 16, a))

    d.rectangle([0, 0, width, 6], fill=(244, 63, 94, 240))

    f_k = ImageFont.truetype(FONT_BOLD, 22)
    f_h = ImageFont.truetype(FONT_BOLD, 30)
    d.rounded_rectangle([38, 22, 46, 88], radius=4, fill=(244, 63, 94, 255))
    d.text((60, 22), kicker, font=f_k, fill=(253, 164, 175, 245))
    d.text((60, 52), headline, font=f_h, fill=(248, 250, 252, 255))

    # 橫批 (top-right plaque — purely visual, never read aloud)
    f_top = ImageFont.truetype(FONT_BOLD, 36)
    top_text = couplets["top"]
    tb = d.textbbox((0, 0), top_text, font=f_top)
    tw = tb[2] - tb[0]
    px1, py1 = width - tw - 110, 22
    px2, py2 = width - 40, 86
    d.rounded_rectangle([px1, py1, px2, py2], radius=12, fill=(148, 24, 34, 232), outline=(250, 204, 21, 245), width=3)
    d.text(((px1 + px2 - tw) // 2, py1 + 11), top_text, font=f_top, fill=(254, 243, 199, 255))

    # Left = 下聯, Right = 上聯 (Traditional Chinese 仄起平收)
    f_v = ImageFont.truetype(FONT_BOLD, 40)
    for x1, text in [(38, couplets["left"]), (width - 116, couplets["right"])]:
        x2 = x1 + 78
        y1, y2 = 165, 815
        d.rounded_rectangle([x1, y1, x2, y2], radius=16, fill=(136, 20, 30, 228), outline=(250, 204, 21, 245), width=3)
        d.rounded_rectangle([x1 + 6, y1 + 6, x2 - 6, y2 - 6], radius=11, outline=(250, 204, 21, 120), width=1)
        chars = list(text)
        step = (y2 - y1 - 56) / max(1, len(chars))
        for idx, ch in enumerate(chars):
            cb = d.textbbox((0, 0), ch, font=f_v)
            cw = cb[2] - cb[0]
            cx = x1 + (78 - cw) // 2
            cy = int(y1 + 28 + idx * step)
            d.text((cx + 2, cy + 2), ch, font=f_v, fill=(40, 5, 10, 180))
            d.text((cx, cy), ch, font=f_v, fill=(254, 243, 199, 255))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    ov.save(out_png)
    return out_png


def build_broll_overlay_png(
    out_png: Path,
    headline: str,
    accent_rgb: list[int] | tuple[int, int, int],
    width: int = 1920,
    height: int = 1080,
) -> Path:
    ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(145):
        a = int(205 * (1.0 - y / 145.0) ** 1.35)
        d.line([(0, y), (width, y)], fill=(6, 10, 22, a))
    for y in range(885, height):
        a = int(195 * ((y - 885) / float(height - 885)) ** 1.2)
        d.line([(0, y), (width, y)], fill=(4, 7, 16, a))
    ar, ag, ab = accent_rgb
    d.rectangle([0, 0, width, 6], fill=(ar, ag, ab, 240))
    d.rounded_rectangle([48, 28, 58, 92], radius=4, fill=(ar, ag, ab, 255))
    f_h = ImageFont.truetype(FONT_BOLD, 40)
    d.text((78, 36), headline, font=f_h, fill=(0, 0, 0, 180))
    d.text((76, 34), headline, font=f_h, fill=(248, 250, 252, 255))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    ov.save(out_png)
    return out_png


def render_vtuber_couplet_ffmpeg(
    clip_path: Path,
    out_mp4: Path,
    dur: float,
    couplets: dict[str, str],
    kicker: str,
    headline: str,
    overlay_dir: Path,
    width: int = 1920,
    height: int = 1080,
    fps: int = FPS,
) -> Path:
    """Fast 30fps ffmpeg renderer for 以太喵 couplet studio shot (<=5.5s, ZERO loop jumps)."""
    assert_no_vtuber_loop_jump(dur)
    ov_png = overlay_dir / f"ov_{out_mp4.stem}.png"
    build_couplet_overlay_png(ov_png, couplets, kicker, headline, width=width, height=height)
    # Gentle 4.5% smooth zoom via scale+crop evaluated per frame (no -stream_loop!)
    n_frames = max(1, int(round(dur * fps)))
    # Pre-scale slightly above 1.05x so crop zooms smoothly without jitter
    sw, sh = int(round(width * 1.06)), int(round(height * 1.06))
    fc = (
        f"[0:v]fps={fps},tpad=stop_mode=clone:stop_duration=0.3,"
        f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
        f"crop=w='round({sw}/(1+0.045*min(1,n/{max(1, n_frames - 1)})))':"
        f"h='round({sh}/(1+0.045*min(1,n/{max(1, n_frames - 1)})))':"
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
            "-t", f"{dur:.4f}", "-r", str(fps), "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


def render_broll_ffmpeg(
    broll_path: Path,
    out_mp4: Path,
    dur: float,
    headline: str,
    accent_rgb: list[int] | tuple[int, int, int],
    overlay_dir: Path,
    width: int = 1920,
    height: int = 1080,
    fps: int = FPS,
) -> Path:
    """Fast 30fps ffmpeg renderer for unique B-roll with smooth 6% Ken Burns push-in."""
    ov_png = overlay_dir / f"ov_{out_mp4.stem}.png"
    build_broll_overlay_png(ov_png, headline, accent_rgb, width=width, height=height)
    n_frames = max(1, int(round(dur * fps)))
    sw, sh = int(round(width * 1.08)), int(round(height * 1.08))
    fc = (
        f"[0:v]fps={fps},"
        f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
        f"crop=w='round({sw}/(1+0.06*min(1,n/{max(1, n_frames - 1)})))':"
        f"h='round({sh}/(1+0.06*min(1,n/{max(1, n_frames - 1)})))':"
        f"x='(iw-ow)/2':y='(ih-oh)/2',scale={width}:{height}:flags=bilinear,setsar=1[bg];"
        f"[1:v]format=rgba[ov];"
        f"[bg][ov]overlay=0:0:shortest=0,scale=out_range=tv,format=yuv420p[v]"
    )
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-stream_loop", "-1", "-i", str(broll_path),
            "-i", str(ov_png),
            "-filter_complex", fc, "-map", "[v]",
            "-t", f"{dur:.4f}", "-r", str(fps), "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


def render_html_scenes_parallel(
    manifest: list[dict[str, Any]],
    timeline: dict[str, Any],
    scenes_html: Path,
    work_dir: Path,
    workers: int = 4,
    width: int = 1920,
    height: int = 1080,
) -> None:
    """Render all HTML5 Canvas 30fps scenes in parallel across N headless Chrome CDP workers."""
    if not manifest:
        return
    manifest_path = work_dir / f"html_manifest_{width}x{height}.json"
    timeline_path = work_dir / f"html_timeline_{width}x{height}.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    timeline_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    subprocess.run(
        [
            "node",
            str(ENGINE_DIR / "render_html_parallel.mjs"),
            str(manifest_path),
            str(timeline_path),
            str(scenes_html),
            str(workers),
            str(width),
            str(height),
        ],
        check=True,
    )


def stitch_chunk_xfade(
    clips: list[tuple[Path, float, str]],
    out_mp4: Path,
    total_dur: float,
    xfade_dur: float = XFADE_DUR,
    fps: int = FPS,
) -> Path:
    """Stitch a chapter chunk of shots with audio-locked xfade transitions.

    clips: list of (clip_path, local_start_sec, transition_to_next)
    """
    if len(clips) == 1:
        p, _, _ = clips[0]
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(p),
                "-t", f"{total_dur:.4f}", "-r", str(fps), "-fps_mode", "cfr",
                "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
                str(out_mp4),
            ],
            check=True,
        )
        return out_mp4

    inputs: list[str] = []
    fc: list[str] = []
    for idx, (clip_p, _, _) in enumerate(clips):
        inputs += ["-i", str(clip_p)]
        fc.append(
            f"[{idx}:v]setpts=PTS-STARTPTS,fps={fps},"
            f"scale=in_range=auto:out_range=tv,format=yuv420p,setrange=limited,setsar=1,"
            f"tpad=stop_mode=clone:stop_duration=0.35,settb=AVTB[v{idx}]"
        )

    prev = "v0"
    for idx in range(len(clips) - 1):
        nxt = f"v{idx + 1}"
        out_lbl = f"xf{idx}"
        trans = clips[idx][2] or "fade"
        offset = max(0.05, clips[idx + 1][1])
        fc.append(f"[{prev}][{nxt}]xfade=transition={trans}:duration={xfade_dur:.3f}:offset={offset:.4f}[{out_lbl}]")
        prev = out_lbl

    total_frames = max(1, int(round(total_dur * fps)))
    fc.append(f"[{prev}]trim=end_frame={total_frames},setpts=PTS-STARTPTS[vfinal]")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            *inputs,
            "-filter_complex", ";".join(fc),
            "-map", "[vfinal]",
            "-r", str(fps), "-fps_mode", "cfr",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


def stitch_chapters_xfade(
    shots: list[dict[str, Any]],
    clips_dir: Path,
    chunks_dir: Path,
    out_mp4: Path,
    total_dur: float,
    chunk_size: int = 12,
    xfade_dur: float = XFADE_DUR,
    fps: int = FPS,
    workers: int = 4,
) -> Path:
    """Chunked 2-level xfade assembly for long-form 14-min+ videos (low RAM, deterministic)."""
    chunks_dir.mkdir(parents=True, exist_ok=True)
    groups: list[list[dict[str, Any]]] = [
        shots[i : i + chunk_size] for i in range(0, len(shots), chunk_size)
    ]

    chunk_specs: list[tuple[Path, float, str]] = []

    def _render_group(gi: int, grp: list[dict[str, Any]]) -> tuple[int, Path, float, str]:
        g_start = grp[0]["start"]
        is_last_grp = gi == len(groups) - 1
        g_end = grp[-1]["end"] + (0.0 if is_last_grp else xfade_dur)
        g_dur = g_end - g_start
        clip_tuples = [
            (clips_dir / f"{sh['id']}.mp4", sh["start"] - g_start, sh.get("xfade") or "fade")
            for sh in grp
        ]
        c_mp4 = chunks_dir / f"chunk_{gi:02d}.mp4"
        stitch_chunk_xfade(clip_tuples, c_mp4, g_dur, xfade_dur=xfade_dur, fps=fps)
        return gi, c_mp4, g_start, grp[-1].get("xfade") or "fade"

    results: dict[int, tuple[Path, float, str]] = {}
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_render_group, gi, grp) for gi, grp in enumerate(groups)]
        for f in as_completed(futs):
            gi, c_mp4, g_start, trans = f.result()
            results[gi] = (c_mp4, g_start, trans)
            print(f"[Chunk {gi+1}/{len(groups)}] stitched -> {c_mp4.name}", flush=True)

    for gi in range(len(groups)):
        chunk_specs.append(results[gi])

    # Level-2 stitch of all chapter chunks into final master video
    stitch_chunk_xfade(chunk_specs, out_mp4, total_dur, xfade_dur=xfade_dur, fps=fps)
    return out_mp4


def mix_master_audio_lufs(
    total_dur: float,
    voice_placements: list[tuple[Path, float, float | None]],
    sfx_events: list[tuple[str, float, float]],
    out_norm_wav: Path,
    intro_window: tuple[float, float] | None = None,
    outro_window: tuple[float, float] | None = None,
    sr: int = SR,
    target_lufs: float = -14.0,
) -> Path:
    """Mix voice + ducked BGM + optional info.mp3/outro.mp3 + SFX -> two-pass -14 LUFS WAV."""
    n = int(round(total_dur * sr))
    voice = np.zeros(n, dtype=np.float32)

    def place(buf: np.ndarray, src: np.ndarray, t0: float, gain: float = 1.0) -> None:
        i0 = int(round(t0 * sr))
        i1 = min(len(buf), i0 + len(src))
        if i1 > i0 and i0 >= 0:
            buf[i0:i1] += src[: i1 - i0] * gain

    for wav_p, t0, max_d in voice_placements:
        arr = load_audio_mono(wav_p, max_dur=max_d, sr=sr)
        place(voice, arr, t0, 1.0)

    # Ducked BGM
    bgm_src = REPO_ROOT / "assets" / "audio" / "bgm_ambient.wav"
    if not bgm_src.exists():
        bgm_src = REPO_ROOT / "assets" / "audio" / "custom_bgm.mp3"
    bgm_raw = load_audio_mono(bgm_src, sr=sr)
    reps = int(math.ceil(n / max(1, len(bgm_raw))))
    bgm = np.tile(bgm_raw, reps)[:n]

    win = int(sr * 0.08)
    v_env = np.sqrt(np.convolve(voice * voice, np.ones(win, dtype=np.float32) / win, mode="same"))
    duck = np.where(v_env > 0.015, 0.13, 0.24).astype(np.float32)

    if intro_window is not None:
        i0, i1 = int(round(intro_window[0] * sr)), int(round(intro_window[1] * sr))
        duck[max(0, i0) : min(n, i1)] = 0.0
    if outro_window is not None:
        o0, o1 = int(round(outro_window[0] * sr)), int(round(outro_window[1] * sr))
        duck[max(0, o0) : min(n, o1)] = 0.0

    mix = voice + bgm * duck * 0.52

    # Signature fixed intro music (info.mp3)
    if intro_window is not None:
        info_dur = intro_window[1] - intro_window[0]
        intro_audio = load_audio_mono(REPO_ROOT / "info.mp3", max_dur=info_dur, sr=sr)
        fn = min(len(intro_audio), int(sr * 0.25))
        if fn > 0:
            intro_audio[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)
        place(mix, intro_audio, intro_window[0], 0.85)

    # Signature fixed outro music (outro.mp3)
    if outro_window is not None:
        outro_dur = outro_window[1] - outro_window[0]
        outro_audio = load_audio_mono(REPO_ROOT / "outro.mp3", max_dur=outro_dur, sr=sr)
        fi = min(len(outro_audio), int(sr * 0.35))
        fo = min(len(outro_audio), int(sr * 1.2))
        if fi > 0:
            outro_audio[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
        if fo > 0:
            outro_audio[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
        place(mix, outro_audio, outro_window[0], 0.78)

    # Synchronized SFX
    for kind, t0, gain in sfx_events:
        place(mix, synth_sfx(kind, 0.30, sr=sr), t0, gain)

    mix = np.nan_to_num(mix, nan=0.0, posinf=0.0, neginf=0.0)
    peak = float(np.max(np.abs(mix))) if len(mix) else 1.0
    if peak > 0.96:
        mix = mix * (0.96 / peak)

    raw_wav = out_norm_wav.with_name(out_norm_wav.stem + "_raw.wav")
    out_norm_wav.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(mix, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    # Two-pass exact loudnorm to -14 LUFS
    p1 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_wav),
            "-af", f"loudnorm=I={target_lufs:.1f}:TP=-1.5:LRA=9:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', p1.stderr, re.S)
    if m:
        st = json.loads(m.group(0))
        af = (
            f"loudnorm=I={target_lufs:.1f}:TP=-1.5:LRA=9:linear=true:"
            f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
            f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
            f"offset={st['target_offset']}"
        )
    else:
        af = f"loudnorm=I={target_lufs:.1f}:TP=-1.5:LRA=9"

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
            "-af", af, "-ar", str(sr), "-ac", "2",
            str(out_norm_wav),
        ],
        check=True,
    )
    return out_norm_wav


def split_cjk_caption_chunks(text: str, max_chars: int = 19) -> list[str]:
    """Split Traditional Chinese narration cleanly without ever breaking an English word or number."""
    # Tokenize into intact ASCII words/numbers or single CJK/punctuation chars
    parts = [p.strip() for p in re.split(r"(?<=[，。？！：；、])", text) if p.strip()]
    chunks: list[str] = []

    def _split_long(seg: str) -> list[str]:
        tokens = re.findall(r"[A-Za-z0-9.,%$+-]+\s*|.", seg)
        out: list[str] = []
        buf = ""
        for tok in tokens:
            if buf and len(buf) + len(tok) > max_chars + 2:
                out.append(buf.strip())
                buf = tok
            else:
                buf += tok
        if buf.strip():
            out.append(buf.strip())
        return out

    cur = ""
    for p in parts:
        if cur and len(cur) + len(p) > max_chars:
            chunks.extend(_split_long(cur))
            cur = p
        else:
            cur += p
        if len(cur) >= max_chars:
            chunks.extend(_split_long(cur))
            cur = ""
    if cur:
        chunks.extend(_split_long(cur))
    return [c for c in chunks if c]


def build_ass_subtitles(
    cues: list[tuple[float, float, str]],
    ass_path: Path,
    width: int = 1920,
    height: int = 1080,
    font_size: int = 58,
    margin_v: int = 46,
) -> Path:
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK TC,{font_size},&H00FFFFFF,&H0000FFFF,&H00120B08,&H90000000,-1,0,0,0,100,100,1,0,1,4.2,2.2,2,70,70,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    def fmt(t: float) -> str:
        t = max(0.0, t)
        h = int(t // 3600)
        m = int((t % 3600) // 60)
        s = t % 60.0
        return f"{h}:{m:02d}:{s:05.2f}"

    lines = [header]
    for s, e, txt in cues:
        clean = txt.replace("\n", "\\N")
        lines.append(f"Dialogue: 0,{fmt(s)},{fmt(e)},Default,,0,0,0,,{clean}")
    ass_path.parent.mkdir(parents=True, exist_ok=True)
    ass_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return ass_path


def sample_pixel_mad_smoothness(
    video_path: Path,
    sample_starts: list[float],
    window_sec: float = 10.0,
    static_thresh: float = 0.35,
) -> dict[str, Any]:
    """Compute Pixel-MAD motion smoothness across multiple windows of a rendered MP4."""
    windows = []
    total_pairs = 0
    total_static = 0
    for ss in sample_starts:
        raw = subprocess.check_output(
            [
                "ffmpeg", "-v", "error",
                "-ss", f"{ss:.2f}", "-t", f"{window_sec:.2f}",
                "-i", str(video_path),
                "-vf", "scale=320:180",
                "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1",
            ]
        )
        fb = 320 * 180
        n = len(raw) // fb
        if n < 2:
            continue
        frames = np.frombuffer(raw[: n * fb], dtype=np.uint8).reshape((n, 180, 320)).astype(np.float32)
        mads = np.mean(np.abs(frames[1:] - frames[:-1]), axis=(1, 2))
        st = int(np.sum(mads < static_thresh))
        total_pairs += len(mads)
        total_static += st
        windows.append(
            {
                "start_sec": round(ss, 2),
                "pairs": int(len(mads)),
                "mean_mad": round(float(np.mean(mads)), 3),
                "static_pct": round(100.0 * st / max(1, len(mads)), 2),
            }
        )
    return {
        "video": str(video_path),
        "overall_static_pct": round(100.0 * total_static / max(1, total_pairs), 2),
        "total_pairs": total_pairs,
        "windows": windows,
    }
