#!/usr/bin/env python3
"""防詐騙宣導 first episode builder (Main 16:9 + Shorts 9:16 + review reel).

Voices: Azure zh-TW-HsiaoChenNeural (以太喵) / zh-TW-YunJheNeural (比特汪), +8%.
"""
from __future__ import annotations
import json, math, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

REPO = Path("/workspace/daily-crypto-podcast-grokbot")
ROOT = Path("/workspace/anti_scam_ep02")
OUT = ROOT / "output"
WORK = OUT / "work"
TTS = ROOT / "tts"
SC = ROOT / "assets" / "screens"
RS = ROOT / "research" / "imgs"
BR = Path("/workspace/anti_scam_ep01/broll")
for d in (OUT, WORK, WORK / "clips", WORK / "shorts"):
    d.mkdir(parents=True, exist_ok=True)

FPS = 30
SR = 48000
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

def font(sz, bold=True):
    return ImageFont.truetype(FB if bold else FR, sz, index=0)

def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise RuntimeError("cmd failed: " + " ".join(map(str, cmd))[:400] + "\n" + r.stderr.decode()[-1500:])

def dur_of(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).decode().strip())

def lufs_of(p):
    r = subprocess.run(["ffmpeg", "-i", str(p), "-af", "ebur128", "-f", "null", "-"], stderr=subprocess.PIPE)
    m = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r.stderr.decode())
    return float(m[-1]) if m else None

SCRIPT = json.loads((ROOT / "script.json").read_text())

# ---------------- sources ----------------
SHOTS = {
    "mof_card": SC / "mof_official_card.png",
    "cib_warn": SC / "cib_official_warn.jpg",
    "sms_side": SC / "mygopen_sms_side.png",
    "fake_mof": SC / "mygopen_fake_mof.jpg",
    "mof_anti_card": SC / "mygopen_cib_card1.jpg",
    "ey_anti_card": SC / "mygopen_cib_card2.jpg",
}
BROLL = {p.stem: p for p in sorted(BR.glob("mixkit_*.mp4"))}
for nm in ["phone_trading_btc", "server_room", "trading_screens_heatmap", "ticker_board"]:
    BROLL["scene_" + nm] = REPO / "assets" / "scene_library" / "videos" / f"{nm}.mp4"
BROLL["mixkit_4208_elevator_floors"] = Path("/workspace/daily_evolution/20261228_08/new_assets/mixkit_4208_elevator_floors.mp4")
for extra in ["mixkit_23524_separating_money", "mixkit_18263_counting_coins", "mixkit_18297_searching_wallet", "mixkit_46994_calculating", "mixkit_47212_crypto_chart", "mixkit_18304_flipping_dollars"]:
    wp = REPO / "assets" / "evolution_c13" / f"{extra}.webm"
    BROLL[extra] = wp if wp.exists() else Path("/workspace/daily_evolution/20261228_08/new_assets") / f"{extra}.mp4"
for pth in sorted((BR / "extra").glob("mixkit_*.mp4")):
    BROLL[pth.stem] = pth

HOST = {
    "duo_welcome": REPO / "assets/vtuber_v3_clips/clip01_cat_welcome_dog_nod.mp4",
    "duo_roast": REPO / "assets/vtuber_v3_clips/clip02_dog_roast_cat_laugh.mp4",
    "duo_shock": REPO / "assets/vtuber_v3_clips/clip03_cat_shock_dog_smirk.mp4",
    "duo_point": REPO / "assets/vtuber_v3_clips/clip04_cat_point_explain_dog_think.mp4",
    "duo_hype": REPO / "assets/vtuber_v3_clips/clip05_dog_hype_cat_wink.mp4",
    "duo_wave": REPO / "assets/vtuber_v3_clips/clip06_duo_outro_wave.mp4",
    "cat_curious": REPO / "assets/vtuber_speaker_bound_clips/cat_solo_curious.mp4",
    "cat_emphasize": REPO / "assets/vtuber_speaker_bound_clips/cat_solo_emphasize.mp4",
    "cat_explain": REPO / "assets/vtuber_speaker_bound_clips/cat_solo_explain.mp4",
    "cat_roast": REPO / "assets/vtuber_speaker_bound_clips/cat_solo_roast.mp4",
    "cat_shocked": REPO / "assets/vtuber_speaker_bound_clips/cat_solo_shocked.mp4",
    "dog_analyze": REPO / "assets/vtuber_speaker_bound_clips/dog_solo_analyze.mp4",
    "dog_deadpan": REPO / "assets/vtuber_speaker_bound_clips/dog_solo_deadpan.mp4",
    "dog_excited": REPO / "assets/vtuber_speaker_bound_clips/dog_solo_excited.mp4",
    "dog_summarize": REPO / "assets/vtuber_speaker_bound_clips/dog_solo_summarize.mp4",
    "dual_cat_explain": REPO / "assets/vtuber_speaker_bound_clips/dual_cat_talks_explain.mp4",
    "dual_cat_roast": REPO / "assets/vtuber_speaker_bound_clips/dual_cat_talks_roast.mp4",
    "dual_cat_serious": REPO / "assets/vtuber_speaker_bound_clips/dual_cat_talks_serious.mp4",
    "dual_dog_excited": REPO / "assets/vtuber_speaker_bound_clips/dual_dog_talks_excited.mp4",
    "dual_dog_explain": REPO / "assets/vtuber_speaker_bound_clips/dual_dog_talks_explain.mp4",
    "dual_dog_warn": REPO / "assets/vtuber_speaker_bound_clips/dual_dog_talks_warn.mp4",
}

