#!/usr/bin/env python3
"""Render flagship 1280x720 custom thumbnail for 《加密貨幣深入介紹：XRP 瑞波幣》."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

REPO = Path("/workspace/daily-crypto-podcast-grokbot")
BG_PATH = REPO / "assets/crypto_deep_dive_xrp/xrp_thumb_bg.jpg"
CAT_PATH = REPO / "assets/channel_character_assets/cat_single.png"
DOG_PATH = REPO / "assets/channel_character_assets/dog_single.png"
OUT_PATH = REPO / "out_crypto_deep_dive_xrp/thumbnail.jpg"
ARCHIVE_OUT = REPO / "assets/crypto_deep_dive_xrp/thumbnail.jpg"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

W, H = 1280, 720
bg = Image.open(BG_PATH).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
bg = ImageEnhance.Contrast(bg).enhance(1.12)
bg = ImageEnhance.Color(bg).enhance(1.10)

canvas = bg.convert("RGBA")

# Dark editorial left gradient so Traditional Chinese typography pops at mobile size
grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(grad)
for x in range(W):
    if x < 640:
        alpha = int(222 - (x / 640) * 65)
    elif x < 920:
        alpha = int(157 - ((x - 640) / 280) * 125)
    else:
        alpha = 32
    gd.line([(x, 0), (x, H)], fill=(6, 12, 24, max(0, alpha)))
# Subtle bottom vignette
for y in range(520, H):
    a = int(((y - 520) / 200) * 145)
    gd.line([(0, y), (W, y)], fill=(5, 10, 20, a))
canvas = Image.alpha_composite(canvas, grad)

# Subtle crisp top accent bar
draw = ImageDraw.Draw(canvas)
draw.rectangle([0, 0, W, 6], fill=(56, 189, 248, 255))

# Top-left series pill (ZERO EP numbering!)
f_pill = ImageFont.truetype(FONT_BOLD, 30)
pill_text = "加密貨幣深入介紹"
pb = draw.textbbox((0, 0), pill_text, font=f_pill)
pw = pb[2] - pb[0] + 44
draw.rounded_rectangle([54, 42, 54 + pw, 98], radius=14, fill=(14, 116, 144, 240), outline=(125, 211, 252, 255), width=2)
draw.text((76, 51), pill_text, font=f_pill, fill=(240, 249, 255, 255))

# Secondary badge next to pill
f_sub_pill = ImageFont.truetype(FONT_BOLD, 26)
sp_text = "35分鐘深度紀錄片"
sb = draw.textbbox((0, 0), sp_text, font=f_sub_pill)
spw = sb[2] - sb[0] + 34
draw.rounded_rectangle([54 + pw + 14, 46, 54 + pw + 14 + spw, 94], radius=12, fill=(15, 23, 42, 220), outline=(250, 204, 21, 220), width=2)
draw.text((54 + pw + 31, 54), sp_text, font=f_sub_pill, fill=(253, 224, 71, 255))

def draw_outlined(xy, text, font, fill, stroke_fill=(4, 8, 16, 255), stroke_w=8, shadow=(0, 6)):
    x, y = xy
    if shadow:
        draw.text((x + shadow[0], y + shadow[1]), text, font=font, fill=(0, 0, 0, 175), stroke_width=stroke_w, stroke_fill=(0, 0, 0, 175))
    draw.text((x, y), text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)

# Main hero headline (ultra-readable on mobile!)
f_hero = ImageFont.truetype(FONT_BOLD, 124)
f_line2 = ImageFont.truetype(FONT_BOLD, 102)
f_line3 = ImageFont.truetype(FONT_BOLD, 88)

draw_outlined((50, 118), "XRP 瑞波幣", f_hero, (255, 255, 255, 255), stroke_w=10)
draw_outlined((52, 264), "銀行救星？", f_line2, (56, 189, 248, 255), stroke_w=9)
draw_outlined((52, 384), "還是爭議神話？", f_line3, (250, 204, 21, 255), stroke_w=9)

# Bottom key-fact strip (3 crisp tags, zero clutter)
f_tag = ImageFont.truetype(FONT_BOLD, 28)
tags = [
    ("4年SEC官司終結", (239, 68, 68, 235)),
    ("550億託管鎖倉", (30, 64, 175, 235)),
    ("3秒跨境結算", (16, 185, 129, 235)),
]
tx = 54
for label, bg_c in tags:
    tb = draw.textbbox((0, 0), label, font=f_tag)
    tw = tb[2] - tb[0] + 32
    draw.rounded_rectangle([tx, 520, tx + tw, 574], radius=12, fill=bg_c, outline=(255, 255, 255, 160), width=2)
    draw.text((tx + 16, 529), label, font=f_tag, fill=(255, 255, 255, 255))
    tx += tw + 14

# Bottom-left channel signature
f_brand = ImageFont.truetype(FONT_BOLD, 30)
draw.text((54, 622), "幣圈報報 ｜ 以太喵 × 比特汪", font=f_brand, fill=(226, 232, 240, 245))

# Bottom-right clean circular host badges (以太喵 & 比特汪) so brand is unmistakable without covering XRP emblem
def paste_host_badge(img_path: Path, cx: int, cy: int, size: int, border_rgb):
    im = Image.open(img_path).convert("RGBA")
    # Center-crop square focusing upper-center (face)
    w, h = im.size
    side = min(w, h)
    left = (w - side) // 2
    top = max(0, int((h - side) * 0.25))
    im = im.crop((left, top, left + side, top + side)).resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size - 1, size - 1], fill=255)
    ring = Image.new("RGBA", (size + 14, size + 14), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([0, 0, size + 13, size + 13], fill=(10, 18, 34, 240), outline=border_rgb + (255,), width=5)
    ring.paste(im, (7, 7), mask)
    canvas.alpha_composite(ring, (cx - (size + 14) // 2, cy - (size + 14) // 2))

paste_host_badge(CAT_PATH, 998, 566, 126, (56, 189, 248))
paste_host_badge(DOG_PATH, 1144, 566, 126, (250, 204, 21))

OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
canvas.convert("RGB").save(OUT_PATH, quality=94, subsampling=0)
canvas.convert("RGB").save(ARCHIVE_OUT, quality=94, subsampling=0)
print("Saved thumbnail:", OUT_PATH, OUT_PATH.stat().st_size, "bytes")
