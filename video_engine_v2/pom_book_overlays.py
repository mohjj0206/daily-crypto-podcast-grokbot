"""Cinema-Grade Book Cover + Title + Author editorial showcase helpers for 《好書深潛：分層貨幣 Layered Money》."""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

REPO = Path("/workspace/daily-crypto-podcast-grokbot")
BOOK_COVER_PATH = REPO / "assets/book_psychology_of_money/book_cover_psychology_of_money_zh.jpg"
EDITORIAL_BG_PATH = REPO / "assets/book_layered_money_v2/editorial_studio_bg.jpg"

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
if not Path(FONT_REG).exists():
    FONT_REG = FONT_BOLD


def _font(size: int, regular: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_REG if regular else FONT_BOLD, size)


def _find_perspective_coeffs(dst_pts: list[tuple[float, float]], src_pts: list[tuple[float, float]]) -> list[float]:
    """Compute PIL PERSPECTIVE coefficients mapping output (dst) -> input (src)."""
    matrix = []
    for p1, p2 in zip(dst_pts, src_pts):
        matrix.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0] * p1[0], -p2[0] * p1[1]])
        matrix.append([0, 0, 0, p1[0], p1[1], 1, -p2[1] * p1[0], -p2[1] * p1[1]])
    A = np.array(matrix, dtype=np.float64)
    B = np.array([c for pt in src_pts for c in pt], dtype=np.float64)
    res = np.linalg.solve(A, B)
    return res.tolist()


