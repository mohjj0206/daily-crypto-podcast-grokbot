#!/usr/bin/env python3
"""Render Magazine-Grade 1280x720 Thumbnail for 喵懂幣圈 (Stop-Hunt / Liquidation Sweep) — Polished v2."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path("/workspace/daily-crypto-podcast-grokbot")
OUT_DIR = REPO / "out_meow_knows_crypto_v2"
OUT_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR = REPO / "assets" / "meow_knows_crypto_v2"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
SPRITE_PATH = REPO / "assets" / "miaodong_solo_clips" / "sprites" / "panic_cut.png"

W, H = 1280, 720

def make_bg():
    img = Image.new("RGBA", (W, H), (8, 12, 24, 255))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        r = int(9 + 13 * (1 - t))
        g = int(13 + 11 * (1 - t))
        b = int(28 + 16 * (1 - t))
        d.line([(0, y), (W, y)], fill=(r, g, b, 255))

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([440, 290, 960, 760], fill=(239, 68, 68, 78))
    gd.ellipse([780, 30, 1340, 690], fill=(245, 158, 11, 65))
    gd.ellipse([-80, -80, 580, 400], fill=(56, 189, 248, 38))
    glow = glow.filter(ImageFilter.GaussianBlur(72))
    img = Image.alpha_composite(img, glow)

    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grd = ImageDraw.Draw(grid)
    for x in range(0, W, 80):
        grd.line([(x, 0), (x, H)], fill=(148, 163, 184, 18), width=1)
    for y in range(0, H, 72):
        grd.line([(0, y), (W, y)], fill=(148, 163, 184, 18), width=1)
    return Image.alpha_composite(img, grid)

def draw_candlestick_dramatic(img: Image.Image):
    """Draw dramatic Candlestick flash-wick cleanly in center-right lane (x=615..790), zero text collision."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    sl_y = 480
    for x in range(44, 835, 24):
        alpha = 110 if x < 580 else 245
        d.line([(x, sl_y), (min(x + 14, 835), sl_y)], fill=(251, 191, 36, alpha), width=4)

    candles = [
        (630, 365, 388, 345, 415, False),
        # THE KILLER FLASH WICK ("插針") slicing straight through Stop-Loss line y=480 down to y=645!
        (688, 378, 360, 340, 645, False),
        # Instant V-reversal rocket green candles right after!
        (746, 360, 275, 250, 375, True),
        (798, 275, 185, 155, 290, True),
    ]

    for (cx, oy, cy, hy, ly, is_green) in candles:
        col = (16, 185, 129, 250) if is_green else (244, 63, 94, 255)
        wick_col = (52, 211, 153, 255) if is_green else (251, 113, 133, 255)
        is_killer = (cx == 688)
        if is_killer:
            d.line([(cx, hy), (cx, ly)], fill=(255, 45, 85, 255), width=10)
            d.line([(cx, hy), (cx, ly)], fill=(255, 230, 235, 255), width=3)
            d.rounded_rectangle([cx - 20, min(oy, cy), cx + 20, max(oy, cy) + 30], radius=5, fill=(239, 68, 68, 255), outline=(255, 255, 255, 200), width=2)
            d.ellipse([cx - 34, ly - 34, cx + 34, ly + 34], outline=(251, 191, 36, 255), width=5)
            d.ellipse([cx - 18, ly - 18, cx + 18, ly + 18], fill=(239, 68, 68, 250), outline=(255, 255, 255, 250), width=3)
        else:
            d.line([(cx, hy), (cx, ly)], fill=wick_col, width=4)
            top, bot = min(oy, cy), max(oy, cy)
            if bot - top < 16:
                bot = top + 16
            d.rounded_rectangle([cx - 15, top, cx + 15, bot], radius=4, fill=col)

    # Luminous emerald V-reversal arrow
    d.line([(706, 615), (788, 230)], fill=(52, 211, 153, 245), width=8)
    d.polygon([(794, 198), (766, 243), (809, 252)], fill=(52, 211, 153, 255))

    # Crisp Stop-Loss pill cleanly to the left of killer wick
    f_sl = ImageFont.truetype(FONT_BOLD, 28)
    d.rounded_rectangle([476, sl_y - 23, 646, sl_y + 23], radius=9, fill=(194, 65, 12, 255), outline=(253, 224, 71, 255), width=3)
    d.text((492, sl_y - 18), "止損線觸發", font=f_sl, fill=(255, 255, 255, 255))

    return Image.alpha_composite(img, layer)

