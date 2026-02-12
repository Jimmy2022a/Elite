#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont


WIDTH = 1080
HEIGHT = 1920
OUTPUT_PATH = Path("/workspace/borj_promo_design.png")


def pick_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = []
    if bold:
        candidates.extend(
            [
                "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
                "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",
                "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
            ]
        )
    else:
        candidates.extend(
            [
                "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
                "/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf",
                "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
            ]
        )

    for font_path in candidates:
        if Path(font_path).exists():
            return ImageFont.truetype(font_path, size=size)

    return ImageFont.load_default()


def rtl_textbbox(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont
) -> tuple[int, int, int, int]:
    try:
        return draw.textbbox((0, 0), text, font=font, direction="rtl", language="ar")
    except TypeError:
        return draw.textbbox((0, 0), text, font=font)


def rtl_draw_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> None:
    try:
        draw.text(xy, text, font=font, fill=fill, direction="rtl", language="ar")
    except TypeError:
        draw.text(xy, text, font=font, fill=fill)


def line_height(draw: ImageDraw.ImageDraw, font: ImageFont.FreeTypeFont) -> int:
    bbox = rtl_textbbox(draw, "مـج", font=font)
    return bbox[3] - bbox[1]


def text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> int:
    bbox = rtl_textbbox(draw, text, font=font)
    return bbox[2] - bbox[0]


def wrap_rtl(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int
) -> list[str]:
    lines: list[str] = []

    for paragraph in text.split("\n"):
        paragraph = paragraph.strip()
        if not paragraph:
            lines.append("")
            continue

        words = paragraph.split()
        current = words[0]

        for word in words[1:]:
            candidate = f"{current} {word}"
            if text_width(draw, candidate, font) <= max_width:
                current = candidate
            else:
                lines.append(current)
                current = word

        lines.append(current)

    return lines


def draw_rtl_line(
    draw: ImageDraw.ImageDraw,
    text: str,
    x_right: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> int:
    bbox = rtl_textbbox(draw, text, font=font)
    width = bbox[2] - bbox[0]
    height = bbox[3] - bbox[1]
    rtl_draw_text(draw, (x_right - width, y), text, font=font, fill=fill)
    return height


def create_background() -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), (25, 25, 25))
    draw = ImageDraw.Draw(img)

    # Warm cinematic sky-to-ground gradient.
    top = (30, 28, 26)
    mid = (64, 53, 45)
    bottom = (96, 74, 58)
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        if t < 0.45:
            k = t / 0.45
            r = int(top[0] + (mid[0] - top[0]) * k)
            g = int(top[1] + (mid[1] - top[1]) * k)
            b = int(top[2] + (mid[2] - top[2]) * k)
        else:
            k = (t - 0.45) / 0.55
            r = int(mid[0] + (bottom[0] - mid[0]) * k)
            g = int(mid[1] + (bottom[1] - mid[1]) * k)
            b = int(mid[2] + (bottom[2] - mid[2]) * k)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))

    # Warm garden-like bokeh lights in upper area.
    glow_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow_layer)
    glow_positions = [
        (145, 230, 95),
        (310, 160, 78),
        (930, 210, 82),
        (850, 335, 64),
        (520, 280, 66),
    ]
    for x, y, radius in glow_positions:
        color = (255, 198, 116, 160)
        glow_draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(24))
    img = Image.alpha_composite(img.convert("RGBA"), glow_layer).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Perspective paver pattern in bottom half.
    rng = random.Random(17)
    paver_colors = [
        (189, 157, 125),
        (154, 132, 113),
        (176, 141, 121),
        (142, 120, 104),
        (110, 107, 105),
        (133, 95, 83),
    ]
    start_y = int(HEIGHT * 0.53)
    base_w = 168
    base_h = 84
    gap = 4

    row_index = 0
    y = start_y
    while y < HEIGHT + base_h:
        depth = (y - start_y) / (HEIGHT - start_y)
        scale = 0.54 + 0.58 * max(0.0, min(1.0, depth))
        brick_w = max(52, int(base_w * scale))
        brick_h = max(30, int(base_h * scale))
        offset = (row_index % 2) * (brick_w // 2)
        x = -offset
        while x < WIDTH + brick_w:
            color = rng.choice(paver_colors)
            jitter_x = rng.randint(-3, 3)
            jitter_y = rng.randint(-2, 2)
            w = max(40, brick_w + rng.randint(-22, 22))
            h = max(24, brick_h + rng.randint(-8, 8))
            x0 = x + jitter_x
            y0 = y + jitter_y
            x1 = x0 + w - gap
            y1 = y0 + h - gap
            draw.rounded_rectangle(
                (x0, y0, x1, y1),
                radius=max(3, int(7 * scale)),
                fill=color,
                outline=(92, 76, 64),
                width=2,
            )
            x += brick_w
        y += brick_h
        row_index += 1

    # Depth-of-field blur for the upper zone to keep focus on text and pavers.
    upper = img.crop((0, 0, WIDTH, int(HEIGHT * 0.38))).filter(ImageFilter.GaussianBlur(5))
    img.paste(upper, (0, 0))

    # Gentle vignette to improve legibility near edges.
    vignette = Image.new("L", (WIDTH, HEIGHT), 0)
    vdraw = ImageDraw.Draw(vignette)
    vdraw.rectangle((0, 0, WIDTH, HEIGHT), fill=170)
    vdraw.ellipse((-320, -280, WIDTH + 320, HEIGHT + 360), fill=35)
    vignette = vignette.filter(ImageFilter.GaussianBlur(70))
    dark = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 145))
    img = Image.composite(dark, img.convert("RGBA"), vignette).convert("RGB")
    return img