# ---------------- drawing helpers ----------------
def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]

def pill(d, x, y, text, f, fill, fg, pad_x=22, h=54, outline=None):
    w = text_w(d, text, f) + pad_x * 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=fill, outline=outline, width=3 if outline else 1)
    bb = d.textbbox((0, 0), text, font=f)
    d.text((x + pad_x, y + (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=fg)
    return w

def wrap(d, text, f, max_w):
    lines, cur = [], ""
    for ch in text:
        if cur and text_w(d, cur + ch, f) > max_w:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines

def series_pill(d, label="防詐騙宣導"):
    pill(d, 54, 38, label, font(30), (250, 204, 21, 240), (15, 23, 42, 255))

def bottom_scrim(img, start=760, strength=200):
    d = ImageDraw.Draw(img)
    W, H = img.size
    for y in range(start, H):
        a = int(strength * ((y - start) / (H - start)) ** 1.3)
        d.line([(0, y), (W, y)], fill=(5, 11, 22, a))

def rounded_paste(base, im, xy, r=26):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], radius=r, fill=255)
    base.paste(im, xy, m)

# ---------------- background clip ----------------
def bg_input(src, ss):
    return ["-stream_loop", "-1", "-ss", f"{ss:.2f}", "-i", str(src)]

def bg_filter(dark=0.0, blur=0):
    vf = f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps={FPS},setsar=1"
    if blur:
        vf += f",boxblur={blur}:2"
    if dark:
        vf += f",eq=brightness=-{dark}:saturation=0.75"
    return vf + "[bgv]"

ENC = ["-r", str(FPS), "-fps_mode", "cfr", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]

def render_broll(src, out, dur, ss=0.5, kicker="", headline="", source_label=""):
    ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    bottom_scrim(ov, 720, 210)
    d = ImageDraw.Draw(ov)
    series_pill(d)
    if kicker or headline:
        y = 690
        if kicker:
            pill(d, 70, y, kicker, font(32), (220, 38, 38, 235), (255, 255, 255, 255))
            y += 70
        if headline:
            f = font(58)
            d.text((72, y), headline, font=f, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 230))
    if source_label:
        f = font(26)
        w = text_w(d, source_label, f)
        d.text((1860 - w, 50), source_label, font=f, fill=(226, 232, 240, 230), stroke_width=2, stroke_fill=(0, 0, 0, 200))
    ovp = out.with_suffix(".ov.png")
    ov.save(ovp)
    cmd = ["ffmpeg", "-y", "-v", "error"] + bg_input(src, ss) + ["-loop", "1", "-i", str(ovp),
           "-filter_complex", bg_filter() + ";[bgv][1:v]overlay=0:0:shortest=1,format=yuv420p[v]", "-map", "[v]", "-t", f"{dur:.3f}"] + ENC + [str(out)]
    run(cmd)
    return out


