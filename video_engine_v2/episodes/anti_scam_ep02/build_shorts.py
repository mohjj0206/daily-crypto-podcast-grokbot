#!/usr/bin/env python3
"""Companion 9:16 Shorts for 防詐騙宣導: 普發現金 1 萬元假簡訊／假網址釣魚.

Layout: screenshots and key labels stay in y=140..1360.
Raised subtitles (MarginV=420) occupy y=1380..1520.
y=1520..1920 stays clear for the Shorts UI.
"""
import json, math, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

sys.path.insert(0, "/workspace/anti_scam_ep02")
from engine_parts import BROLL, SHOTS, HOST, OUT, WORK, ROOT, REPO, FPS, SR, font, run, dur_of, lufs_of, render_host_track, text_w, pill
from shorts_parts import W, H, SW, base_overlay, paste_round

TTS = ROOT / "tts"
SCRIPT = json.loads((ROOT / "script.json").read_text())
SB = {b["id"]: b for b in SCRIPT["shorts_beats"]}
GAP = 0.16

def load_wav(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(p), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"]), np.float32)

def note_card(d, x, y, w, num, text, color=(250, 204, 21, 255), h=96):
    f = font(42)
    d.rounded_rectangle([x, y, x + w, y + h], radius=20, fill=(8, 15, 30, 234), outline=color, width=4)
    d.ellipse([x + 16, y + (h - 54) / 2, x + 70, y + (h - 54) / 2 + 54], fill=(220, 38, 38, 255))
    nb = str(num)
    bb = d.textbbox((0, 0), nb, font=font(34))
    cy = y + h / 2
    d.text((x + 43 - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), nb, font=font(34), fill=(255, 255, 255, 255))
    d.text((x + 88, y + (h - 52) / 2), text, font=f, fill=(255, 255, 255, 255))
    return y + h + 16

def shot_image(path, crop=None, max_w=940, max_h=740, bright=1.08):
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    sc = min(max_w / im.width, max_h / im.height)
    nw, nh = max(2, int(round(im.width * sc))), max(2, int(round(im.height * sc)))
    assert abs((nw / nh) - (im.width / im.height)) < 0.025, f"Shorts aspect distortion: {(im.width, im.height)} -> {(nw, nh)}"
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(bright)
    im = ImageEnhance.Sharpness(im).enhance(1.35)
    return im

def render_clip(name, dur, bg, ov, host_clip=None, ss=0.5, host_y=740):
    bp = SW / f"{name}.png"
    ov.save(bp)
    out = SW / f"{name}.mp4"
    inputs = ["-stream_loop", "-1", "-ss", str(ss), "-i", str(bg), "-loop", "1", "-i", str(bp)]
    fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,boxblur=4:2,eq=brightness=-0.24:saturation=0.8[bg];"
          f"[bg][1:v]overlay=0:0:shortest=1")
    if host_clip:
        htrack = SW / f"{name}_host.mp4"
        render_host_track(host_clip, htrack, dur)
        inputs += ["-i", str(htrack)]
        fc += f"[b0];[2:v]scale=960:-2,fps={FPS},setsar=1[h];[b0][h]overlay=60:{host_y}:shortest=1"
    fc += ",format=yuv420p[v]"
    run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", fc, "-map", "[v]", "-t", f"{dur:.3f}",
         "-r", str(FPS), "-fps_mode", "cfr", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(out)])
    return out

# Compute placements
order = ["sh01", "sh02", "sh03", "sh04", "sh05", "sh06"]
durs = {bid: dur_of(TTS / f"{bid}_{SB[bid]['speaker']}.wav") for bid in order}
t = 0.0
placements = {}
for i, bid in enumerate(order):
    placements[bid] = (t, durs[bid])
    t += durs[bid] + (GAP if i < len(order) - 1 else 0.45)
total_dur = t
print(f"Shorts total duration: {total_dur:.2f}s")
assert total_dur <= 45.0, f"Shorts too long: {total_dur:.2f}s > 45s!"