def draw_check_icon(draw: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    draw.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=(52, 190, 110))
    draw.line((cx - 7, cy + 1, cx - 1, cy + 8), fill=(255, 255, 255), width=4)
    draw.line((cx - 1, cy + 8, cx + 10, cy - 7), fill=(255, 255, 255), width=4)


def draw_text_panel(img: Image.Image) -> Image.Image:
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    panel = (55, 95, WIDTH - 55, HEIGHT - 95)
    odraw.rounded_rectangle(
        panel,
        radius=42,
        fill=(12, 17, 22, 172),
        outline=(239, 193, 123, 210),
        width=3,
    )
    odraw.rounded_rectangle(
        (panel[0] + 10, panel[1] + 10, panel[2] - 10, panel[3] - 10),
        radius=34,
        outline=(255, 255, 255, 40),
        width=1,
    )
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    title_font = pick_font(56, bold=True)
    subtitle_font = pick_font(52, bold=True)
    body_font = pick_font(38, bold=False)
    bullet_font = pick_font(36, bold=False)
    contact_font = pick_font(48, bold=True)
    cta_font = pick_font(40, bold=True)

    x_right = WIDTH - 105
    max_w = WIDTH - 230
    y = 172

    headline_1 = "لو عايز أرضية تلفت النظر وتعيش معاك سنين من غير ما تتأثر..."
    headline_2 = "اختيارك الذكي هو البلاط والإنترلوك من مصنع البرج"

    for line in wrap_rtl(draw, headline_1, title_font, max_w):
        y += draw_rtl_line(draw, line, x_right, y, title_font, (255, 245, 224)) + 12

    # Decorative hot indicator replacing the unsupported emoji glyph.
    y += 4
    tag_text = "عرض مميز"
    tag_w = text_width(draw, tag_text, body_font) + 42
    tag_h = 58
    tag_left = x_right - tag_w
    draw.rounded_rectangle(
        (tag_left, y, x_right, y + tag_h), radius=18, fill=(183, 66, 30), outline=(255, 208, 170)
    )
    draw_rtl_line(draw, tag_text, x_right - 18, y + 10, body_font, (255, 245, 235))
    y += tag_h + 18

    for line in wrap_rtl(draw, headline_2, subtitle_font, max_w):
        y += draw_rtl_line(draw, line, x_right, y, subtitle_font, (255, 210, 143)) + 8

    y += 22
    draw.line((panel[0] + 60, y, panel[2] - 60, y), fill=(255, 214, 151), width=2)
    y += 30

    bullets = [
        "تصميمات عصرية راقية تناسب كل الأذواق والمساحات",
        "خامات فائقة الجودة تتحمل أقصى درجات الاستخدام",
        "مقاومة قوية للشمس والأمطار والعوامل الجوية",
        "مثالي للمنازل والفلل والمداخل والحدائق والمشروعات",
    ]

    bullet_text_right = x_right - 54
    for bullet in bullets:
        lines = wrap_rtl(draw, bullet, bullet_font, max_w - 64)
        first_h = line_height(draw, bullet_font)
        draw_check_icon(draw, x_right - 13, y + first_h // 2 + 6)
        for idx, line in enumerate(lines):
            y += draw_rtl_line(
                draw,
                line,
                bullet_text_right,
                y,
                bullet_font,
                (241, 245, 250),
            )
            y += 10 if idx == len(lines) - 1 else 6
        y += 10

    y += 6
    for line in wrap_rtl(draw, "مع مصنع البرج", subtitle_font, max_w):
        y += draw_rtl_line(draw, line, x_right, y, subtitle_font, (255, 222, 163)) + 8

    statement = "بتستثمر في ثبات يدوم، وأناقة تميزك، وجودة مضمونة 100٪"
    for line in wrap_rtl(draw, statement, body_font, max_w):
        y += draw_rtl_line(draw, line, x_right, y, body_font, (250, 252, 255)) + 8

    y += 20
    contact = "للحجز والاستفسار: 01112788538"
    contact_w = text_width(draw, contact, contact_font) + 62
    box_h = 82
    contact_left = x_right - contact_w
    draw.rounded_rectangle(
        (contact_left, y, x_right, y + box_h),
        radius=24,
        fill=(10, 37, 57),
        outline=(109, 213, 255),
        width=3,
    )
    draw_rtl_line(draw, contact, x_right - 20, y + 16, contact_font, (200, 242, 255))
    y += box_h + 24

    cta = "اتصل بينا الآن وخلي أرضيتك تعكس فخامة اختيارك"
    # Decorative sparkle alternative at start.
    draw.ellipse((x_right - 24, y + 8, x_right - 8, y + 24), fill=(245, 214, 118))
    for line in wrap_rtl(draw, cta, cta_font, max_w - 36):
        y += draw_rtl_line(draw, line, x_right - 30, y, cta_font, (255, 243, 201)) + 10

    return img


def main() -> None:
    image = create_background()
    image = draw_text_panel(image)
    image.save(OUTPUT_PATH, format="PNG", optimize=True)
    print(f"Created: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