def _render_single_host_segment(clip_path, out, dur, ss=0.0):
    """Play ONE explicit, emotion-matched VTuber clip with ZERO auto-rotation.
    If dur exceeds the clip length, seamlessly ping-pong (forward then reverse)
    the EXACT SAME clip so emotion, speaker, and framing stay 100% locked."""
    clip_path = Path(clip_path)
    cdur = dur_of(clip_path)
    safe_ss = max(0.0, min(ss, max(0.0, cdur - 0.5)))
    avail = cdur - safe_ss
    if dur <= avail - 0.04:
        vf = (f"[0:v]trim=start={safe_ss:.3f}:duration={dur:.3f},setpts=PTS-STARTPTS,"
              f"fps={FPS},scale=1920:1080:flags=lanczos,setsar=1[hv]")
        run(["ffmpeg", "-y", "-v", "error", "-i", str(clip_path), "-filter_complex", vf,
             "-map", "[hv]", "-t", f"{dur:.3f}", "-an",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(out)])
        return out
    # Seamless ping-pong of the SAME clip (no jump cut, no clip rotation)
    seg_end = max(safe_ss + 0.5, cdur - 0.08)
    fwd_dur = seg_end - safe_ss
    cycle_frames = max(2, int(round((fwd_dur * 2.0) * FPS)))
    vf = (
        f"[0:v]trim=start={safe_ss:.3f}:end={seg_end:.3f},setpts=PTS-STARTPTS,"
        f"fps={FPS},scale=1920:1080:flags=lanczos,setsar=1,split[f][r0];"
        f"[r0]reverse,trim=start_frame=1,setpts=PTS-STARTPTS[r];"
        f"[f][r]concat=n=2:v=1:a=0,loop=-1:size={cycle_frames}:start=0,"
        f"trim=0:{dur:.3f},setpts=PTS-STARTPTS,fps={FPS}[hv]"
    )
    run(["ffmpeg", "-y", "-v", "error", "-i", str(clip_path), "-filter_complex", vf,
         "-map", "[hv]", "-t", f"{dur:.3f}", "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(out)])
    return out

def render_host_track(clip_spec, out, dur):
    """Render an explicitly bound VTuber clip (or timed list of (clip, seg_dur, ss) segments).
    NEVER auto-cycles or rotates to unrelated clips."""
    if not isinstance(clip_spec, (list, tuple)):
        p = HOST[clip_spec] if isinstance(clip_spec, str) and clip_spec in HOST else Path(clip_spec)
        return _render_single_host_segment(p, out, dur, ss=0.0)
    # Explicit timed segments: [(clip_or_key, seg_dur_or_None, ss), ...]
    parts = []
    used = 0.0
    for i, seg in enumerate(clip_spec):
        ck = seg[0]
        sd = seg[1]
        ss = seg[2] if len(seg) > 2 else 0.0
        p = HOST[ck] if isinstance(ck, str) and ck in HOST else Path(ck)
        if sd is None or i == len(clip_spec) - 1:
            sd = max(0.1, dur - used)
        else:
            sd = min(sd, max(0.1, dur - used))
        sub = out.with_suffix(f".seg{i}.mp4")
        _render_single_host_segment(p, sub, sd, ss=ss)
        parts.append(sub)
        used += sd
    if len(parts) == 1:
        parts[0].replace(out)
        return out
    inputs = []
    fc = ""
    for i, p in enumerate(parts):
        inputs += ["-i", str(p)]
        fc += f"[{i}:v]fps={FPS},setsar=1,setpts=PTS-STARTPTS[h{i}];"
    fc += "".join(f"[h{i}]" for i in range(len(parts)))
    fc += f"concat=n={len(parts)}:v=1:a=0,trim=0:{dur:.3f},setpts=PTS-STARTPTS,fps={FPS}[hv]"
    run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", fc, "-map", "[hv]",
         "-t", f"{dur:.3f}", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(out)])
    return out

def render_host(clip, out, dur, speaker, kicker="", headline=""):
    ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    bottom_scrim(ov, 800, 190)
    d = ImageDraw.Draw(ov)
    series_pill(d)
    tag = "以太喵" if speaker == "cat" else "比特汪"
    accent = (125, 211, 252, 255) if speaker == "cat" else (250, 204, 21, 255)
    f = font(28)
    w = text_w(d, tag, f) + 44
    d.rounded_rectangle([1866 - w, 40, 1866, 94], radius=14, fill=(7, 17, 28, 215), outline=accent, width=3)
    d.text((1866 - w + 22, 50), tag, font=f, fill=accent)
    if kicker:
        pill(d, 54, 106, kicker, font(30), (7, 17, 28, 215), (254, 240, 138, 255), outline=(250, 204, 21, 200))
    if headline:
        d.text((56, 176), headline, font=font(40), fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 220))
    ovp = out.with_suffix(".ov.png")
    ov.save(ovp)
    track = out.with_suffix(".host.mp4")
    render_host_track(clip, track, dur)
    vf = "[0:v]setsar=1[bg];[1:v]format=rgba[ov];[bg][ov]overlay=0:0:shortest=1,format=yuv420p[v]"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(track), "-loop", "1", "-i", str(ovp), "-filter_complex", vf,
         "-map", "[v]", "-t", f"{dur:.3f}"] + ENC + [str(out)])
    return out