# Scene 1: sh01 (cat shocked — real phishing SMS screenshot)
ov1 = base_overlay("刑事局警示", [("普發1萬元假簡訊！", (255, 255, 255, 255)), ("有 gov 千萬別點", (250, 204, 21, 255))])
im1 = shot_image(SHOTS["sms_side"], crop=(10, 15, 455, 620), max_w=720, max_h=740)
paste_round(ov1, im1, ((W - im1.width)//2, 480))
c1 = render_clip("sh01", durs["sh01"] + GAP, BROLL["mixkit_39780_messages_arrive_phone"], ov1, ss=0.5)

# Scene 2: sh02 (dog warning — stern dual_dog_warn)
ov2 = base_overlay("別慌，先停下來", [("網址有 gov", (255, 255, 255, 255)), ("照樣可能是假的！", (248, 113, 113, 255))])
c2 = render_clip("sh02", durs["sh02"] + GAP, BROLL["mixkit_22970_hacker_dark_room"], ov2, host_clip="dual_dog_warn", ss=0.4, host_y=580)

# Scene 3: sh03 (cat serious — fake cdic-gov.com/tw credit card page)
ov3 = base_overlay("真實釣魚網站", [("cdic-gov.com", (248, 113, 113, 255)), ("結尾是 .com 不是 .gov.tw", (250, 204, 21, 255))])
im3 = shot_image(SHOTS["sms_side"], crop=(465, 15, 920, 880), max_w=680, max_h=740)
paste_round(ov3, im3, ((W - im3.width)//2, 480))
c3 = render_clip("sh03", durs["sh03"] + GAP, BROLL["mixkit_23466_phone_with_credit_card"], ov3, ss=0.5)

# Scene 4: sh04 (dog emphasize — 2 bright-line rules)
ov4 = base_overlay("必背 2 條紅線", [("認明結尾 .gov.tw", (125, 211, 252, 255)), ("其餘一律是詐騙！", (250, 204, 21, 255))])
d4 = ImageDraw.Draw(ov4)
y4 = 520
y4 = note_card(d4, 60, y4, 960, 1, "政府絕不發簡訊附連結領錢", (250, 204, 21, 255))
y4 = note_card(d4, 60, y4, 960, 2, "官網結尾一定是 .gov.tw", (34, 197, 94, 255))
y4 = note_card(d4, 60, y4, 960, 3, "要卡號／CVC／OTP＝100%詐騙", (248, 113, 113, 255))
c4 = render_clip("sh04", durs["sh04"] + GAP, BROLL["mixkit_4827_hands_typing_laptop"], ov4, ss=0.4)

# Scene 5: sh05 (cat explain — zoomed 3-column MOF timeline + bold mobile callout cards)
ov5 = base_overlay("財政部官方時程", [("1/20 才開放預登記", (255, 255, 255, 255)), ("一路領到 8/31 不用急", (134, 239, 172, 255))])
im5 = shot_image(SHOTS["mof_card"], crop=(530, 840, 3740, 2110), max_w=1000, max_h=430)
paste_round(ov5, im5, ((W - im5.width)//2, 480), outline=(34, 197, 94, 255))
d5 = ImageDraw.Draw(ov5)
y5 = 480 + im5.height + 28
y5 = note_card(d5, 50, y5, 980, 1, "1/20預登記・2/15 ATM・2/22郵局", (34, 197, 94, 255), h=92)
y5 = note_card(d5, 50, y5, 980, 2, "政府絕不會發簡訊附連結", (250, 204, 21, 255), h=92)
y5 = note_card(d5, 50, y5, 980, 3, "官方網址結尾認明 .gov.tw", (125, 211, 252, 255), h=92)
c5 = render_clip("sh05", durs["sh05"] + GAP, BROLL["mixkit_18263_counting_coins"], ov5, ss=0.5)

# Scene 6: sh06 (dog emergency warning — stern dual_dog_warn, NEVER smiling/waving)
ov6 = base_overlay("誤填卡號止血 SOP", [("打卡片背面停卡＋165", (250, 204, 21, 255)), ("訂閱幣圈報報看完整版", (125, 211, 252, 255))])
c6 = render_clip("sh06", durs["sh06"] + 0.45, BROLL["mixkit_27317_friends_sharing_text"], ov6, host_clip="dual_dog_warn", ss=0.5, host_y=580)

# Concat video
lst = SW / "shorts_concat.txt"
lst.write_text("\n".join(f"file '{c}'" for c in [c1, c2, c3, c4, c5, c6]) + "\n")
vcat = SW / "shorts_video.mp4"
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vcat)])

# Mix audio & normalize to -14 LUFS
n_samples = int(math.ceil(total_dur * SR))
mix = np.zeros(n_samples, dtype=np.float32)
for bid in order:
    st, d = placements[bid]
    arr = load_wav(TTS / f"{bid}_{SB[bid]['speaker']}.wav")
    i0 = int(round(st * SR))
    i1 = min(n_samples, i0 + len(arr))
    mix[i0:i1] += arr[: i1 - i0]

raw_wav = SW / "shorts_raw.wav"
with wave.open(str(raw_wav), "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes(np.clip(mix * 32767, -32768, 32767).astype(np.int16).tobytes())

norm_wav = SW / "shorts_norm.wav"
run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", str(norm_wav)])

nosub = OUT / "shorts_nosub.mp4"
run(["ffmpeg", "-y", "-v", "error", "-i", str(vcat), "-i", str(norm_wav),
     "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(nosub)])

(WORK / "shorts_timeline.json").write_text(json.dumps({"placements": placements, "total": total_dur}, indent=2))
print("Built shorts_nosub.mp4:", round(dur_of(nosub), 2), "s, LUFS:", lufs_of(nosub))
