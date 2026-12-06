#!/usr/bin/env python3
"""Generate Fuel Subsidy SMS app icons.

Concept: a bold fuel pump (subsidy fuel), an Rs coin (Pakistan rupee
token/subsidy), and a clock (scheduled / automated TOK reminder).
Brand green #16A34A, white, gold #F5C518. Rendered from SVG at 4x and
downsampled for clean edges.
"""
from __future__ import annotations

from pathlib import Path

import cairosvg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
PREVIEW = Path("/workspace/FuelToken-icon-preview.png")

GREEN = "#16A34A"
GREEN_RGB = (22, 163, 74)
GOLD = "#F5C518"
WHITE = "#FFFFFF"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Android adaptive-icon safe zone is the centre 72/108 ≈ 66.7% of the canvas.
# On a 1024px asset that is a 683px square inset by 171px.


ARTWORK_SVG = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <!-- Scale and centre so every pixel sits inside the 66% adaptive safe zone (171–853). -->
  <g id="artwork" transform="translate(496 500) scale(0.90) translate(-512 -512)">
    <!-- Head / canopy -->
    <rect x="328" y="286" width="300" height="100" rx="28" fill="{WHITE}"/>
    <!-- Main body -->
    <rect x="348" y="360" width="260" height="400" rx="32" fill="{WHITE}"/>
    <!-- Base -->
    <rect x="318" y="740" width="320" height="62" rx="20" fill="{WHITE}"/>
    <!-- Display window -->
    <rect x="388" y="392" width="180" height="108" rx="18" fill="{GREEN}"/>
    <!-- LCD bars (gold subsidy/value cue, readable at 192px+) -->
    <rect x="410" y="422" width="136" height="20" rx="10" fill="{GOLD}"/>
    <rect x="410" y="454" width="88" height="20" rx="10" fill="{GOLD}"/>
    <!-- Lower panel -->
    <rect x="388" y="528" width="180" height="72" rx="16" fill="{GREEN}"/>
    <!-- Hose holster -->
    <circle cx="608" cy="560" r="28" fill="{WHITE}"/>
    <!-- Hose: thick tube from the holster to the left side of the nozzle barrel -->
    <path d="M 620 548 C 730 540, 790 500, 768 412"
          fill="none" stroke="{WHITE}" stroke-width="56"
          stroke-linecap="round" stroke-linejoin="round"/>
    <!-- Classic hanging nozzle: horizontal barrel + a clearly hanging spout -->
    <g transform="translate(820 410) rotate(8)">
      <rect x="-70" y="-36" width="140" height="72" rx="24" fill="{WHITE}"/>
      <rect x="28" y="28" width="32" height="100" rx="16" fill="{WHITE}"/>
    </g>

    <!-- Automation cue: clock, overlapping the top-left of the pump -->
    <g id="clock" transform="translate(330 302)">
      <circle r="124" fill="{WHITE}"/>
      <circle r="100" fill="none" stroke="{GREEN}" stroke-width="22"/>
      <rect x="-11" y="-90" width="22" height="38" rx="11" fill="{GREEN}"/>
      <!-- Hands at ~10:10 -->
      <line x1="0" y1="0" x2="-44" y2="-38" stroke="{GREEN}" stroke-width="22" stroke-linecap="round"/>
      <line x1="0" y1="0" x2="50" y2="-54" stroke="{GREEN}" stroke-width="18" stroke-linecap="round"/>
      <circle r="16" fill="{GREEN}"/>
    </g>

    <!-- Subsidy token: gold rupee coin, overlapping bottom-right -->
    <g id="coin" transform="translate(690 742)">
      <circle r="134" fill="{GOLD}"/>
      <circle r="112" fill="none" stroke="{WHITE}" stroke-width="14"/>
    </g>
  </g>
</svg>
"""

# Simplified monochrome glyph for the notification icon (pump + coin disc).
# Tight but padded, no interior detail, no type.
NOTIFY_SVG = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <g transform="translate(496 500) scale(0.90) translate(-512 -512)">
    <rect x="328" y="286" width="300" height="100" rx="28" fill="{WHITE}"/>
    <rect x="348" y="360" width="260" height="400" rx="32" fill="{WHITE}"/>
    <rect x="318" y="740" width="320" height="62" rx="20" fill="{WHITE}"/>
    <circle cx="608" cy="560" r="28" fill="{WHITE}"/>
    <path d="M 620 548 C 730 540, 790 500, 768 412"
          fill="none" stroke="{WHITE}" stroke-width="56"
          stroke-linecap="round"/>
    <g transform="translate(820 410) rotate(8)">
      <rect x="-70" y="-36" width="140" height="72" rx="24" fill="{WHITE}"/>
      <rect x="28" y="28" width="32" height="100" rx="16" fill="{WHITE}"/>
    </g>
    <circle cx="690" cy="742" r="134" fill="{WHITE}"/>
  </g>
</svg>
"""

