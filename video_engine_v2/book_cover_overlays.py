"""Book Cover + Title + Author visual showcase helpers for 《好書深潛：分層貨幣 Layered Money》."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

REPO = Path("/workspace/daily-crypto-podcast-grokbot")
BOOK_COVER_PATH = REPO / "assets/book_layered_money_v2/book_cover_layered_money.jpg"
FONT_BOLD = "/usr/share/fonts/google-noto-cjk/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/google-noto-cjk/NotoSansCJK-Regular.ttc"
if not Path(FONT_BOLD).exists():
    for _cand in (
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    ):
        if Path(_cand).exists():
            FONT_BOLD = _cand
            break


def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD, size)


def paste_book_cover_3d(
    canvas: Image.Image,
    box_w: int,
    box_h: int,
    cx: int,
    cy: int,
    cover_path: Path = BOOK_COVER_PATH,
    glow_rgb: tuple[int, int, int] = (245, 158, 11),
    glow_alpha: int = 115,
    spine_px: int = 10,
    border_width: int = 3,
) -> tuple[int, int, int, int]:
    """Composite the real book cover proportionally with 3D spine, golden aura glow, and drop shadow."""
    assert cover_path.exists(), f"Missing real book cover: {cover_path}"
    with Image.open(cover_path) as raw:
        cover = ImageOps.contain(raw.convert("RGB"), (box_w, box_h), method=Image.Resampling.LANCZOS)
    cw, ch = cover.size
    x0 = cx - cw // 2
    y0 = cy - ch // 2

    # Warm backlight glow behind book
    if glow_alpha > 0:
        pad = max(24, int(min(cw, ch) * 0.16))
        glow = Image.new("RGBA", (cw + pad * 2, ch + pad * 2), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.rounded_rectangle([pad - 6, pad - 6, pad + cw + 6, pad + ch + 6], radius=16, fill=(*glow_rgb, glow_alpha))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=max(10, pad // 2)))
        canvas.alpha_composite(glow, (x0 - pad, y0 - pad))

    # Deep drop shadow
    spad = max(16, int(min(cw, ch) * 0.08))
    sh = Image.new("RGBA", (cw + spad * 2 + spine_px, ch + spad * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([spad + 6, spad + 10, spad + cw + spine_px + 6, spad + ch + 10], radius=10, fill=(0, 0, 0, 210))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=max(8, spad // 2)))
    canvas.alpha_composite(sh, (x0 - spad, y0 - spad))

    # Subtle 3D right-edge pages / thickness
    if spine_px > 0:
        d_sp = ImageDraw.Draw(canvas)
        d_sp.rectangle([x0 + cw - 1, y0 + 4, x0 + cw + spine_px, y0 + ch - 4], fill=(226, 232, 240, 245))
        for px in range(2, spine_px, 3):
            d_sp.line([(x0 + cw + px, y0 + 6), (x0 + cw + px, y0 + ch - 6)], fill=(148, 163, 184, 165), width=1)

    # Paste real cover
    canvas.alpha_composite(cover.convert("RGBA"), (x0, y0))

    # Left spine crease highlight + crisp outer rim
    d = ImageDraw.Draw(canvas)
    if cw >= 100:
        d.line([(x0 + 9, y0 + 2), (x0 + 9, y0 + ch - 2)], fill=(255, 255, 255, 70), width=2)
        d.line([(x0 + 11, y0 + 2), (x0 + 11, y0 + ch - 2)], fill=(0, 0, 0, 80), width=1)
    d.rounded_rectangle([x0 - 1, y0 - 1, x0 + cw + 1, y0 + ch + 1], radius=4, outline=(254, 240, 138, 235), width=border_width)
    return (x0, y0, x0 + cw, y0 + ch)


def _stroke_text(d: ImageDraw.ImageDraw, pos: tuple[int, int], txt: str, font: Any, fill: Any, stroke: int = 4) -> None:
    x, y = pos
    for dx, dy in ((-stroke, 0), (stroke, 0), (0, -stroke), (0, stroke), (-stroke + 1, -stroke + 1), (stroke - 1, stroke - 1)):
        d.text((x + dx, y + dy), txt, font=font, fill=(5, 11, 22, 255))
    d.text((x, y), txt, font=font, fill=fill)


def build_layered_money_thumbnail(out_jpg: Path) -> Path:
    """High-CTR 1280x720 thumbnail unmistakably showcasing Book Cover + Book Title + Author (ZERO EP05!)."""
    W, H = 1280, 720
    bg = Image.new("RGBA", (W, H), (7, 17, 28, 255))

    # Atmospheric dark gold vault backdrop
    vault_p = REPO / "assets/scene_library/images/gold_bullion_vault.jpg"
    if vault_p.exists():
        v = Image.open(vault_p).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
        v = ImageEnhance.Brightness(v).enhance(0.24)
        v = v.filter(ImageFilter.GaussianBlur(radius=3))
        bg = Image.alpha_composite(bg, v.convert("RGBA"))

    # Dark left editorial panel gradient for razor-sharp typography contrast
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(0, W):
        if x < 790:
            a = 215
        elif x < 920:
            a = int(215 * (1.0 - (x - 790) / 130.0))
        else:
            a = 60
        gd.line([(x, 0), (x, H)], fill=(6, 14, 26, a))
    bg = Image.alpha_composite(bg, grad)

    d = ImageDraw.Draw(bg)

    # Subtle warm radial spotlight on right behind the real book cover
    spot = Image.new("RGBA", (540, 680), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spot)
    sd.ellipse([40, 40, 500, 640], fill=(245, 158, 11, 75))
    spot = spot.filter(ImageFilter.GaussianBlur(radius=55))
    bg.alpha_composite(spot, (760, 20))

    # HERO REAL BOOK COVER (Right Safe Zone: x=855..1225, y=56..630)
    bx0, by0, bx1, by1 = paste_book_cover_3d(
        bg, box_w=360, box_h=556, cx=1042, cy=338,
        glow_rgb=(245, 158, 11), glow_alpha=130, spine_px=14, border_width=4,
    )
    # Subtle caption pill below book cover
    f_cap = _font(22)
    cap_txt = "Layered Money｜2021 金融經典"
    ctb = d.textbbox((0, 0), cap_txt, font=f_cap)
    cw = (ctb[2] - ctb[0]) + 32
    cap_x = 1042 - cw // 2
    d.rounded_rectangle([cap_x, by1 + 16, cap_x + cw, by1 + 54], radius=12, fill=(11, 22, 38, 230), outline=(245, 158, 11, 210), width=2)
    d.text((cap_x + 16, by1 + 21), cap_txt, font=f_cap, fill=(254, 240, 138, 255))

    # LEFT HERO TYPOGRAPHY ZONE (x=46..815)
    # 1. Series Badge (ZERO EP05!)
    f_pill = _font(32)
    d.rounded_rectangle([46, 38, 456, 98], radius=16, fill=(245, 158, 11, 255))
    d.text((68, 47), "好書深潛｜金融必讀經典", font=f_pill, fill=(7, 17, 28, 255))

    # 2. Book Title (Chinese + Original English)
    f_title = _font(96)
    f_en = _font(36)
    _stroke_text(d, (32, 114), "《分層貨幣》", f_title, (254, 240, 138, 255), stroke=5)
    _stroke_text(d, (54, 224), "Layered Money", f_en, (125, 211, 252, 255), stroke=3)

    # 3. Prominent Author Pill
    f_auth = _font(30)
    auth_txt = "作者：Nik Bhatia（尼克・巴提亞）"
    atb = d.textbbox((0, 0), auth_txt, font=f_auth)
    aw = (atb[2] - atb[0]) + 40
    d.rounded_rectangle([46, 282, 46 + aw, 340], radius=14, fill=(15, 29, 48, 240), outline=(245, 158, 11, 225), width=3)
    d.text((66, 292), auth_txt, font=f_auth, fill=(248, 250, 252, 255))

    # 4. Bold Curiosity Hook
    f_hook = _font(66)
    _stroke_text(d, (46, 366), "你的存款", f_hook, (255, 255, 255, 255), stroke=4)
    _stroke_text(d, (318, 366), "只是銀行欠條？", f_hook, (244, 63, 94, 255), stroke=4)

    # 5. Sub-hook strip
    f_sub = _font(30)
    sub_txt = "拆解貨幣金字塔：美債 × USDT × 比特幣ETF"
    stb = d.textbbox((0, 0), sub_txt, font=f_sub)
    sw_pill = (stb[2] - stb[0]) + 40
    d.rounded_rectangle([46, 462, 46 + sw_pill, 520], radius=14, fill=(11, 22, 38, 232), outline=(56, 189, 248, 225), width=2)
    d.text((66, 472), sub_txt, font=f_sub, fill=(224, 242, 254, 255))

    # 6. Bottom Brand Strip with 以太喵 × 比特汪 avatars
    av_size = 104
    for p_path, cx, ring in ((REPO / "cat_single.png", 98, (245, 158, 11, 255)), (REPO / "dog_single.png", 214, (56, 189, 248, 255))):
        if p_path.exists():
            av = Image.open(p_path).convert("RGBA").resize((av_size, av_size), Image.Resampling.LANCZOS)
            mask = Image.new("L", (av_size, av_size), 0)
            ImageDraw.Draw(mask).ellipse((2, 2, av_size - 2, av_size - 2), fill=255)
            bg.paste(av, (cx - av_size // 2, 558), mask)
            d.ellipse((cx - av_size // 2 - 3, 555, cx + av_size // 2 + 3, 558 + av_size + 3), outline=ring, width=4)

    f_brand1 = _font(32)
    f_brand2 = _font(24)
    d.text((286, 570), "幣圈報報｜以太喵 × 比特汪", font=f_brand1, fill=(254, 240, 138, 255))
    d.text((286, 616), "30分鐘深度說書・2026 時事對照", font=f_brand2, fill=(203, 213, 225, 255))

    # Outer gold brand frame
    d.rectangle([6, 6, W - 7, H - 7], outline=(245, 158, 11, 230), width=6)
    bg.convert("RGB").save(out_jpg, "JPEG", quality=94, optimize=True)
    return out_jpg


def draw_main_book_showcase(img: Image.Image, mode: str = "full") -> None:
    """Draw book cover + title + author showcase on a 1920x1080 RGBA overlay."""
    W, H = img.size
    d = ImageDraw.Draw(img)

    if mode == "full":
        # Prominent right-side glassmorphic Book Showcase Card (x=1260..1866, y=126..860)
        # Strictly ABOVE the subtitle safe zone (y=890+) and CLEAR of left/center hosts!
        x0, y0, x1, y1 = 1260, 126, 1866, 862
        d.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=(7, 17, 30, 232), outline=(245, 158, 11, 240), width=4)

        # Top gold header ribbon inside card
        f_tag = _font(26)
        tag_txt = "好書深潛｜本期書單"
        ttb = d.textbbox((0, 0), tag_txt, font=f_tag)
        tw = (ttb[2] - ttb[0]) + 36
        tx = (x0 + x1 - tw) // 2
        d.rounded_rectangle([tx, y0 + 20, tx + tw, y0 + 64], radius=14, fill=(245, 158, 11, 255))
        d.text((tx + 18, y0 + 27), tag_txt, font=f_tag, fill=(7, 17, 28, 255))

        # Real 3D Book Cover
        _, _, _, by1 = paste_book_cover_3d(
            img, box_w=260, box_h=395, cx=(x0 + x1) // 2 - 4, cy=y0 + 286,
            glow_rgb=(245, 158, 11), glow_alpha=115, spine_px=10, border_width=3,
        )

        # Book Title + Original Title + Author + Bio
        cx_mid = (x0 + x1) // 2
        rows = [
            ("《分層貨幣》", by1 + 20, _font(44), (254, 240, 138, 255)),
            ("Layered Money", by1 + 78, _font(28), (125, 211, 252, 255)),
            ("作者：Nik Bhatia（尼克・巴提亞）", by1 + 124, _font(27), (248, 250, 252, 255)),
            ("前華爾街美債交易員｜2021 金融經典", by1 + 168, _font(22), (203, 213, 225, 255)),
        ]
        for txt, ry, font, col in rows:
            tb = d.textbbox((0, 0), txt, font=font)
            d.text((cx_mid - (tb[2] - tb[0]) // 2, ry), txt, font=font, fill=col)

    elif mode == "compact":
        # Sleek floating right-edge card (x=1624..1868, y=108..438) — never blocks dual VTubers or subtitles
        x0, y0, x1, y1 = 1662, 106, 1882, 396
        d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=(7, 17, 30, 226), outline=(245, 158, 11, 225), width=3)
        _, _, _, by1 = paste_book_cover_3d(
            img, box_w=114, box_h=176, cx=(x0 + x1) // 2 - 2, cy=y0 + 102,
            glow_rgb=(245, 158, 11), glow_alpha=75, spine_px=5, border_width=2,
        )
        cx_mid = (x0 + x1) // 2
        for txt, ry, font, col in (
            ("《分層貨幣》", by1 + 10, _font(23), (254, 240, 138, 255)),
            ("Layered Money", by1 + 41, _font(16), (125, 211, 252, 255)),
            ("Nik Bhatia", by1 + 64, _font(17), (226, 232, 240, 255)),
        ):
            tb = d.textbbox((0, 0), txt, font=font)
            d.text((cx_mid - (tb[2] - tb[0]) // 2, ry), txt, font=font, fill=col)

    elif mode == "persistent":
        # Non-intrusive top-right persistent mini-badge (x=1596..1868, y=106..196), right below host tag
        x0, y0, x1, y1 = 1596, 106, 1868, 196
        d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(7, 17, 30, 218), outline=(245, 158, 11, 200), width=2)
        paste_book_cover_3d(
            img, box_w=46, box_h=72, cx=x0 + 35, cy=(y0 + y1) // 2,
            glow_rgb=(245, 158, 11), glow_alpha=0, spine_px=3, border_width=2,
        )
        d.text((x0 + 72, y0 + 13), "《分層貨幣》", font=_font(23), fill=(254, 240, 138, 255))
        d.text((x0 + 76, y0 + 49), "Nik Bhatia", font=_font(18), fill=(186, 230, 253, 255))


def build_persistent_badge_png(out_png: Path) -> Path:
    """Save full 1920x1080 transparent RGBA PNG with only the persistent top-right book mini-badge."""
    img = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    draw_main_book_showcase(img, mode="persistent")
    img.save(out_png)
    return out_png


def draw_shorts_book_showcase(img: Image.Image, mode: str = "hero") -> None:
    """Draw book cover + title + author showcase on a 1080x1920 Shorts RGBA overlay."""
    W, H = img.size
    d = ImageDraw.Draw(img)

    if mode == "hero":
        # Centered prominent Book Showcase Card (y=215..1025), strictly ABOVE Shorts subtitles (y=1300+)
        x0, y0, x1, y1 = 104, 215, W - 104, 1030
        d.rounded_rectangle([x0, y0, x1, y1], radius=32, fill=(7, 17, 30, 232), outline=(245, 158, 11, 245), width=4)
        _, _, _, by1 = paste_book_cover_3d(
            img, box_w=345, box_h=528, cx=W // 2 - 5, cy=y0 + 298,
            glow_rgb=(245, 158, 11), glow_alpha=125, spine_px=12, border_width=4,
        )
        for txt, ry, font, col in (
            ("《分層貨幣 Layered Money》", by1 + 24, _font(44), (254, 240, 138, 255)),
            ("作者：Nik Bhatia（尼克・巴提亞）", by1 + 90, _font(32), (248, 250, 252, 255)),
            ("前華爾街美債交易員｜2021 必讀金融經典", by1 + 144, _font(25), (125, 211, 252, 255)),
        ):
            tb = d.textbbox((0, 0), txt, font=font)
            d.text(((W - (tb[2] - tb[0])) // 2, ry), txt, font=font, fill=col)

    elif mode == "mini":
        # Floating upper-right mini showcase (x=794..1026, y=206..518) below top tag, clear of host face
        x0, y0, x1, y1 = 794, 206, 1026, 522
        d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(7, 17, 30, 228), outline=(245, 158, 11, 230), width=3)
        _, _, _, by1 = paste_book_cover_3d(
            img, box_w=126, box_h=194, cx=(x0 + x1) // 2 - 2, cy=y0 + 114,
            glow_rgb=(245, 158, 11), glow_alpha=75, spine_px=6, border_width=2,
        )
        cx_mid = (x0 + x1) // 2
        for txt, ry, font, col in (
            ("《分層貨幣》", by1 + 12, _font(25), (254, 240, 138, 255)),
            ("Nik Bhatia", by1 + 48, _font(20), (186, 230, 253, 255)),
        ):
            tb = d.textbbox((0, 0), txt, font=font)
            d.text((cx_mid - (tb[2] - tb[0]) // 2, ry), txt, font=font, fill=col)


def build_shorts_endcard_frame(out_png: Path) -> Path:
    """9:16 Shorts end-card with prominent Real Book Cover + Title + Author ABOVE dedicated subtitle box."""
    W, H = 1080, 1920
    img = Image.new("RGBA", (W, H), (7, 17, 28, 255))
    d = ImageDraw.Draw(img)

    for x in range(0, W, 90):
        d.line([(x, 0), (x, H)], fill=(16, 36, 53, 255), width=1)
    for y in range(0, H, 90):
        d.line([(0, y), (W, y)], fill=(16, 36, 53, 255), width=1)

    # Top series badge
    d.rounded_rectangle([90, 102, W - 90, 188], radius=24, fill=(15, 29, 48, 255), outline=(231, 182, 90, 255), width=4)
    f_top = _font(38)
    t_top = "幣圈報報｜好書深潛"
    tb = d.textbbox((0, 0), t_top, font=f_top)
    d.text(((W - (tb[2] - tb[0])) // 2, 124), t_top, font=f_top, fill=(254, 240, 138, 255))

    # Main CTA Card (y=222..1160, strictly ABOVE dedicated subtitle box y=1370..1635)
    d.rounded_rectangle([64, 222, W - 64, 1160], radius=34, fill=(11, 22, 38, 255), outline=(56, 189, 248, 255), width=4)

    # Left side of CTA card: Real 3D Book Cover
    paste_book_cover_3d(
        img, box_w=268, box_h=414, cx=264, cy=488,
        glow_rgb=(245, 158, 11), glow_alpha=110, spine_px=10, border_width=3,
    )

    # Right side of CTA card: Book Title, Author, Mini Host Avatars
    rx = 446
    d.text((rx, 282), "《分層貨幣》", font=_font(62), fill=(254, 240, 138, 255))
    d.text((rx + 8, 362), "Layered Money", font=_font(34), fill=(125, 211, 252, 255))
    d.rounded_rectangle([rx + 4, 422, W - 102, 534], radius=16, fill=(15, 29, 48, 255), outline=(245, 158, 11, 220), width=2)
    d.text((rx + 22, 436), "作者：Nik Bhatia", font=_font(30), fill=(248, 250, 252, 255))
    d.text((rx + 22, 482), "（尼克・巴提亞）", font=_font(26), fill=(203, 213, 225, 255))

    # Mini circular mascots on right side below author
    av_s = 128
    for p_path, cx, ring in ((REPO / "cat_single.png", rx + 76, (245, 158, 11, 255)), (REPO / "dog_single.png", rx + 230, (56, 189, 248, 255))):
        if p_path.exists():
            av = Image.open(p_path).convert("RGBA").resize((av_s, av_s), Image.Resampling.LANCZOS)
            mask = Image.new("L", (av_s, av_s), 0)
            ImageDraw.Draw(mask).ellipse((2, 2, av_s - 2, av_s - 2), fill=255)
            img.paste(av, (cx - av_s // 2, 566), mask)
            d.ellipse((cx - av_s // 2 - 4, 562, cx + av_s // 2 + 4, 566 + av_s + 4), outline=ring, width=5)

    # Summary lines across full card width
    for txt, ry, font, col in (
        ("30分鐘深度拆解貨幣金字塔", 748, _font(44), (248, 250, 252, 255)),
        ("美債 × USDT × 比特幣ETF真相", 822, _font(40), (125, 211, 252, 255)),
    ):
        tb = d.textbbox((0, 0), txt, font=font)
        d.text(((W - (tb[2] - tb[0])) // 2, ry), txt, font=font, fill=col)

    # CTA Button inside card (y=930..1068)
    d.rounded_rectangle([120, 932, W - 120, 1066], radius=28, fill=(245, 158, 11, 255), outline=(254, 240, 138, 255), width=4)
    f_cta = _font(42)
    cta_txt = "▼ 點擊下方關聯影片看完整版 ▼"
    tbc = d.textbbox((0, 0), cta_txt, font=f_cta)
    d.text(((W - (tbc[2] - tbc[0])) // 2, 974), cta_txt, font=f_cta, fill=(7, 17, 28, 255))

    # Dedicated Non-Overlapping Subtitle Frame (y=1370..1635)
    d.rounded_rectangle([64, 1370, W - 64, 1635], radius=26, fill=(7, 17, 28, 255), outline=(231, 182, 90, 255), width=3)

    img.convert("RGB").save(out_png, quality=95)
    return out_png