def render_physical_3d_hardcover(
    cover_path: Path = BOOK_COVER_PATH,
    target_h: int = 470,
    tilt_factor: float = 0.065,
    spine_w: int = 34,
    page_w: int = 16,
    rim_light: bool = True,
) -> tuple[Image.Image, dict[str, int]]:
    """Render a photorealistic 3D perspective hardcover book with spine, ivory pages, specular sheen, and rim light."""
    assert cover_path.exists(), f"Missing real book cover: {cover_path}"
    with Image.open(cover_path) as raw:
        cov = raw.convert("RGBA")
        # Slight editorial contrast & sharpness boost for crisp cover lettering
        cov = ImageEnhance.Contrast(cov).enhance(1.06)
        cov = ImageEnhance.Sharpness(cov).enhance(1.12)

    orig_w, orig_h = cov.size
    front_h = target_h
    front_w = int(round(front_h * (orig_w / orig_h) * 0.92))

    # Supersample 2x for ultra-clean antialiasing
    S = 2
    fh, fw = front_h * S, front_w * S
    sw, pw = spine_w * S, page_w * S
    pad = 40 * S

    # Perspective geometry: left edge slightly closer/taller, right edge slightly receding
    dy_top = int(fh * tilt_factor * 0.55)
    dy_bot = int(fh * tilt_factor * 0.45)

    # Front cover quad on supersampled canvas
    fx0 = pad + sw
    fy0 = pad
    # TL, TR, BR, BL
    f_tl = (fx0, fy0)
    f_tr = (fx0 + fw, fy0 + dy_top)
    f_br = (fx0 + fw, fy0 + fh - dy_bot)
    f_bl = (fx0, fy0 + fh)

    canvas_w = pad * 2 + sw + fw + pw + 20 * S
    canvas_h = pad * 2 + fh + 20 * S
    out = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))

    # 1. Left 3D Hardcover Spine (angled away toward back-left)
    sp_tl = (fx0 - sw, fy0 + int(dy_top * 0.55))
    sp_bl = (fx0 - sw, fy0 + fh - int(dy_bot * 0.55))
    # Sample left strip of cover for realistic color continuity on spine, darkened
    left_strip = cov.crop((0, 0, max(12, orig_w // 10), orig_h))
    left_strip = ImageEnhance.Brightness(left_strip).enhance(0.55)
    sp_coeffs = _find_perspective_coeffs(
        [sp_tl, f_tl, f_bl, sp_bl],
        [(0, 0), (left_strip.width, 0), (left_strip.width, left_strip.height), (0, left_strip.height)],
    )
    spine_warped = left_strip.transform((canvas_w, canvas_h), Image.Transform.PERSPECTIVE, sp_coeffs, Image.Resampling.BICUBIC)
    out = Image.alpha_composite(out, spine_warped)

    # Spine shading gradient & subtle gold foil bands
    d_sp = ImageDraw.Draw(out)
    d_sp.polygon([sp_tl, f_tl, f_bl, sp_bl], fill=(6, 14, 28, 95))
    # Subtle spine highlight along outer curve
    d_sp.line([sp_tl, sp_bl], fill=(148, 197, 255, 70), width=2 * S)
    # Book hinge groove shadow
    d_sp.line([f_tl, f_bl], fill=(0, 0, 0, 170), width=3 * S)
    d_sp.line([(f_tl[0] + 5 * S, f_tl[1] + 2 * S), (f_bl[0] + 5 * S, f_bl[1] - 2 * S)], fill=(255, 255, 255, 55), width=2 * S)

    # 2. Right Ivory Page Block (visible behind front cover edge)
    pg_tl = (f_tr[0] - 2 * S, f_tr[1] + 6 * S)
    pg_tr = (f_tr[0] + pw, f_tr[1] + 10 * S)
    pg_br = (f_br[0] + pw, f_br[1] - 10 * S)
    pg_bl = (f_br[0] - 2 * S, f_br[1] - 6 * S)
    d_pg = ImageDraw.Draw(out)
    d_pg.polygon([pg_tl, pg_tr, pg_br, pg_bl], fill=(232, 226, 212, 250))
    # Fine horizontal/vertical paper leaf striations
    for i in range(1, 5):
        frac = i / 5.0
        lx = int(pg_tl[0] + (pg_tr[0] - pg_tl[0]) * frac)
        ly0 = int(pg_tl[1] + (pg_tr[1] - pg_tl[1]) * frac)
        ly1 = int(pg_bl[1] + (pg_br[1] - pg_bl[1]) * frac)
        d_pg.line([(lx, ly0), (lx, ly1)], fill=(175, 165, 148, 150), width=S)
    # Back hardcover lip sticking out slightly past pages
    d_pg.line([(pg_tr[0] + 2 * S, pg_tr[1] - 3 * S), (pg_br[0] + 2 * S, pg_br[1] + 3 * S)], fill=(20, 32, 52, 240), width=3 * S)

    # 3. Warped Front Cover
    f_coeffs = _find_perspective_coeffs(
        [f_tl, f_tr, f_br, f_bl],
        [(0, 0), (orig_w, 0), (orig_w, orig_h), (0, orig_h)],
    )
    front_warped = cov.transform((canvas_w, canvas_h), Image.Transform.PERSPECTIVE, f_coeffs, Image.Resampling.BICUBIC)
    out = Image.alpha_composite(out, front_warped)

    # 4. Glossy Diagonal Studio Specular Sheen across front cover
    sheen = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    # Soft warm-white specular band from upper-right toward middle-left
    band_poly = [
        (f_tl[0] + int(fw * 0.42), f_tl[1]),
        (f_tr[0], f_tr[1]),
        (f_tr[0], f_tr[1] + int(fh * 0.28)),
        (f_tl[0], f_tl[1] + int(fh * 0.52)),
        (f_tl[0], f_tl[1] + int(fh * 0.34)),
    ]
    sd.polygon(band_poly, fill=(255, 244, 214, 26))
    sheen = sheen.filter(ImageFilter.GaussianBlur(radius=14 * S))
    # Clip sheen strictly to front cover quad
    fmask = Image.new("L", (canvas_w, canvas_h), 0)
    ImageDraw.Draw(fmask).polygon([f_tl, f_tr, f_br, f_bl], fill=255)
    sheen_clipped = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    sheen_clipped.paste(sheen, (0, 0), fmask)
    out = Image.alpha_composite(out, sheen_clipped)

    # 5. Subtle Warm Golden Rim Light along top & right edges (matching studio spotlight)
    if rim_light:
        rim = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rim)
        rd.line([f_tl, f_tr], fill=(254, 240, 138, 195), width=3 * S)
        rd.line([f_tr, f_br], fill=(251, 191, 36, 165), width=3 * S)
        rim = rim.filter(ImageFilter.GaussianBlur(radius=2 * S))
        out = Image.alpha_composite(out, rim)

    # Downsample 2x with LANCZOS for razor-sharp edges
    final = out.resize((canvas_w // S, canvas_h // S), Image.Resampling.LANCZOS)
    meta = {
        "w": final.width,
        "h": final.height,
        "bottom_y": (fy0 + fh) // S,
        "center_x": (fx0 + fw // 2) // S,
    }
    return final, meta


def paste_book_cover_3d(
    canvas: Image.Image,
    box_w: int,
    box_h: int,
    cx: int,
    cy: int,
    cover_path: Path = BOOK_COVER_PATH,
    glow_rgb: tuple[int, int, int] = (245, 158, 11),
    glow_alpha: int = 100,
    spine_px: int = 10,
    border_width: int = 2,
) -> tuple[int, int, int, int]:
    """Composite the real book cover proportionally with 3D spine, golden aura glow, and drop shadow."""
    assert cover_path.exists(), f"Missing real book cover: {cover_path}"
    with Image.open(cover_path) as raw:
        cover = ImageOps.contain(raw.convert("RGB"), (box_w, box_h), method=Image.Resampling.LANCZOS)
    cw, ch = cover.size
    x0 = cx - cw // 2
    y0 = cy - ch // 2

    if glow_alpha > 0:
        pad = max(20, int(min(cw, ch) * 0.15))
        glow = Image.new("RGBA", (cw + pad * 2, ch + pad * 2), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.rounded_rectangle([pad - 4, pad - 4, pad + cw + 4, pad + ch + 4], radius=14, fill=(*glow_rgb, glow_alpha))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=max(8, pad // 2)))
        canvas.alpha_composite(glow, (x0 - pad, y0 - pad))

    spad = max(14, int(min(cw, ch) * 0.08))
    sh = Image.new("RGBA", (cw + spad * 2 + spine_px, ch + spad * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([spad + 6, spad + 10, spad + cw + spine_px + 6, spad + ch + 10], radius=10, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=max(8, spad // 2)))
    canvas.alpha_composite(sh, (x0 - spad, y0 - spad))

    if spine_px > 0:
        d_sp = ImageDraw.Draw(canvas)
        d_sp.rectangle([x0 + cw - 1, y0 + 3, x0 + cw + spine_px, y0 + ch - 3], fill=(230, 226, 214, 245))
        for px in range(2, spine_px, 3):
            d_sp.line([(x0 + cw + px, y0 + 5), (x0 + cw + px, y0 + ch - 5)], fill=(158, 152, 138, 160), width=1)

    canvas.alpha_composite(cover.convert("RGBA"), (x0, y0))
    d = ImageDraw.Draw(canvas)
    if cw >= 90:
        d.line([(x0 + 8, y0 + 2), (x0 + 8, y0 + ch - 2)], fill=(255, 255, 255, 65), width=2)
        d.line([(x0 + 10, y0 + 2), (x0 + 10, y0 + ch - 2)], fill=(0, 0, 0, 80), width=1)
    if border_width > 0:
        d.rounded_rectangle([x0 - 1, y0 - 1, x0 + cw + 1, y0 + ch + 1], radius=3, outline=(254, 240, 138, 200), width=border_width)
    return (x0, y0, x0 + cw, y0 + ch)


def _draw_gradient_text(
    canvas: Image.Image,
    pos: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    top_rgb: tuple[int, int, int],
    bot_rgb: tuple[int, int, int],
    shadow_offset: tuple[int, int] = (0, 6),
    shadow_blur: int = 12,
    shadow_alpha: int = 210,
) -> tuple[int, int, int, int]:
    """Render clean editorial typography with vertical metallic gradient and soft cinematic drop shadow."""
    x, y = pos
    tmp = ImageDraw.Draw(canvas)
    bbox = tmp.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0] + 24
    th = bbox[3] - bbox[1] + 24
    ox = -bbox[0] + 12
    oy = -bbox[1] + 12

    # Soft cinematic shadow
    sh_layer = Image.new("RGBA", (tw + shadow_blur * 4, th + shadow_blur * 4), (0, 0, 0, 0))
    sh_d = ImageDraw.Draw(sh_layer)
    sh_d.text((ox + shadow_blur * 2 + shadow_offset[0], oy + shadow_blur * 2 + shadow_offset[1]), text, font=font, fill=(0, 0, 0, shadow_alpha))
    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
    canvas.alpha_composite(sh_layer, (x - shadow_blur * 2 - 12, y - shadow_blur * 2 - 12))

    # Text alpha mask
    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).text((ox, oy), text, font=font, fill=255)

    # Vertical gradient fill
    grad = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for row in range(th):
        t = row / max(1, th - 1)
        r = int(top_rgb[0] * (1 - t) + bot_rgb[0] * t)
        g = int(top_rgb[1] * (1 - t) + bot_rgb[1] * t)
        b = int(top_rgb[2] * (1 - t) + bot_rgb[2] * t)
        gd.line([(0, row), (tw, row)], fill=(r, g, b, 255))

    txt_img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    txt_img.paste(grad, (0, 0), mask)
    canvas.alpha_composite(txt_img, (x - 12, y - 12))
    return (x, y, x + (bbox[2] - bbox[0]), y + (bbox[3] - bbox[1]))


def build_layered_money_thumbnail(out_jpg: Path) -> Path:
    """Cinema-grade 1280x720 editorial thumbnail: bespoke volumetric vault-studio backdrop + 3D hardcover book on pedestal + clean magazine typography."""
    W, H = 1280, 720
    if EDITORIAL_BG_PATH.exists():
        bg = Image.open(EDITORIAL_BG_PATH).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
        # Slightly deepen contrast for rich cinema look
        bg = ImageEnhance.Contrast(bg).enhance(1.08)
        bg = bg.convert("RGBA")
    else:
        bg = Image.new("RGBA", (W, H), (8, 15, 28, 255))

    # Subtle directional vignette: deepen left editorial zone smoothly without hard borders or flat color blocks
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    for x in range(W):
        if x < 560:
            a = 175
        elif x < 860:
            frac = (x - 560) / 300.0
            # smoothstep fade
            s = frac * frac * (3 - 2 * frac)
            a = int(175 * (1.0 - s))
        else:
            a = 0
        if a > 0:
            vd.line([(x, 0), (x, H)], fill=(5, 9, 18, a))
    bg = Image.alpha_composite(bg, vig)

    # Warm golden volumetric aura behind the 3D book on the right pedestal
    aura = Image.new("RGBA", (560, 620), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aura)
    ad.ellipse([60, 50, 500, 540], fill=(245, 168, 38, 62))
    aura = aura.filter(ImageFilter.GaussianBlur(radius=65))
    bg.alpha_composite(aura, (690, 20))

    # Render photorealistic 3D hardcover book standing ON the marble pedestal (x~960, bottom~572)
    book_3d, bmeta = render_physical_3d_hardcover(
        BOOK_COVER_PATH, target_h=488, tilt_factor=0.068, spine_w=34, page_w=16, rim_light=True
    )
    book_cx = 966
    pedestal_top_y = 576
    bx = book_cx - bmeta["center_x"]
    by = pedestal_top_y - bmeta["bottom_y"]

    # 1. Subtle blurred mirror reflection of the book on the polished dark marble pedestal
    refl = book_3d.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    # Crop top 75px of flipped book (which was the bottom) and fade alpha downward
    refl_h = 85
    refl_crop = refl.crop((0, 0, refl.width, min(refl_h, refl.height)))
    r_arr = np.array(refl_crop, dtype=np.float32)
    for row in range(r_arr.shape[0]):
        fade = max(0.0, (1.0 - row / refl_h) ** 1.8) * 0.28
        r_arr[row, :, 3] *= fade
    refl_img = Image.fromarray(r_arr.astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(radius=3))
    bg.alpha_composite(refl_img, (bx, pedestal_top_y - 42))

    # 2. Grounded Ambient Occlusion contact shadow on marble pedestal
    ao = Image.new("RGBA", (480, 120), (0, 0, 0, 0))
    aod = ImageDraw.Draw(ao)
    aod.ellipse([55, 28, 425, 86], fill=(0, 0, 0, 225))
    aod.ellipse([105, 38, 375, 74], fill=(0, 0, 0, 245))
    ao = ao.filter(ImageFilter.GaussianBlur(radius=18))
    bg.alpha_composite(ao, (book_cx - 245, pedestal_top_y - 54))

    # 3. Composite the 3D hardcover book
    bg.alpha_composite(book_3d, (bx, by))

    # ==================== LEFT EDITORIAL TYPOGRAPHY (NO FRAMES, NO PILL BOXES) ====================
    d = ImageDraw.Draw(bg)
    L = 62  # Clean left editorial margin

    # 1. Refined Editorial Series Eyebrow (vertical gold accent bar + crisp spaced text)
    d.rectangle([L, 58, L + 6, 98], fill=(245, 185, 58, 255))
    _draw_gradient_text(
        bg, (L + 22, 57), "好書深潛  ·  深度說書",
        _font(31), (254, 243, 199), (245, 178, 52),
        shadow_offset=(0, 3), shadow_blur=6, shadow_alpha=190,
    )

    # 2. Massive Metallic Gold Hero Book Title
    _draw_gradient_text(
        bg, (L - 18, 120), "《致富心態》",
        _font(106), (255, 251, 235), (245, 176, 48),
        shadow_offset=(0, 8), shadow_blur=16, shadow_alpha=235,
    )

    # 3. Original English Title (clean editorial subhead)
    _draw_gradient_text(
        bg, (L + 6, 252), "THE PSYCHOLOGY OF MONEY",
        _font(34), (186, 230, 253), (96, 165, 250),
        shadow_offset=(0, 4), shadow_blur=8, shadow_alpha=200,
    )

    # Thin editorial hairline divider
    d.line([(L + 4, 308), (L + 480, 308)], fill=(245, 185, 58, 115), width=2)

    # 4. Prominent Author Credit (unmistakably readable)
    _draw_gradient_text(
        bg, (L + 4, 324), "作者：摩根・豪瑟（Morgan Housel）",
        _font(32), (248, 250, 252), (203, 213, 225),
        shadow_offset=(0, 4), shadow_blur=8, shadow_alpha=210,
    )

    # 5. High-CTR Curiosity Hook (two-tone stark visual pop)
    f_hook = _font(62)
    h1 = "賺到錢"
    h2 = "為什麼守不住？"
    r1 = _draw_gradient_text(
        bg, (L + 2, 404), h1, f_hook,
        (255, 255, 255), (226, 232, 240),
        shadow_offset=(0, 6), shadow_blur=14, shadow_alpha=235,
    )
    _draw_gradient_text(
        bg, (r1[2] + 10, 404), h2, f_hook,
        (255, 145, 130), (244, 63, 94),
        shadow_offset=(0, 6), shadow_blur=14, shadow_alpha=235,
    )

    # 6. Clean Editorial Sub-angle line (no box!)
    _draw_gradient_text(
        bg, (L + 4, 494), "運氣 × 複利 × 安全邊際  ·  幣圈長期現貨視角",
        _font(27), (226, 232, 240), (148, 163, 184),
        shadow_offset=(0, 3), shadow_blur=6, shadow_alpha=200,
    )

    # 7. Compact Bottom-Left Brand Mark (以太喵 × 比特汪)
    av_s = 76
    av_y = 594
    for p_path, cx, ring in (
        (REPO / "cat_single.png", L + 40, (245, 185, 58, 235)),
        (REPO / "dog_single.png", L + 128, (96, 165, 250, 235)),
    ):
        if p_path.exists():
            av = Image.open(p_path).convert("RGBA").resize((av_s, av_s), Image.Resampling.LANCZOS)
            mask = Image.new("L", (av_s, av_s), 0)
            ImageDraw.Draw(mask).ellipse((2, 2, av_s - 2, av_s - 2), fill=255)
            # soft shadow under avatar
            av_sh = Image.new("RGBA", (av_s + 16, av_s + 16), (0, 0, 0, 0))
            ImageDraw.Draw(av_sh).ellipse((6, 8, av_s + 10, av_s + 12), fill=(0, 0, 0, 180))
            av_sh = av_sh.filter(ImageFilter.GaussianBlur(radius=5))
            bg.alpha_composite(av_sh, (cx - av_s // 2 - 8, av_y - 6))
            bg.paste(av, (cx - av_s // 2, av_y), mask)
            d = ImageDraw.Draw(bg)
            d.ellipse((cx - av_s // 2 - 3, av_y - 3, cx + av_s // 2 + 3, av_y + av_s + 3), outline=ring, width=3)

    _draw_gradient_text(
        bg, (L + 184, av_y + 10), "幣圈報報｜以太喵 × 比特汪",
        _font(28), (254, 240, 138), (245, 178, 52),
        shadow_offset=(0, 3), shadow_blur=6, shadow_alpha=210,
    )
    _draw_gradient_text(
        bg, (L + 186, av_y + 47), "長期現貨視角 · 運氣、複利與活下來",
        _font(20, regular=True), (203, 213, 225), (148, 163, 184),
        shadow_offset=(0, 2), shadow_blur=4, shadow_alpha=190,
    )

    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out_jpg, quality=96, subsampling=0)
    return out_jpg


def draw_main_book_showcase(img: Image.Image, mode: str = "persistent") -> None:
    """Draw minimal translucent book mini-badge on 1920x1080 RGBA overlays (never blocks hosts or subtitles)."""
    d = ImageDraw.Draw(img)
    if mode == "persistent":
        # Ultra-sleek, minimal, semi-transparent glassmorphic top-right book pill (x=1620..1876, y=104..186)
        x0, y0, x1, y1 = 1620, 104, 1876, 186
        d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(8, 15, 28, 178), outline=(245, 185, 58, 135), width=2)
        paste_book_cover_3d(
            img, box_w=40, box_h=62, cx=x0 + 30, cy=(y0 + y1) // 2,
            glow_rgb=(245, 158, 11), glow_alpha=0, spine_px=2, border_width=1,
        )
        d.text((x0 + 62, y0 + 13), "《致富心態》", font=_font(21), fill=(254, 243, 199, 245))
        d.text((x0 + 66, y0 + 45), "Morgan Housel", font=_font(16, regular=True), fill=(186, 230, 253, 225))
    elif mode == "hero":
        x0, y0, x1, y1 = 1320, 104, 1868, 760
        d.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=(8, 15, 28, 224), outline=(245, 185, 58, 215), width=3)
        _, _, _, by1 = paste_book_cover_3d(
            img, box_w=272, box_h=416, cx=(x0 + x1) // 2 - 4, cy=y0 + 236,
            glow_rgb=(245, 158, 11), glow_alpha=110, spine_px=10, border_width=3,
        )
        cx_mid = (x0 + x1) // 2
        for txt, ry, font, col in (
            ("《致富心態》", by1 + 20, _font(44), (254, 240, 138, 255)),
            ("The Psychology of Money", by1 + 78, _font(28), (125, 211, 252, 255)),
            ("作者：摩根・豪瑟（Morgan Housel）", by1 + 124, _font(27), (248, 250, 252, 255)),
            ("摩根・豪瑟｜天下文化繁體中文版", by1 + 168, _font(22), (203, 213, 225, 255)),
        ):
            tb = d.textbbox((0, 0), txt, font=font)
            d.text((cx_mid - (tb[2] - tb[0]) // 2, ry), txt, font=font, fill=col)
    elif mode == "compact":
        x0, y0, x1, y1 = 1662, 106, 1882, 396
        d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=(8, 15, 28, 210), outline=(245, 185, 58, 185), width=2)
        _, _, _, by1 = paste_book_cover_3d(
            img, box_w=114, box_h=176, cx=(x0 + x1) // 2 - 2, cy=y0 + 102,
            glow_rgb=(245, 158, 11), glow_alpha=65, spine_px=5, border_width=2,
        )
        cx_mid = (x0 + x1) // 2
        for txt, ry, font, col in (
            ("《致富心態》", by1 + 10, _font(23), (254, 240, 138, 255)),
            ("The Psychology of Money", by1 + 41, _font(16), (125, 211, 252, 255)),
            ("Morgan Housel", by1 + 64, _font(17), (226, 232, 240, 255)),
        ):
            tb = d.textbbox((0, 0), txt, font=font)
            d.text((cx_mid - (tb[2] - tb[0]) // 2, ry), txt, font=font, fill=col)


def build_persistent_badge_png(out_png: Path) -> Path:
    """Save full 1920x1080 transparent RGBA PNG with only the sleek persistent top-right book mini-badge."""
    img = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    draw_main_book_showcase(img, mode="persistent")
    img.save(out_png)
    return out_png


def draw_shorts_book_showcase(img: Image.Image, mode: str = "mini") -> None:
    """Draw sleek book cover + title + author showcase on 1080x1920 Shorts overlays."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    if mode == "mini":
        x0, y0, x1, y1 = 804, 206, 1030, 508
        d.rounded_rectangle([x0, y0, x1, y1], radius=20, fill=(8, 15, 28, 198), outline=(245, 185, 58, 180), width=2)
        _, _, _, by1 = paste_book_cover_3d(
            img, box_w=120, box_h=186, cx=(x0 + x1) // 2 - 2, cy=y0 + 108,
            glow_rgb=(245, 158, 11), glow_alpha=65, spine_px=5, border_width=2,
        )
        cx_mid = (x0 + x1) // 2
        for txt, ry, font, col in (
            ("《致富心態》", by1 + 12, _font(24), (254, 240, 138, 255)),
            ("Morgan Housel", by1 + 46, _font(19, regular=True), (186, 230, 253, 240)),
        ):
            tb = d.textbbox((0, 0), txt, font=font)
            d.text((cx_mid - (tb[2] - tb[0]) // 2, ry), txt, font=font, fill=col)
    elif mode == "hero":
        x0, y0, x1, y1 = 104, 215, W - 104, 1030
        d.rounded_rectangle([x0, y0, x1, y1], radius=32, fill=(8, 15, 28, 224), outline=(245, 185, 58, 215), width=3)
        _, _, _, by1 = paste_book_cover_3d(
            img, box_w=345, box_h=528, cx=W // 2 - 5, cy=y0 + 298,
            glow_rgb=(245, 158, 11), glow_alpha=110, spine_px=12, border_width=3,
        )
        for txt, ry, font, col in (
            ("《致富心態 The Psychology of Money》", by1 + 24, _font(44), (254, 240, 138, 255)),
            ("作者：摩根・豪瑟（Morgan Housel）", by1 + 90, _font(32), (248, 250, 252, 255)),
            ("作者：摩根・豪瑟 Morgan Housel", by1 + 144, _font(25), (125, 211, 252, 255)),
        ):
            tb = d.textbbox((0, 0), txt, font=font)
            d.text(((W - (tb[2] - tb[0])) // 2, ry), txt, font=font, fill=col)


def build_shorts_endcard_frame(out_png: Path) -> Path:
    """Cinema-grade 9:16 Shorts end-card with 3D physical hardcover book ABOVE dedicated non-overlapping subtitle box."""
    W, H = 1080, 1920
    if EDITORIAL_BG_PATH.exists():
        raw_bg = Image.open(EDITORIAL_BG_PATH).convert("RGB")
        # Crop center-right vertical slice with warm vault bokeh
        rw, rh = raw_bg.size
        crop_w = int(rh * (W / H))
        cx0 = max(0, rw - crop_w - 60)
        bg = raw_bg.crop((cx0, 0, cx0 + crop_w, rh)).resize((W, H), Image.Resampling.LANCZOS)
        bg = ImageEnhance.Brightness(bg).enhance(0.55).convert("RGBA")
    else:
        bg = Image.new("RGBA", (W, H), (8, 15, 28, 255))

    # Smooth dark gradient for editorial readability
    ov = Image.new("RGBA", (W, H), (6, 12, 24, 135))
    bg = Image.alpha_composite(bg, ov)
    d = ImageDraw.Draw(bg)

    # Top sleek series eyebrow
    d.rectangle([380, 118, 700, 122], fill=(245, 185, 58, 200))
    _draw_gradient_text(
        bg, (318, 134), "幣圈報報  ·  好書深潛",
        _font(40), (254, 243, 199), (245, 178, 52),
        shadow_offset=(0, 4), shadow_blur=8, shadow_alpha=210,
    )

    # Glassmorphic Hero CTA Stage (y=218..1195, strictly ABOVE dedicated subtitle box y=1370..1635)
    stage = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stage)
    sd.rounded_rectangle([58, 218, W - 58, 1195], radius=34, fill=(9, 17, 32, 215), outline=(245, 185, 58, 165), width=3)
    bg = Image.alpha_composite(bg, stage)

    # Left side of CTA stage: photorealistic 3D hardcover book
    book_3d, bmeta = render_physical_3d_hardcover(BOOK_COVER_PATH, target_h=410, tilt_factor=0.065, spine_w=28, page_w=13)
    bg.alpha_composite(book_3d, (268 - bmeta["center_x"], 260))

    # Right side of CTA stage: Editorial title, author, mascots
    rx = 445
    _draw_gradient_text(bg, (rx - 10, 274), "《致富心態》", _font(68), (255, 251, 235), (245, 176, 48), shadow_blur=10)
    _draw_gradient_text(bg, (rx + 4, 364), "THE PSYCHOLOGY OF MONEY", _font(30), (186, 230, 253), (96, 165, 250), shadow_blur=6)
    _draw_gradient_text(bg, (rx + 4, 424), "作者：摩根・豪瑟", _font(31), (248, 250, 252), (203, 213, 225), shadow_blur=6)
    _draw_gradient_text(bg, (rx + 4, 468), "Morgan Housel", _font(26, regular=True), (203, 213, 225), (148, 163, 184), shadow_blur=5)

    av_s = 122
    for p_path, cx, ring in ((REPO / "cat_single.png", rx + 76, (245, 185, 58, 240)), (REPO / "dog_single.png", rx + 226, (96, 165, 250, 240))):
        if p_path.exists():
            av = Image.open(p_path).convert("RGBA").resize((av_s, av_s), Image.Resampling.LANCZOS)
            mask = Image.new("L", (av_s, av_s), 0)
            ImageDraw.Draw(mask).ellipse((2, 2, av_s - 2, av_s - 2), fill=255)
            bg.paste(av, (cx - av_s // 2, 540), mask)
            ImageDraw.Draw(bg).ellipse((cx - av_s // 2 - 4, 536, cx + av_s // 2 + 4, 540 + av_s + 4), outline=ring, width=4)

    # Full-width editorial summary
    for txt, ry, sz, c1, c2 in (
        ("完整版導讀：運氣、複利與活下來", 756, 44, (255, 255, 255), (226, 232, 240)),
        ("幣圈長期現貨的五個紀律", 832, 40, (186, 230, 253), (96, 165, 250)),
    ):
        f = _font(sz)
        tb = ImageDraw.Draw(bg).textbbox((0, 0), txt, font=f)
        _draw_gradient_text(bg, ((W - (tb[2] - tb[0])) // 2, ry), txt, f, c1, c2, shadow_blur=8)

    # High-contrast golden CTA pill (y=948..1084)
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([118, 948, W - 118, 1084], radius=28, fill=(245, 178, 48, 255), outline=(254, 243, 199, 255), width=3)
    f_cta = _font(42)
    cta_txt = "▼ 點擊下方關聯影片看完整版 ▼"
    tbc = d.textbbox((0, 0), cta_txt, font=f_cta)
    d.text(((W - (tbc[2] - tbc[0])) // 2, 990), cta_txt, font=f_cta, fill=(8, 15, 28, 255))

    # Dedicated Non-Overlapping Subtitle Frame (y=1370..1635)
    sub_box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sub_box).rounded_rectangle([64, 1370, W - 64, 1635], radius=26, fill=(7, 15, 26, 235), outline=(245, 185, 58, 185), width=3)
    bg = Image.alpha_composite(bg, sub_box)

    bg.convert("RGB").save(out_png, quality=96)
    return out_png