# Display / panel rects in untransformed 1024 space (same as the artwork).
# Transform used above: translate(496,500) scale(0.90) translate(-512,-512)
_NOTIFY_HOLES = [
    # (x, y, w, h, radius) before transform
    (388, 392, 180, 108, 18),
    (388, 528, 180, 72, 16),
]


def _xform(x, y):
    return (35.2 + 0.90 * x, 39.2 + 0.90 * y)


def punch_notify_windows(im: Image.Image) -> Image.Image:
    """Cut display/panel windows so the monochrome pump is not a solid block."""
    sx = im.size[0] / 1024
    hole = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(hole)
    for x, y, w, h, r in _NOTIFY_HOLES:
        x0, y0 = _xform(x, y)
        x1, y1 = _xform(x + w, y + h)
        rr = r * 0.90 * sx
        d.rounded_rectangle(
            (x0 * sx, y0 * sx, x1 * sx, y1 * sx),
            radius=rr,
            fill=255,
        )
    a = im.split()[-1]
    from PIL import ImageChops
    im = im.copy()
    im.putalpha(ImageChops.subtract(a, hole))
    return im



def svg_to_image(svg: str, size: int, scale: int = 4) -> Image.Image:
    raw = cairosvg.svg2png(
        bytestring=svg.encode("utf-8"),
        output_width=size * scale,
        output_height=size * scale,
    )
    im = Image.open(__import__("io").BytesIO(raw)).convert("RGBA")
    if im.size != (size, size):
        im = im.resize((size, size), Image.Resampling.LANCZOS)
    return im


