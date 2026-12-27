#!/usr/bin/env python3
"""Surgical upgrade for XRP Shorts (3 documentary B-roll shots + Canvas cards + swelling BGM + 35.3s)
and beat-aligned review_reel.mp4 (zero mid-sentence cuts, 0.3s fade dips).
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path("/workspace/daily-crypto-podcast-grokbot")
sys.path.insert(0, str(REPO / "video_engine_v2"))

import build_xrp_deep_dive as b
from xrp_deep_dive_script import BROLL_PATHS, EPISODE_META, SHORTS_BEATS, SHORTS_PHRASE_CUES

OUT_DIR = b.OUT_DIR
WORK_DIR = b.WORK_DIR
ARCHIVE_DIR = b.ARCHIVE_DIR
FONT = b.FONT_BOLD


def make_vertical_broll_overlay(
    out_png: Path,
    kicker: str,
    kicker_color: tuple[int, int, int],
    title_lines: list[tuple[str, tuple[int, int, int]]],
    cards: list[tuple[str, str, tuple[int, int, int]]] | None = None,
) -> Path:
    """Create crisp 1080x1920 transparent RGBA overlay with top/bottom dark gradient scrim + kinetic header."""
    W, H = 1080, 1920
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Top gradient scrim (0..820) and bottom subtitle scrim (1240..1920)
    for y in range(0, 860):
        alpha = int(218 * max(0.0, 1.0 - (y / 860.0) ** 1.35))
        draw.line([(0, y), (W, y)], fill=(6, 12, 24, alpha))
    for y in range(1220, H):
        frac = (y - 1220) / float(H - 1220)
        alpha = int(230 * (frac ** 0.85))
        draw.line([(0, y), (W, y)], fill=(6, 12, 24, alpha))

    # Kicker pill
    f_kicker = ImageFont.truetype(FONT, 30)
    kw = int(draw.textlength(kicker, font=f_kicker)) + 56
    draw.rounded_rectangle([68, 96, 68 + kw, 154], radius=14, fill=(*kicker_color, 255))
    draw.text((68 + 28, 107), kicker, font=f_kicker, fill=(6, 12, 24, 255))

    # Headline lines with strong shadow
    f_title = ImageFont.truetype(FONT, 76 if len(title_lines) > 1 else 68)
    ty = 188
    for text, color in title_lines:
        draw.text((71, ty + 4), text, font=f_title, fill=(0, 0, 0, 210))
        draw.text((68, ty), text, font=f_title, fill=(*color, 255))
        ty += 96

    # Optional glass data cards
    if cards:
        f_val = ImageFont.truetype(FONT, 52)
        f_lbl = ImageFont.truetype(FONT, 30)
        cy = ty + 28
        for val, lbl, accent in cards:
            draw.rounded_rectangle([68, cy, W - 68, cy + 168], radius=22, fill=(10, 18, 36, 205), outline=(*accent, 235), width=4)
            draw.text((104, cy + 20), val, font=f_val, fill=(*accent, 255))
            draw.text((104, cy + 98), lbl, font=f_lbl, fill=(241, 245, 249, 255))
            cy += 190

    img.save(out_png)
    return out_png


def render_broll_9x16_clip(broll_mp4: Path, overlay_png: Path, dur: float, out_mp4: Path) -> Path:
    """Center-crop documentary B-roll to 1080x1920 30fps with subtle gentle motion + crisp RGBA overlay."""
    vf = (
        f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,"
        f"crop=1080:1920,fps={b.FPS},eq=contrast=1.08:saturation=1.12:brightness=-0.04[bg];"
        f"[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
    )
    b.run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-stream_loop", "-1", "-i", str(broll_mp4),
        "-loop", "1", "-i", str(overlay_png),
        "-t", f"{dur:.3f}",
        "-filter_complex", vf,
        "-map", "[v]", "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        str(out_mp4),
    ])
    return out_mp4


def build_upgraded_shorts() -> dict:
    tts_dir = WORK_DIR / "tts"
    sh_dir = WORK_DIR / "shorts_v2"
    sh_dir.mkdir(parents=True, exist_ok=True)

    durs = {sb["id"]: b.probe_duration(tts_dir / f"{sb['id']}.wav") for sb in SHORTS_BEATS}
    gap = 0.25

    # Timeline for speech (with 0.25s crisp beat pauses)
    sh_spans = []
    t_cur = 0.0
    beat_windows = {}
    for idx, sb in enumerate(SHORTS_BEATS):
        bid = sb["id"]
        bd = durs[bid]
        sh_spans.append((bid, t_cur, t_cur + bd, sb["text"]))
        seg_dur = bd + (gap if idx < len(SHORTS_BEATS) - 1 else 2.75)
        beat_windows[bid] = (t_cur, seg_dur, bd)
        t_cur += seg_dur

    total_shorts_dur = t_cur
    print(f"[Shorts v2] Planned duration: {total_shorts_dur:.2f}s (speech ends at {sh_spans[-1][2]:.2f}s)")
    assert 35.0 <= total_shorts_dur <= 42.0, f"Shorts duration out of range: {total_shorts_dur:.2f}s"

    # Build 3 B-roll 9:16 overlays
    ov1 = make_vertical_broll_overlay(
        sh_dir / "ov_sh01.png",
        "加密貨幣深入介紹 ｜ XRP", (56, 189, 248),
        [("銀行最愛，", (255, 255, 255)), ("散戶卻吵翻天？", (250, 204, 21))],
        cards=[
            ("4.5 年 SEC 世紀官司", "美國聯邦法院訴訟落幕（2020–2025/08）", (244, 63, 94)),
            ("3–5 秒跨境結算", "免挖礦・不靠傳統代理行層層抽成", (56, 189, 248)),
        ],
    )
    ov3a = make_vertical_broll_overlay(
        sh_dir / "ov_sh03a.png",
        "兩大核心爭議真相", (250, 204, 21),
        [("550 億顆", (56, 189, 248)), ("鏈上託管鎖倉", (255, 255, 255))],
        cards=[
            ("每月 1 號上限解鎖 10 億顆", "歷史約 70–80% 重鎖・20–30% 淨釋出", (56, 189, 248)),
        ],
    )
    ov4a = make_vertical_broll_overlay(
        sh_dir / "ov_sh04a.png",
        "32 分鐘完整深度紀錄片", (16, 185, 129),
        [("技術・鎖倉・官司", (255, 255, 255)), ("一次看懂全貌", (16, 185, 129))],
        cards=None,
    )

    # Render the 3 B-roll vertical clips
    _, d1, _ = beat_windows["sh_01"]
    _, d2, _ = beat_windows["sh_02"]
    _, d3, _ = beat_windows["sh_03"]
    _, d4, _ = beat_windows["sh_04"]

    d3a = 4.20
    d3b = d3 - d3a
    d4a = 2.60
    d4b = d4 - d4a

    clip_01 = render_broll_9x16_clip(Path(BROLL_PATHS["broll_courthouse"]), ov1, d1, sh_dir / "v_01_broll_courthouse.mp4")
    clip_03a = render_broll_9x16_clip(Path(BROLL_PATHS["broll_bank_vault"]), ov3a, d3a, sh_dir / "v_03a_broll_vault.mp4")
    clip_04a = render_broll_9x16_clip(Path(BROLL_PATHS["broll_crossborder"]), ov4a, d4a, sh_dir / "v_04a_broll_crossborder.mp4")

    # Render the 3 animated Canvas vertical clips (sh_02 swift, sh_03b paradox, sh_04b cta)
    clip_02 = sh_dir / "v_02_canvas_swift.mp4"
    clip_03b = sh_dir / "v_03b_canvas_paradox.mp4"
    clip_04b = sh_dir / "v_04b_canvas_cta.mp4"
    for p in (clip_02, clip_03b, clip_04b):
        p.unlink(missing_ok=True)

    canvas_manifest = [
        {"id": "sh_02", "scene": "xrp_shorts_swift", "start": 0.0, "dur": d2, "params": {}, "out": str(clip_02)},
        {"id": "sh_03b", "scene": "xrp_shorts_paradox", "start": 0.0, "dur": d3b, "params": {}, "out": str(clip_03b)},
        {"id": "sh_04b", "scene": "xrp_shorts_cta", "start": 0.0, "dur": d4b, "params": {}, "out": str(clip_04b)},
    ]
    m_path = sh_dir / "canvas_manifest.json"
    t_path = sh_dir / "canvas_timeline.json"
    m_path.write_text(json.dumps(canvas_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    t_path.write_text(json.dumps({"fps": b.FPS, "total_dur": total_shorts_dur, "chapters": []}, ensure_ascii=False), encoding="utf-8")
    b.run_cmd(["node", str(b.RENDER_JS), str(m_path), str(t_path), str(b.SCENES_HTML), "3", "1080", "1920"], cwd=REPO)

    ordered_clips = [clip_01, clip_02, clip_03a, clip_03b, clip_04a, clip_04b]
    concat_txt = sh_dir / "concat.txt"
    concat_txt.write_text("".join(f"file '{p}'\n" for p in ordered_clips), encoding="utf-8")

    # Mix Shorts audio with dynamic BGM envelope (ZERO dead silence!)
    bgm_wav = sh_dir / "bgm_loop.wav"
    b.run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-stream_loop", "-1", "-i", str(b.BGM_MP3),
        "-t", f"{total_shorts_dur + 1.0:.3f}",
        "-ar", str(b.SR), "-ac", "2", "-c:a", "pcm_s16le",
        str(bgm_wav),
    ])
    bgm = b.read_wav_stereo(bgm_wav)
    sh_n = int(math.ceil(total_shorts_dur * b.SR))
    bgm = bgm[:sh_n]

    # Build smooth BGM gain envelope: 0.24 under speech -> swell to 0.65 on CTA outro -> smooth 0.8s fadeout
    speech_end_s = sh_spans[-1][2]
    t_arr = np.arange(sh_n, dtype=np.float32) / float(b.SR)
    env = np.full(sh_n, 0.24, dtype=np.float32)

    # Gentle intro fade-in (0.25s)
    fi_n = int(0.25 * b.SR)
    env[:fi_n] *= np.linspace(0.2, 1.0, fi_n, dtype=np.float32)

    # Swell after speech ends
    swell_start = int(speech_end_s * b.SR)
    swell_ramp = int(0.45 * b.SR)
    if swell_start + swell_ramp < sh_n:
        env[swell_start:swell_start + swell_ramp] = np.linspace(0.24, 0.65, swell_ramp, dtype=np.float32)
        env[swell_start + swell_ramp:] = 0.65

    # Smooth final 0.8s fade-out
    fo_n = int(0.80 * b.SR)
    env[-fo_n:] *= np.linspace(1.0, 0.0, fo_n, dtype=np.float32)

    sh_mix = bgm * env[:, None]
    for bid, t0, t1, _ in sh_spans:
        w = b.read_wav_stereo(tts_dir / f"{bid}.wav")
        s0 = int(round(t0 * b.SR))
        ln = min(len(w), sh_n - s0)
        sh_mix[s0:s0 + ln] += w[:ln]
    sh_mix = np.clip(sh_mix, -0.98, 0.98)

    raw_sh_wav = sh_dir / "shorts_raw_mix.wav"
    with wave.open(str(raw_sh_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(b.SR)
        wf.writeframes((sh_mix * 32767.0).astype(np.int16).tobytes())

    sh_m4a = sh_dir / "shorts_loudnorm.m4a"
    shorts_loudness = b.two_pass_loudnorm(raw_sh_wav, sh_m4a, target_i=-14.5, target_tp=-1.5)

    shorts_cues = b.build_non_overlapping_cues(sh_spans, explicit_phrases=SHORTS_PHRASE_CUES, max_chars=16, min_gap=b.CUE_GAP)
    shorts_ass = WORK_DIR / "shorts_subtitles.ass"
    shorts_cue_count = b.write_ass(shorts_cues, shorts_ass, 1080, 1920, font_size=56, margin_v=415)

    shorts_mp4 = OUT_DIR / "crypto_deep_dive_xrp_shorts.mp4"
    b.run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-i", str(sh_m4a),
        "-vf", f"ass={shorts_ass},fps={b.FPS},format=yuv420p",
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-c:a", "copy", "-shortest", "-movflags", "+faststart",
        str(shorts_mp4),
    ])

    shorts_final_dur = b.probe_duration(shorts_mp4)
    shorts_size_mib = shorts_mp4.stat().st_size / (1024 * 1024)
    qa_shorts = b.make_contact_sheet(shorts_mp4, OUT_DIR / "qa_shorts_strip.jpg", 5, 2, 270, 480)
    shutil.copy2(qa_shorts, ARCHIVE_DIR / "qa_shorts_strip.jpg")

    print(f"[Shorts v2] DONE: {shorts_final_dur:.2f}s, {shorts_size_mib:.2f} MiB, loudness={shorts_loudness}, cues={shorts_cue_count}")
    return {
        "shorts_duration_sec": round(shorts_final_dur, 2),
        "shorts_size_mib": round(shorts_size_mib, 2),
        "shorts_loudness": shorts_loudness,
        "shorts_subtitle_cues": shorts_cue_count,
    }


def build_beat_aligned_review_reel() -> float:
    """Slice Main MP4 strictly on complete-sentence ASS boundaries with 0.3s fade dips (ZERO mid-sentence cuts)."""
    main_mp4 = OUT_DIR / "crypto_deep_dive_xrp_main.mp4"
    main_dur = b.probe_duration(main_mp4)

    # Parse ASS cues and group into complete sentences (ending in 。！？)
    ass_lines = (WORK_DIR / "main_subtitles.ass").read_text(encoding="utf-8").splitlines()
    cues = []
    for ln in ass_lines:
        if ln.startswith("Dialogue:"):
            parts = ln.split(",", 9)
            def to_s(ts: str) -> float:
                h, m, s = ts.split(":")
                return int(h) * 3600 + int(m) * 60 + float(s)
            cues.append((to_s(parts[1]), to_s(parts[2]), parts[9].strip()))

    sentences: list[tuple[float, float, str]] = []
    cur_start = None
    cur_text = []
    for s0, s1, tx in cues:
        if cur_start is None:
            cur_start = s0
        cur_text.append(tx)
        if tx.endswith(("。", "！", "？")):
            sentences.append((cur_start, s1, "".join(cur_text)))
            cur_start = None
            cur_text = []

    def pick_sentence_near(target_s: float, min_dur: float = 5.0, max_dur: float = 11.5) -> tuple[float, float]:
        best = None
        best_dist = 1e9
        for s0, s1, _ in sentences:
            d = s1 - s0
            if min_dur <= d <= max_dur:
                dist = abs(s0 - target_s)
                if dist < best_dist:
                    best_dist = dist
                    best = (max(0.0, s0 - 0.08), min(main_dur, s1 + 0.12))
        assert best is not None, f"No complete sentence near {target_s}s"
        return best

    # Representative beats across Cold Open, Fixed Intro, Studio, B-roll, Canvas Diagrams, Chapter Card, and Fixed Outro
    # Main chapter starts from metadata:
    # 00:00 Cold Open | ~00:43 Fixed Intro | 00:49 Ch1 | 04:58 Ch2 | 09:32 Ch3 | 13:19 Ch4 | 17:20 Ch5 | 21:52 Ch6 | 25:13 Ch7 | 28:54 Ch8 | 32:25 Fixed Outro
    s_open = pick_sentence_near(0.0, 5.5, 10.5)
    s_ch1_broll = pick_sentence_near(183.0, 5.5, 10.5)      # ~03:03 B-roll skyscrapers
    s_ch2_swift = pick_sentence_near(426.0, 5.5, 11.0)      # ~07:06 SWIFT vs XRPL Canvas diagram
    s_ch3_studio = pick_sentence_near(670.0, 5.5, 10.5)     # ~11:10 Studio dual-host
    s_ch4_rlusd = pick_sentence_near(915.0, 5.5, 10.5)      # ~15:15 RLUSD & Ripple revenue
    s_ch6_wallst = pick_sentence_near(1405.0, 5.5, 10.5)    # ~23:25 Wall Street B-roll
    s_ch7_stack = pick_sentence_near(1650.0, 5.5, 10.5)     # ~27:30 4-layer XRPL stack Canvas
    s_ch8_eval = pick_sentence_near(1772.0, 5.5, 10.5)      # ~29:32 Bull vs Bear split-screen Canvas

    clips_spec: list[tuple[str, float, float]] = [
        ("cold_open", s_open[0], s_open[1] - s_open[0]),
        ("fixed_intro", 43.2, 5.4),
        ("ch1_broll", s_ch1_broll[0], s_ch1_broll[1] - s_ch1_broll[0]),
        ("ch2_swift_canvas", s_ch2_swift[0], s_ch2_swift[1] - s_ch2_swift[0]),
        ("ch3_studio", s_ch3_studio[0], s_ch3_studio[1] - s_ch3_studio[0]),
        ("ch5_chapter_card", 1040.0, 3.8),
        ("ch4_rlusd", s_ch4_rlusd[0], s_ch4_rlusd[1] - s_ch4_rlusd[0]),
        ("ch6_wallst_broll", s_ch6_wallst[0], s_ch6_wallst[1] - s_ch6_wallst[0]),
        ("ch7_stack_canvas", s_ch7_stack[0], s_ch7_stack[1] - s_ch7_stack[0]),
        ("ch8_eval_canvas", s_ch8_eval[0], s_ch8_eval[1] - s_ch8_eval[0]),
        ("fixed_outro", max(0.0, main_dur - 8.0), 7.5),
    ]

    reel_dir = WORK_DIR / "reel_v2"
    if reel_dir.exists():
        shutil.rmtree(reel_dir)
    reel_dir.mkdir(parents=True, exist_ok=True)

    list_lines = []
    for idx, (label, st, ln) in enumerate(clips_spec):
        out_c = reel_dir / f"r_{idx:02d}_{label}.mp4"
        fade_out_st = max(0.0, ln - 0.30)
        b.run_cmd([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{st:.3f}", "-i", str(main_mp4),
            "-t", f"{ln:.3f}",
            "-vf", f"fade=t=in:st=0:d=0.30,fade=t=out:st={fade_out_st:.3f}:d=0.30",
            "-af", f"afade=t=in:st=0:d=0.25,afade=t=out:st={fade_out_st:.3f}:d=0.30",
            "-c:v", "libx264", "-preset", "fast", "-crf", "22",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(b.SR), "-ac", "2",
            str(out_c),
        ])
        list_lines.append(f"file '{out_c}'\n")
        print(f"  [Reel] {idx:02d} {label}: {st:.2f}s .. {st+ln:.2f}s ({ln:.2f}s)")

    lst = reel_dir / "list.txt"
    lst.write_text("".join(list_lines), encoding="utf-8")
    out_reel = OUT_DIR / "review_reel.mp4"
    b.run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(lst),
        "-c", "copy", "-movflags", "+faststart",
        str(out_reel),
    ])
    reel_dur = b.probe_duration(out_reel)
    print(f"[Reel v2] DONE: {reel_dur:.2f}s, {out_reel.stat().st_size / (1024*1024):.2f} MiB")
    return reel_dur


def main() -> None:
    sh_metrics = build_upgraded_shorts()
    reel_dur = build_beat_aligned_review_reel()

    # Update metadata.json cleanly
    meta_p = OUT_DIR / "metadata.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8"))
    meta["description"] = meta["description"].replace("這支 35 分鐘長青深度紀錄片", "這支 32 分鐘長青深度紀錄片")
    meta["shorts_title"] = EPISODE_META["shorts_title"]
    meta["shorts_description"] = (
        meta["shorts_description"]
        .replace("36 秒", "35 秒")
        .replace("38 秒", "35 秒")
        .replace("35 分鐘", "32 分鐘")
    )
    meta["metrics"].update(sh_metrics)
    meta["metrics"]["review_reel_duration_sec"] = round(reel_dur, 2)
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copy2(meta_p, ARCHIVE_DIR / "metadata.json")
    print("Updated metadata.json & archived to assets/crypto_deep_dive_xrp/metadata.json")


if __name__ == "__main__":
    main()