def draw_text_stroke(draw, pos, text, font, fill, stroke_fill=(6, 10, 20, 255), stroke_width=9, shadow=(0, 0, 0, 215)):
    x, y = pos
    if shadow:
        draw.text((x + 5, y + 7), text, font=font, fill=shadow, stroke_width=stroke_width, stroke_fill=shadow)
    draw.text((x, y), text, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)

def build():
    img = make_bg()

    # Subtle left readability scrim before candlestick layer so candlestick stays razor-bright
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for x in range(620):
        a = int(175 * (1.0 - (x / 620.0) ** 1.5))
        sd.line([(x, 0), (x, H)], fill=(6, 10, 20, a))
    img = Image.alpha_composite(img, scrim)

    img = draw_candlestick_dramatic(img)

    # Place 以太喵 panic sprite big on the right
    cat = Image.open(SPRITE_PATH).convert("RGBA")
    bbox = cat.getbbox()
    if bbox:
        cat = cat.crop(bbox)
    target_h = 685
    scale = target_h / cat.height
    cat = cat.resize((int(cat.width * scale), target_h), Image.Resampling.LANCZOS)

    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cat_x = W - cat.width + 26
    cat_y = H - cat.height + 16
    alpha = cat.split()[3]
    rim = Image.new("RGBA", cat.size, (251, 146, 60, 185))
    halo.paste(rim, (cat_x - 8, cat_y - 4), alpha)
    halo = halo.filter(ImageFilter.GaussianBlur(18))
    img = Image.alpha_composite(img, halo)
    img.paste(cat, (cat_x, cat_y), cat)

    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 8], fill=(244, 63, 94, 255))

    # Series pill badge (ZERO EP0x!)
    f_badge = ImageFont.truetype(FONT_BOLD, 34)
    d.rounded_rectangle([46, 42, 266, 102], radius=12, fill=(225, 29, 72, 255), outline=(253, 224, 71, 255), width=3)
    d.text((78, 52), "喵懂幣圈", font=f_badge, fill=(255, 255, 255, 255))

    f_kick = ImageFont.truetype(FONT_BOLD, 30)
    draw_text_stroke(d, (286, 54), "揭開莊家插針真相", f_kick, fill=(253, 224, 71, 255), stroke_width=5)

    # Giant 2-line punchy headline (zero overlap with candlesticks!)
    f_h1 = ImageFont.truetype(FONT_BOLD, 118)
    f_h2 = ImageFont.truetype(FONT_BOLD, 110)
    draw_text_stroke(d, (42, 134), "一買就跌？", f_h1, fill=(255, 255, 255, 255), stroke_width=10)
    draw_text_stroke(d, (42, 282), "專殺你止損", f_h2, fill=(250, 204, 21, 255), stroke_width=10)

    # Bottom verified conflict data card (zero overlap with killer wick crosshair!)
    d.rounded_rectangle([46, 538, 608, 672], radius=18, fill=(15, 23, 42, 244), outline=(244, 63, 94, 255), width=4)
    f_num = ImageFont.truetype(FONT_BOLD, 48)
    f_sub = ImageFont.truetype(FONT_BOLD, 23)
    d.text((72, 552), "單日爆倉 $22億", font=f_num, fill=(251, 113, 133, 255))
    d.text((74, 620), "70 萬人被洗下車 • 3 分鐘插針V轉真相", font=f_sub, fill=(226, 232, 240, 255))

    out_jpg = OUT_DIR / "thumbnail.jpg"
    img.convert("RGB").save(out_jpg, "JPEG", quality=96)
    img.convert("RGB").save(ASSETS_DIR / "thumbnail.jpg", "JPEG", quality=96)
    print("SAVED v2:", out_jpg, out_jpg.stat().st_size, "bytes")

if __name__ == "__main__":
    build()