def draw_rs(art: Image.Image, size: int = 1024) -> Image.Image:
    """Composite a bold 'Rs' onto the gold coin (centre at 690, 742 in 1024 space)."""
    art = art.copy()
    # Work at the image's native resolution.
    w, h = art.size
    sx, sy = w / 1024, h / 1024
    cx, cy = 690 * sx, 742 * sy
    font_size = int(118 * sx)
    font = ImageFont.truetype(FONT, font_size)
    overlay = Image.new("RGBA", art.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.text((cx, cy), "Rs", font=font, fill=GREEN_RGB + (255,), anchor="mm")
    return Image.alpha_composite(art, overlay)


def opaque_on_green(art: Image.Image, size: int = 1024) -> Image.Image:
    bg = Image.new("RGB", (size, size), GREEN_RGB)
    if art.size != (size, size):
        art = art.resize((size, size), Image.Resampling.LANCZOS)
    bg.paste(art, mask=art.split()[-1])
    return bg


def circle_mask(size: int) -> Image.Image:
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    return m


def labeled(im: Image.Image, label: str, font: ImageFont.FreeTypeFont) -> Image.Image:
    pad_top = 64
    canvas = Image.new("RGB", (im.width, im.height + pad_top), (28, 28, 30))
    canvas.paste(im, (0, pad_top) if im.mode == "RGB" else (0, pad_top))
    if im.mode == "RGBA":
        canvas.paste(im, (0, pad_top), im)
    d = ImageDraw.Draw(canvas)
    d.text((im.width // 2, 32), label, font=font, fill=(240, 240, 240), anchor="mm")
    return canvas


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)

    art = draw_rs(svg_to_image(ARTWORK_SVG, 1024, scale=4), 1024)

    # App icon: opaque green, no alpha
    icon = opaque_on_green(art, 1024)
    icon.save(ASSETS / "icon.png", optimize=True)
    print("wrote", ASSETS / "icon.png", icon.size, icon.mode)

    # Adaptive foreground + splash: transparent, art in the 66% safe zone
    art.save(ASSETS / "adaptive-icon.png", optimize=True)
    art.save(ASSETS / "splash.png", optimize=True)
    bbox = art.split()[-1].getbbox()
    print("wrote adaptive/splash", art.size, "alpha bbox", bbox, "safe 171-853")

    # Notification: 96x96 white-on-transparent, simplified glyph
    notify = punch_notify_windows(svg_to_image(NOTIFY_SVG, 96, scale=8))
    # Flatten almost-opaque antialias fringes toward binary-ish white
    notify.save(ASSETS / "notification-icon.png", optimize=True)
    print("wrote", ASSETS / "notification-icon.png", notify.size, notify.mode)

    # --- Previews for legibility ---
    font_title = ImageFont.truetype(FONT, 32)
    font_small = ImageFont.truetype(FONT, 22)

    # Adaptive in a circle on brand green
    circle = opaque_on_green(art, 1024)
    mask = circle_mask(1024)
    adaptive_circle = Image.new("RGB", (1024, 1024), (28, 28, 30))
    adaptive_circle.paste(circle, mask=mask)

    # Notification on dark: actual 96px + a 6x scale-up for inspection
    dark = Image.new("RGB", (1024, 1024), (20, 22, 26))
    n6 = notify.resize((96 * 6, 96 * 6), Image.Resampling.NEAREST)  # show pixels
    n6_smooth = notify.resize((96 * 6, 96 * 6), Image.Resampling.LANCZOS)
    # Use smooth scale-up in the centre, actual size under it
    cx = (1024 - n6_smooth.width) // 2
    dark.paste(n6_smooth, (cx, 180), n6_smooth)
    dark.paste(notify, ((1024 - 96) // 2, 180 + n6_smooth.height + 36), notify)
    d = ImageDraw.Draw(dark)
    d.text((512, 140), "6× scale", font=font_small, fill=(180, 180, 180), anchor="mm")
    d.text((512, 180 + n6_smooth.height + 24), "actual 96px", font=font_small, fill=(180, 180, 180), anchor="mm")

    gap = 36
    label_h = 72
    # Bottom strip: 48px and 192px of the app icon (and adaptive circle)
    icon48 = icon.resize((48, 48), Image.Resampling.LANCZOS)
    icon192 = icon.resize((192, 192), Image.Resampling.LANCZOS)
    ad48 = adaptive_circle.resize((48, 48), Image.Resampling.LANCZOS)
    ad192 = adaptive_circle.resize((192, 192), Image.Resampling.LANCZOS)

    strip_h = 80 + 192
    width = 1024 * 3 + gap * 4
    height = label_h + 1024 + gap + strip_h + gap
    preview = Image.new("RGB", (width, height), (28, 28, 30))

    def paste_panel(img: Image.Image, x: int, label: str) -> None:
        preview.paste(img, (x, label_h))
        ImageDraw.Draw(preview).text(
            (x + img.width // 2, label_h // 2),
            label,
            font=font_title,
            fill=(240, 240, 240),
            anchor="mm",
        )

    paste_panel(icon, gap, "App icon (1024)")
    paste_panel(adaptive_circle, gap * 2 + 1024, "Adaptive, circle-masked")
    paste_panel(dark, gap * 3 + 1024 * 2, "Notification on dark")

    # Legibility strip
    sy = label_h + 1024 + gap
    ImageDraw.Draw(preview).text(
        (gap, sy + 20),
        "Legibility  —  48px and 192px",
        font=font_title,
        fill=(240, 240, 240),
        anchor="lm",
    )
    # Place 48/192 on a mid-grey so edges are visible
    def checker_paste(im: Image.Image, xy) -> None:
        tile = Image.new("RGB", im.size, (60, 62, 68))
        preview.paste(tile, xy)
        if im.mode == "RGBA":
            preview.paste(im, xy, im)
        else:
            preview.paste(im, xy)

    row_y = sy + 56
    checker_paste(icon48, (gap, row_y + (192 - 48)))
    checker_paste(icon192, (gap + 48 + 24, row_y))
    checker_paste(ad48, (gap + 48 + 24 + 192 + 48, row_y + (192 - 48)))
    checker_paste(ad192, (gap + 48 + 24 + 192 + 48 + 48 + 24, row_y))
    ImageDraw.Draw(preview).text(
        (gap + 24, row_y + 192 + 8),
        "icon 48      icon 192                 adaptive 48      adaptive 192",
        font=font_small,
        fill=(180, 180, 180),
        anchor="lt",
    )

    preview.save(PREVIEW, optimize=True)
    # Also write standalone 48/192 next to assets for quick inspection (not shipped)
    icon48.save("/tmp/icon-48.png")
    icon192.save("/tmp/icon-192.png")
    print("wrote", PREVIEW, preview.size)


if __name__ == "__main__":
    main()
