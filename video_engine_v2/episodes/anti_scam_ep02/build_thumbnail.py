#!/usr/bin/env python3
"""Thumbnail for 防詐騙宣導: 普發現金 1 萬元假簡訊／假網址釣魚."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from pathlib import Path

REPO = Path("/workspace/daily-crypto-podcast-grokbot")
A = Path("/workspace/anti_scam_ep02/assets/screens")
OUT = Path("/workspace/anti_scam_ep02/output")
OUT.mkdir(parents=True, exist_ok=True)
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

def font(sz):
    return ImageFont.truetype(FB, sz, index=0)

def circle(path, size):
    im = Image.open(path).convert("RGB").resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size - 1, size - 1], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out

def rmask(size, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0]-1, size[1]-1], radius=r, fill=255)
    return m

W, H = 1280, 720
bg = Image.new("RGB", (W, H), (8, 13, 28))
glow = Image.new("RGB", (W, H), (8, 13, 28))
gd = ImageDraw.Draw(glow)
gd.ellipse([680, -140, 1440, 820], fill=(155, 22, 32))
gd.ellipse([-180, 360, 460, 860], fill=(18, 52, 96))
glow = glow.filter(ImageFilter.GaussianBlur(130))
bg = Image.blend(bg, glow, 0.65)
d = ImageDraw.Draw(bg)

# Series pill
pill = "防詐騙宣導"
fp = font(34)
tb = d.textbbox((0, 0), pill, font=fp)
d.rounded_rectangle([48, 36, 48 + tb[2]-tb[0] + 44, 94], radius=16, fill=(250, 204, 21))
d.text((70, 44), pill, font=fp, fill=(15, 23, 42))

# Urgent red secondary pill beside series pill
pill2 = "刑事局警示"
tb2 = d.textbbox((0, 0), pill2, font=font(30))
px2 = 48 + tb[2]-tb[0] + 44 + 16
d.rounded_rectangle([px2, 40, px2 + tb2[2]-tb2[0] + 36, 90], radius=14, fill=(220, 38, 38))
d.text((px2 + 18, 46), pill2, font=font(30), fill=(255, 255, 255))

# Line 1: 普發1萬元 假簡訊!
f1 = font(84)
d.text((48, 118), "普發1萬", font=f1, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
x1 = 48 + d.textlength("普發1萬", font=f1)
d.text((x1 + 8, 118), "假簡訊！", font=f1, fill=(255, 88, 88), stroke_width=5, stroke_fill=(0, 0, 0))

# Line 2: 網址有「gov」照樣假
f2 = font(66)
d.text((48, 228), "網址有", font=f2, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
x2 = 48 + d.textlength("網址有", font=f2)
# highlight badge behind gov
gov_txt = " gov "
gw = d.textlength(gov_txt, font=f2)
d.rounded_rectangle([x2 + 6, 240, x2 + 6 + gw + 8, 314], radius=14, fill=(220, 38, 38))
d.text((x2 + 10, 228), gov_txt, font=f2, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
x2b = x2 + 6 + gw + 14
d.text((x2b, 228), "照樣假", font=f2, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))

# Line 3: 先別點！認明 .gov.tw
f3 = font(68)
d.text((48, 326), "先別點！", font=f3, fill=(250, 204, 21), stroke_width=4, stroke_fill=(0, 0, 0))
x3 = 48 + d.textlength("先別點！", font=f3)
d.text((x3 + 4, 330), "認明 .gov.tw", font=font(60), fill=(125, 211, 252), stroke_width=4, stroke_fill=(0, 0, 0))

# Bottom left: hosts + tagline
cat = circle(REPO / "cat_single.png", 142)
dog = circle(REPO / "dog_single.png", 142)
bg.paste(cat, (48, 526), cat)
bg.paste(dog, (176, 526), dog)
d = ImageDraw.Draw(bg)
d.ellipse([48, 526, 190, 668], outline=(125, 211, 252), width=5)
d.ellipse([176, 526, 318, 668], outline=(250, 204, 21), width=5)
d.text((342, 548), "以太喵 × 比特汪", font=font(38), fill=(255, 255, 255))
d.text((342, 602), "4紅旗看穿＋誤踩止血 SOP", font=font(30), fill=(250, 204, 21))

# Right side: Real MyGoPen phishing SMS + fake gov.com card-stealing screenshot
shot = Image.open(A / "mygopen_sms_side.png").convert("RGB")
# Left half of mygopen_sms_side.png is the real SMS (0..465), right half is fake webpage (465..930)
# Show the full side-by-side phone pair cleanly framed!
cx0, cy0, cx1, cy1 = 14, 18, 916, 955
crop = shot.crop((cx0, cy0, cx1, cy1))
target_w = 488
scale = target_w / crop.width
th = int(crop.height * scale)
if th > 650:
    th = 650
    scale = th / crop.height
    target_w = int(crop.width * scale)
crop = crop.resize((target_w, th), Image.Resampling.LANCZOS)
crop = ImageEnhance.Contrast(crop).enhance(1.10)
crop = ImageEnhance.Brightness(crop).enhance(1.06)
crop = ImageEnhance.Sharpness(crop).enhance(1.35)

px = W - target_w - 34
py = (H - th) // 2 + 12
sh = Image.new("RGBA", (target_w + 80, th + 80), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([40, 40, target_w + 40, th + 40], radius=28, fill=(0, 0, 0, 210))
sh = sh.filter(ImageFilter.GaussianBlur(20))
bg.paste(sh, (px - 40, py - 26), sh)
bg.paste(crop, (px, py), rmask((target_w, th), 24))
d = ImageDraw.Draw(bg)
d.rounded_rectangle([px, py, px + target_w - 1, py + th - 1], radius=24, outline=(248, 113, 113), width=6)

def rbox(x0, y0, x1, y1):
    sx = px + (x0 - cx0) * scale
    sy = py + (y0 - cy0) * scale
    ex = px + (x1 - cx0) * scale
    ey = py + (y1 - cy0) * scale
    d.rounded_rectangle([sx, sy, ex, ey], radius=8, outline=(255, 45, 45), width=5)

# Highlight fake URL in SMS and credit card form in fake webpage
rbox(28, 348, 355, 442)
rbox(476, 550, 902, 804)

# Top-right badge on screenshot frame
tag = "真實釣魚簡訊＋假網站"
ft = font(26)
tt = d.textbbox((0, 0), tag, font=ft)
twd = tt[2]-tt[0] + 32
lx = px + (target_w - twd) // 2
d.rounded_rectangle([lx, py - 24, lx + twd, py + 22], radius=12, fill=(220, 38, 38), outline=(255, 255, 255), width=3)
d.text((lx + 16, py - 18), tag, font=ft, fill=(255, 255, 255))

bg.save(OUT / "thumbnail.png")
bg.save(OUT / "thumbnail.jpg", quality=92)
print("Saved thumbnail.png:", (OUT / "thumbnail.png").stat().st_size, "bytes, size:", bg.size)