def render_pip(bg, host_clip, out, dur, speaker, kicker="", headline="", bg_ss=0.5, side="right"):
    """Real B-roll with an animated VTuber studio window composited on top, plus a bold key-phrase overlay."""
    W, H = 1920, 1080
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bottom_scrim(ov, 700, 200)
    d = ImageDraw.Draw(ov)
    series_pill(d)
    tx = 70 if side == "right" else 780
    y = 620
    if kicker:
        pill(d, tx, y, kicker, font(34), (220, 38, 38, 240), (255, 255, 255, 255), h=58)
        y += 76
    if headline:
        fnt = font(54)
        for ln in wrap(d, headline, fnt, 1080):
            d.text((tx, y), ln, font=fnt, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 230))
            y += 68
    pw, ph = 700, 394
    px = W - pw - 48 if side == "right" else 48
    py = 148
    d.rounded_rectangle([px - 8, py - 8, px + pw + 8, py + ph + 8], radius=22, outline=(250, 204, 21, 255), width=6)
    tag = "以太喵" if speaker == "cat" else "比特汪"
    accent = (125, 211, 252, 255) if speaker == "cat" else (250, 204, 21, 255)
    f = font(26)
    tw = text_w(d, tag, f) + 36
    d.rounded_rectangle([px + 16, py + ph - 52, px + 16 + tw, py + ph - 12], radius=12, fill=(7, 17, 28, 220), outline=accent, width=3)
    d.text((px + 34, py + ph - 48), tag, font=f, fill=accent)
    ovp = out.with_suffix(".ov.png")
    ov.save(ovp)
    track = out.with_suffix(".host.mp4")
    render_host_track(host_clip, track, dur)
    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=18, fill=255)
    maskp = out.with_suffix(".mask.png")
    mask.save(maskp)
    fc = (
        bg_filter() + ";"
        f"[2:v]fps={FPS},scale={pw}:{ph}:flags=lanczos,setsar=1,format=rgba[hc];"
        f"[3:v]format=gray[mk];[hc][mk]alphamerge[hca];"
        f"[bgv][hca]overlay={px}:{py}:shortest=1[b1];"
        f"[1:v]format=rgba[ov];[b1][ov]overlay=0:0:shortest=1,format=yuv420p[v]"
    )
    run(["ffmpeg", "-y", "-v", "error"] + bg_input(bg, bg_ss) + ["-loop", "1", "-i", str(ovp), "-i", str(track), "-loop", "1", "-i", str(maskp),
         "-filter_complex", fc, "-map", "[v]", "-t", f"{dur:.3f}"] + ENC + [str(out)])
    return out



def _load_panel(p):
    im = Image.open(p["img"]).convert("RGB")
    crop = p.get("crop")
    if crop:
        im = im.crop(tuple(crop))
        origin = (crop[0], crop[1])
    else:
        origin = (0, 0)
    im = ImageEnhance.Brightness(im).enhance(p.get("bright", 1.0))
    im = ImageEnhance.Contrast(im).enhance(p.get("contrast", 1.08))
    im = ImageEnhance.Sharpness(im).enhance(p.get("sharp", 1.45))
    return im, origin

def render_evidence(bg, out, dur, panels, bg_ss=0.5, kicker="", title="", note=""):
    """Large, tightly cropped evidence. Screenshots use the full width; notes sit in a bottom band above subtitles."""
    W, H = 1920, 1080
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    series_pill(d)
    notes = note if isinstance(note, list) else ([note] if note else [])

    hx = 250
    if kicker:
        pill(d, hx, 34, kicker, font(30), (220, 38, 38, 240), (255, 255, 255, 255), h=50)
        hx += text_w(d, kicker, font(30)) + 44 + 18
    if title:
        d.text((hx, 30), title, font=font(46), fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 220))

    bottom_scrim(base, 860, 225)
    top = 112
    bottom_limit = 755 if notes else 865
    avail_h = bottom_limit - top
    n = len(panels)
    gap = 26
    side = 28
    avail_w = W - side * 2

    loaded = []
    for p in panels:
        im, origin = _load_panel(p)
        loaded.append((p, im, origin))

    scales = [avail_h / im.height for _, im, _ in loaded]
    widths = [im.width * sc for (_, im, _), sc in zip(loaded, scales)]
    total_w = sum(widths) + gap * (n - 1)
    if total_w > avail_w:
        factor = (avail_w - gap * (n - 1)) / sum(widths)
        scales = [sc * factor for sc in scales]

    placed = []
    used_w = sum(im.width * sc for (_, im, _), sc in zip(loaded, scales)) + gap * (n - 1)
    x = side + max(0, (avail_w - used_w) / 2)
    for (p, im, origin), sc in zip(loaded, scales):
        nw, nh = max(2, int(round(im.width * sc))), max(2, int(round(im.height * sc)))
        assert abs((nw / nh) - (im.width / im.height)) < 0.025, f"Aspect distortion detected: {(im.width, im.height)} -> {(nw, nh)}"
        rim = im.resize((nw, nh), Image.Resampling.LANCZOS)
        rim = rim.filter(ImageFilter.UnsharpMask(radius=1.3, percent=150, threshold=2))
        y = top + (avail_h - nh) // 2
        placed.append((p, rim, int(x), int(y), sc, origin))
        x += nw + gap

    for p, im, x, y, sc, origin in placed:
        sh = Image.new("RGBA", (im.width + 70, im.height + 70), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([35, 35, im.width + 35, im.height + 35], radius=22, fill=(0, 0, 0, 200))
        sh = sh.filter(ImageFilter.GaussianBlur(16))
        base.paste(sh, (x - 35, y - 28), sh)
        rounded_paste(base, im, (x, y), 16)
        d.rounded_rectangle([x, y, x + im.width - 1, y + im.height - 1], radius=16, outline=(248, 113, 113, 255), width=5)
        if False and p.get("caption"):
            cap = p["caption"]
            fc = font(28)
            cw = text_w(d, cap, fc) + 28
            cy = y + 10
            d.rounded_rectangle([x + 10, cy, x + 10 + cw, cy + 40], radius=10, fill=(15, 23, 42, 225), outline=(250, 204, 21, 230), width=2)
            d.text((x + 24, cy + 3), cap, font=fc, fill=(254, 240, 138, 255))

    basep = out.with_suffix(".base.png")
    base.save(basep)

    nfr = max(1, int(round(dur * FPS)))
    ov_path = out.with_suffix(".anim.mov")
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-c:v", "qtrle", str(ov_path)], stdin=subprocess.PIPE)
    boxes = []
    for p, im, x, y, sc, origin in placed:
        for bx in p.get("boxes", []):
            x0, y0, x1, y1, t_app = bx[:5]
            lab = bx[5] if len(bx) > 5 else ""
            boxes.append((
                x + (x0 - origin[0]) * sc,
                y + (y0 - origin[1]) * sc,
                x + (x1 - origin[0]) * sc,
                y + (y1 - origin[1]) * sc,
                t_app, lab,
            ))
    for fi in range(nfr):
        t = fi / FPS
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(ov)
        for bi, (sx0, sy0, sx1, sy1, t_app, lab) in enumerate(boxes):
            if t < t_app:
                continue
            prog = min(1.0, (t - t_app) / 0.35)
            pts = [(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1), (sx0, sy0)]
            segs = [math.dist(pts[i], pts[i + 1]) for i in range(4)]
            total = sum(segs) or 1
            rem = total * prog
            for i in range(4):
                if rem <= 0:
                    break
                L = segs[i]
                f_ = min(1.0, rem / L) if L else 1
                ax, ay = pts[i]
                bx_, by_ = pts[i + 1]
                dd.line([(ax, ay), (ax + (bx_ - ax) * f_, ay + (by_ - ay) * f_)], fill=(255, 59, 48, 255), width=8)
                rem -= L
            if prog >= 1.0:
                nb = str(bi + 1)
                rr = 24
                bx0 = min(W - rr - 4, sx1 + 6)
                by0 = max(rr + 4, sy0 - 6)
                dd.ellipse([bx0 - rr, by0 - rr, bx0 + rr, by0 + rr], fill=(220, 38, 38, 255), outline=(255, 255, 255, 255), width=3)
                fnum = font(30)
                bb = dd.textbbox((0, 0), nb, font=fnum)
                dd.text((bx0 - (bb[2] - bb[0]) / 2 - bb[0], by0 - (bb[3] - bb[1]) / 2 - bb[1]), nb, font=fnum, fill=(255, 255, 255, 255))
            if False and lab and prog >= 1.0:
                fl = font(30)
                tw = text_w(dd, lab, fl) + 28
                lx = max(8, min(sx0, W - tw - 8))
                ly = min(sy1 + 8, bottom_limit - 48)
                dd.rounded_rectangle([lx, ly, lx + tw, ly + 44], radius=10, fill=(220, 38, 38, 245))
                dd.text((lx + 14, ly + 4), lab, font=fl, fill=(255, 255, 255, 255))
        if notes:
            fn = font(34)
            chips = [(k, nt, text_w(dd, nt, fn) + 78) for k, nt in enumerate(notes)]
            # wrap chips onto rows if needed
            rows = [[]]
            row_w = 0
            for c in chips:
                if rows[-1] and row_w + 16 + c[2] > 1840:
                    rows.append([])
                    row_w = 0
                rows[-1].append(c)
                row_w += c[2] + 16
            cy = 772 if len(rows) == 1 else 760
            for row in rows:
                total_cw = sum(c[2] for c in row) + 16 * (len(row) - 1)
                cx = max(24, (W - total_cw) / 2)
                for k, nt, cw in row:
                    t_app = 0.3 + k * max(0.5, (dur - 1.0) / max(1, len(notes)))
                    if t >= t_app:
                        dd.rounded_rectangle([cx, cy, cx + cw, cy + 62], radius=16, fill=(7, 17, 28, 235), outline=(250, 204, 21, 230), width=3)
                        dd.ellipse([cx + 12, cy + 11, cx + 52, cy + 51], fill=(250, 204, 21, 255))
                        nb = str(k + 1)
                        dd.text((cx + 32 - text_w(dd, nb, font(26)) / 2, cy + 15), nb, font=font(26), fill=(15, 23, 42, 255))
                        dd.text((cx + 62, cy + 10), nt, font=fn, fill=(248, 250, 252, 255))
                    cx += cw + 16
                cy += 70
        proc.stdin.write(ov.tobytes())
    proc.stdin.close()
    proc.wait()
    cmd = ["ffmpeg", "-y", "-v", "error"] + bg_input(bg, bg_ss) + ["-loop", "1", "-i", str(basep), "-i", str(ov_path),
           "-filter_complex", bg_filter(0.30, 8) + ";[bgv][1:v]overlay=0:0:shortest=1[b];[b][2:v]overlay=0:0:shortest=1,format=yuv420p[v]",
           "-map", "[v]", "-t", f"{dur:.3f}"] + ENC + [str(out)]
    run(cmd)
    return out


def render_steps(bg, out, dur, kicker, title, steps, bg_ss=0.5, cols=1):
    """Flow / checklist over moving footage; steps appear one by one."""
    W, H = 1920, 1080
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bottom_scrim(base, 860, 225)
    d = ImageDraw.Draw(base)
    series_pill(d)
    if kicker:
        pill(d, 54, 112, kicker, font(32), (220, 38, 38, 240), (255, 255, 255, 255))
    d.text((56, 180), title, font=font(60), fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 220))
    basep = out.with_suffix(".base.png")
    base.save(basep)
    nfr = max(1, int(round(dur * FPS)))
    ov_path = out.with_suffix(".anim.mov")
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-c:v", "qtrle", str(ov_path)], stdin=subprocess.PIPE)
    n = len(steps)
    for fi in range(nfr):
        t = fi / FPS
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(ov)
        if cols == 1:
            y0 = 290
            bh = min(110, int((845 - y0) / n) - 14)
            for k, st in enumerate(steps):
                t_app = 0.3 + k * max(0.6, (dur - 1.2) / n)
                if t < t_app:
                    continue
                y = y0 + k * (bh + 14)
                dd.rounded_rectangle([120, y, 1800, y + bh], radius=18, fill=(7, 17, 28, 225), outline=(56, 189, 248, 200), width=3)
                dd.ellipse([146, y + bh / 2 - 32, 210, y + bh / 2 + 32], fill=(250, 204, 21, 255))
                num = str(k + 1)
                fn = font(40)
                dd.text((178 - text_w(dd, num, fn) / 2, y + bh / 2 - 28), num, font=fn, fill=(15, 23, 42, 255))
                head, _, sub = st.partition("|")
                dd.text((236, y + (bh - 52) / 2 if not sub else y + 8), head, font=font(42), fill=(255, 255, 255, 255))
                if sub:
                    dd.text((236, y + 58), sub, font=font(30), fill=(186, 230, 253, 255))
                if k < n - 1 and t >= 0.3 + (k + 1) * max(0.6, (dur - 1.2) / n):
                    cx = 178
                    dd.line([(cx, y + bh), (cx, y + bh + 14)], fill=(250, 204, 21, 255), width=6)
        else:
            cw = 860
            bh = 200
            for k, st in enumerate(steps):
                t_app = 0.3 + k * max(0.6, (dur - 1.2) / n)
                if t < t_app:
                    continue
                cx = 80 + (k % 2) * (cw + 40)
                cy = 300 + (k // 2) * (bh + 36)
                dd.rounded_rectangle([cx, cy, cx + cw, cy + bh], radius=20, fill=(7, 17, 28, 228), outline=(248, 113, 113, 220), width=4)
                dd.ellipse([cx + 26, cy + 26, cx + 98, cy + 98], fill=(220, 38, 38, 255))
                num = str(k + 1)
                fn = font(44)
                dd.text((cx + 62 - text_w(dd, num, fn) / 2, cy + 34), num, font=fn, fill=(255, 255, 255, 255))
                head, _, sub = st.partition("|")
                dd.text((cx + 120, cy + 32), head, font=font(46), fill=(255, 255, 255, 255))
                if sub:
                    for j, ln in enumerate(wrap(dd, sub, font(32), cw - 150)):
                        dd.text((cx + 120, cy + 104 + j * 42), ln, font=font(32), fill=(254, 240, 138, 255))
        proc.stdin.write(ov.tobytes())
    proc.stdin.close()
    proc.wait()
    cmd = ["ffmpeg", "-y", "-v", "error"] + bg_input(bg, bg_ss) + ["-loop", "1", "-i", str(basep), "-i", str(ov_path),
           "-filter_complex", bg_filter(0.25, 5) + ";[bgv][1:v]overlay=0:0:shortest=1[b];[b][2:v]overlay=0:0:shortest=1,format=yuv420p[v]",
           "-map", "[v]", "-t", f"{dur:.3f}"] + ENC + [str(out)]
    run(cmd)
    return out


def render_url_compare(bg, out, dur, kicker="真假網址解剖", title="只看「第一個單斜線前」最後兩段網域", bg_ss=0.5):
    """Split-screen Real .gov.tw vs. Fake -gov.com URL anatomy comparison over live B-roll."""
    W, H = 1920, 1080
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bottom_scrim(ov, 860, 225)
    d = ImageDraw.Draw(ov)
    series_pill(d)
    hx = 250
    if kicker:
        pill(d, hx, 34, kicker, font(30), (220, 38, 38, 240), (255, 255, 255, 255), h=50)
        hx += text_w(d, kicker, font(30)) + 62
    d.text((hx, 30), title, font=font(44), fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 220))

    # Left card: REAL .gov.tw (emerald green)
    lx, rx, cy, cw, ch = 64, 988, 148, 868, 685
    d.rounded_rectangle([lx, cy, lx + cw, cy + ch], radius=26, fill=(7, 25, 24, 232), outline=(34, 197, 94, 255), width=6)
    pill(d, lx + 34, cy + 32, "✓ 官方真網址", font(36), (22, 163, 74, 255), (255, 255, 255, 255), h=60)
    d.text((lx + 36, cy + 124), "政府機關專用網域", font=font(40), fill=(187, 247, 208, 255))

    # URL box left
    d.rounded_rectangle([lx + 34, cy + 196, lx + cw - 34, cy + 318], radius=18, fill=(15, 23, 42, 250), outline=(34, 197, 94, 200), width=3)
    d.text((lx + 62, cy + 224), "https://www.mof", font=font(50), fill=(226, 232, 240, 255))
    gx = lx + 62 + text_w(d, "https://www.mof", font(50))
    d.rounded_rectangle([gx + 4, cy + 216, gx + text_w(d, ".gov.tw", font(54)) + 26, cy + 298], radius=12, fill=(22, 163, 74, 255))
    d.text((gx + 14, cy + 222), ".gov.tw", font=font(54), fill=(255, 255, 255, 255))

    # Annotations left
    left_pts = [
        ("斜線前結尾一定是 .gov.tw", (134, 239, 172, 255)),
        ("私人與詐騙集團無法註冊 .gov.tw", (241, 245, 249, 255)),
        ("自己打開瀏覽器手動輸入查詢", (241, 245, 249, 255)),
        ("例：mof.gov.tw / 165.npa.gov.tw", (186, 230, 253, 255)),
    ]
    yy = cy + 358
    for txt, col in left_pts:
        d.text((lx + 42, yy), "● " + txt, font=font(33), fill=col)
        yy += 72

    # Right card: FAKE -gov.com (crimson red)
    d.rounded_rectangle([rx, cy, rx + cw, cy + ch], radius=26, fill=(32, 10, 16, 234), outline=(239, 68, 68, 255), width=6)
    pill(d, rx + 34, cy + 32, "× 釣魚假網址（100%詐騙）", font(36), (220, 38, 38, 255), (255, 255, 255, 255), h=60)
    d.text((rx + 36, cy + 124), "刻意塞進「gov」混淆視聽", font=font(40), fill=(254, 202, 202, 255))

    # URL box right #1
    d.rounded_rectangle([rx + 34, cy + 196, rx + cw - 34, cy + 300], radius=18, fill=(15, 23, 42, 250), outline=(239, 68, 68, 200), width=3)
    d.text((rx + 56, cy + 216), "10000-gov", font=font(48), fill=(203, 213, 225, 255))
    fx1 = rx + 56 + text_w(d, "10000-gov", font(48))
    d.rounded_rectangle([fx1 + 4, cy + 210, fx1 + text_w(d, ".com", font(50)) + 24, cy + 286], radius=12, fill=(220, 38, 38, 255))
    d.text((fx1 + 14, cy + 214), ".com", font=font(50), fill=(255, 255, 255, 255))
    d.text((fx1 + text_w(d, ".com", font(50)) + 42, cy + 226), "財政部查獲", font=font(28), fill=(252, 165, 165, 255))

    # URL box right #2
    d.rounded_rectangle([rx + 34, cy + 318, rx + cw - 34, cy + 422], radius=18, fill=(15, 23, 42, 250), outline=(239, 68, 68, 200), width=3)
    d.text((rx + 56, cy + 338), "cdic-gov", font=font(48), fill=(203, 213, 225, 255))
    fx2 = rx + 56 + text_w(d, "cdic-gov", font(48))
    d.rounded_rectangle([fx2 + 4, cy + 332, fx2 + text_w(d, ".com", font(50)) + 24, cy + 408], radius=12, fill=(220, 38, 38, 255))
    d.text((fx2 + 14, cy + 336), ".com", font=font(50), fill=(255, 255, 255, 255))
    d.text((fx2 + text_w(d, ".com", font(50)) + 30, cy + 338), "/tw", font=font(48), fill=(148, 163, 184, 255))
    d.text((fx2 + text_w(d, ".com", font(50)) + 122, cy + 348), "硬塞/tw騙人", font=font(28), fill=(252, 165, 165, 255))

    right_pts = [
        ("斜線前結尾是 .com / .top / .xyz → 全假！", (254, 202, 202, 255)),
        ("後面硬加 /tw 只是路徑，不是台灣政府網域", (241, 245, 249, 255)),
        ("點進去就騙信用卡號、CVC、網銀與 OTP", (250, 204, 21, 255)),
    ]
    yy = cy + 452
    for txt, col in right_pts:
        d.text((rx + 42, yy), "× " + txt, font=font(32), fill=col)
        yy += 72

    ovp = out.with_suffix(".urlcmp.png")
    ov.save(ovp)
    cmd = ["ffmpeg", "-y", "-v", "error"] + bg_input(bg, bg_ss) + ["-loop", "1", "-i", str(ovp),
           "-filter_complex", bg_filter(dark=0.32, blur=6) + ";[bgv][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
           "-map", "[v]", "-t", f"{dur:.3f}"] + ENC + [str(out)]
    run(cmd)
    return out
