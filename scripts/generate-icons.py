#!/usr/bin/env python3
"""Generate Fuel Subsidy icons, splash, and Play Store assets.

Concept:
  Fuel           = navy pump + hose/nozzle (droplet only if it stays clear at 48px)
  SMS Reminders  = navy chat bubble with a clock, overlapping the pump's lower right
  Subsidy        = green crescent curve under the pump

Colors: navy #104B85, accent green #20C779, white #FFFFFF.
Flat: no gradients or shadows.
"""
from __future__ import annotations

import io
from pathlib import Path

import cairosvg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
STORE = ROOT / "store-assets"
PREVIEW = Path("/workspace/FuelToken-icon-preview-v3.png")
LOGO_SVG_PATH = ROOT / "scripts" / "logo.svg"

NAVY = "#104B85"
NAVY_RGB = (16, 75, 133)
GREEN = "#20C779"
GREEN_RGB = (32, 199, 121)
WHITE = "#FFFFFF"
WHITE_RGB = (255, 255, 255)

FONT_BOLD = "/usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-Bold.ttf"
FONT_SEMIBOLD = "/usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-SemiBold.ttf"
FONT_MEDIUM = "/usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-Medium.ttf"
FONT_REGULAR = "/usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-Regular.ttf"

# Artwork in a 1024 viewBox. The bubble is intentionally large so the
# clock stays readable when the whole mark is shown at 48px.
# No droplet: at 48px it competed with the bubble+clock and felt like a
# fourth element. Hose/nozzle already reads as fuel.
LOGO_SVG = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <g id="logo">
    <!-- Subsidy: thick green curve, left side → under the pump. Behind the body. -->
    <path d="M 250 450
             C 205 510, 185 610, 220 700
             C 258 800, 370 860, 520 868"
          fill="none" stroke="{GREEN}" stroke-width="88"
          stroke-linecap="round" stroke-linejoin="round"/>

    <!-- Fuel: navy rounded-rectangle pump + white display -->
    <rect x="275" y="210" width="390" height="500" rx="86" fill="{NAVY}"/>
    <rect x="323" y="258" width="260" height="128" rx="20" fill="{WHITE}"/>

    <!-- Hose rises from the top-right and curves right into a downward nozzle.
         Starts in the navy frame (not the display) so the cap is hidden. -->
    <path d="M 640 280
             C 660 175, 760 128, 850 150
             C 925 170, 952 240, 930 320"
          fill="none" stroke="{NAVY}" stroke-width="64"
          stroke-linecap="round" stroke-linejoin="round"/>
    <rect x="904" y="306" width="40" height="86" rx="20" fill="{NAVY}"
          transform="rotate(10 924 349)"/>

    <!-- SMS Reminders: chat bubble overlapping the lower-right corner,
         with a clock badge on its top-right. -->
    <g transform="translate(730 700)">
      <!-- Tail, pointing toward the pump -->
      <path d="M -70 36 L -132 92 L -28 62 Z" fill="{NAVY}"/>
      <!-- Bubble body -->
      <rect x="-110" y="-96" width="250" height="200" rx="56" fill="{NAVY}"/>
    </g>
    <!-- Clock badge overlapping the bubble's top-right corner -->
    <g transform="translate(860 615)">
      <circle r="78" fill="{WHITE}"/>
      <circle r="64" fill="none" stroke="{NAVY}" stroke-width="14"/>
      <!-- 12 o'clock tick -->
      <rect x="-8" y="-56" width="16" height="28" rx="8" fill="{NAVY}"/>
      <!-- Hands at ~10:10 -->
      <line x1="0" y1="0" x2="-28" y2="-24" stroke="{NAVY}" stroke-width="14" stroke-linecap="round"/>
      <line x1="0" y1="0" x2="32" y2="-34" stroke="{NAVY}" stroke-width="12" stroke-linecap="round"/>
      <circle r="10" fill="{NAVY}"/>
    </g>
  </g>
</svg>
"""

# White silhouette: pump + bubble. Clock badge is a solid white disc
# (no hands — they would vanish on a white bubble). Display is a cutout.
NOTIFY_SVG = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <rect x="275" y="210" width="390" height="500" rx="86" fill="#fff"/>
  <rect x="323" y="258" width="260" height="128" rx="20" fill="#000"/>
  <path d="M 640 280
           C 660 175, 760 128, 850 150
           C 925 170, 952 240, 930 320"
        fill="none" stroke="#fff" stroke-width="64"
        stroke-linecap="round"/>
  <rect x="904" y="306" width="40" height="86" rx="20" fill="#fff"
        transform="rotate(10 924 349)"/>
  <g transform="translate(730 700)">
    <path d="M -70 36 L -132 92 L -28 62 Z" fill="#fff"/>
    <rect x="-110" y="-96" width="250" height="200" rx="56" fill="#fff"/>
  </g>
  <circle cx="860" cy="615" r="78" fill="#fff"/>
</svg>
"""


def svg_to_rgba(svg: str, size: int, scale: int = 4) -> Image.Image:
    raw = cairosvg.svg2png(
        bytestring=svg.encode("utf-8"),
        output_width=size * scale,
        output_height=size * scale,
    )
    im = Image.open(io.BytesIO(raw)).convert("RGBA")
    if im.size != (size, size):
        im = im.resize((size, size), Image.Resampling.LANCZOS)
    return im


def content_bbox(im: Image.Image) -> tuple[int, int, int, int]:
    return im.split()[-1].getbbox()


def place_scaled(src: Image.Image, canvas_size: int, width_frac: float) -> Image.Image:
    """Centre `src`'s opaque content at `width_frac` of canvas width."""
    bbox = content_bbox(src)
    cropped = src.crop(bbox)
    target_w = int(canvas_size * width_frac)
    target_h = max(1, int(cropped.height * (target_w / cropped.width)))
    fitted = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    x = (canvas_size - target_w) // 2
    y = (canvas_size - target_h) // 2
    canvas.paste(fitted, (x, y), fitted)
    return canvas


def opaque_white(art: Image.Image, size: int) -> Image.Image:
    bg = Image.new("RGB", (size, size), WHITE_RGB)
    if art.size != (size, size):
        art = art.resize((size, size), Image.Resampling.LANCZOS)
    bg.paste(art, mask=art.split()[-1])
    return bg


def punch_black_to_transparent(im: Image.Image, threshold: int = 80) -> Image.Image:
    im = im.copy()
    pix = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a and r < threshold and g < threshold and b < threshold:
                pix[x, y] = (255, 255, 255, 0)
            elif a:
                pix[x, y] = (255, 255, 255, a)
    return im


def circle_mask(size: int) -> Image.Image:
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((1, 1, size - 2, size - 2), fill=255)
    return m


def make_splash_logo(logo: Image.Image) -> Image.Image:
    """Logo-only splash (transparent). System splash crops baked-in text on Android 12+."""
    return place_scaled(logo, 1024, 0.72)


def make_feature_graphic(logo: Image.Image) -> Image.Image:
    """1024x500 Play feature graphic: logo left, title + tagline, flat green accent."""
    W, H = 1024, 500
    canvas = Image.new("RGB", (W, H), WHITE_RGB)
    draw = ImageDraw.Draw(canvas)

    # Subtle flat green accent in the far bottom-right, away from the logo swoosh.
    accent_svg = f"""<?xml version="1.0" encoding="UTF-8"?>
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 500" width="1024" height="500">
      <path d="M 1024 280 C 940 340, 900 420, 860 500"
            fill="none" stroke="{GREEN}" stroke-width="48"
            stroke-linecap="round"/>
    </svg>
    """
    accent = Image.open(io.BytesIO(cairosvg.svg2png(
        bytestring=accent_svg.encode(), output_width=W * 3, output_height=H * 3
    ))).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    canvas.paste(accent, (0, 0), accent)

    # Logo on the left
    mark = logo.crop(content_bbox(logo))
    mark_h = 360
    mark_w = int(mark.width * (mark_h / mark.height))
    mark = mark.resize((mark_w, mark_h), Image.Resampling.LANCZOS)
    logo_x, logo_y = 56, (H - mark_h) // 2
    canvas.paste(mark, (logo_x, logo_y), mark)

    # Type on the right of the logo
    title_font = ImageFont.truetype(FONT_BOLD, 72)
    tag_font = ImageFont.truetype(FONT_SEMIBOLD, 36)
    text_left = logo_x + mark_w + 40
    # Vertically centre the two-line stack
    title = "Fuel Subsidy"
    tag = "SMS Reminders"
    title_bb = title_font.getbbox(title)
    tag_bb = tag_font.getbbox(tag)
    title_h = title_bb[3] - title_bb[1]
    tag_h = tag_bb[3] - tag_bb[1]
    gap = 10
    stack_h = title_h + gap + tag_h
    ty = (H - stack_h) // 2 - title_bb[1]
    draw.text((text_left, ty), title, font=title_font, fill=NAVY_RGB)
    # Letter-spaced tagline
    tracking = 4
    glyphs = list(tag)
    widths = [tag_font.getlength(ch) for ch in glyphs]
    y_tag = ty + title_h + gap - tag_bb[1]
    x = text_left
    # A little optical top-align with the title's left edge
    for ch, w in zip(glyphs, widths):
        draw.text((x, y_tag), ch, font=tag_font, fill=NAVY_RGB)
        x += w + tracking

    return canvas


def phone_frame(splash_rgb: Image.Image, frame_h: int = 1024) -> Image.Image:
    bezel = 14
    phone_h = frame_h - 40
    phone_w = int(phone_h * 9 / 19.5)
    panel = Image.new("RGB", (1024, 1024), (28, 28, 30))
    px = (1024 - phone_w) // 2
    py = (1024 - phone_h) // 2
    draw = ImageDraw.Draw(panel)
    draw.rounded_rectangle((px, py, px + phone_w, py + phone_h), radius=56, fill=(20, 22, 26))
    inner = (px + bezel, py + bezel, px + phone_w - bezel, py + phone_h - bezel)
    screen_w = inner[2] - inner[0]
    screen_h = inner[3] - inner[1]
    # Logo-only splash: white screen, logo centred (same as Android 12+ system splash)
    screen = Image.new("RGB", (screen_w, screen_h), WHITE_RGB)
    # Scale logo to a similar fraction as imageWidth 220 on a ~360dp-wide phone ≈ 61%
    logo_w = int(screen_w * 0.62)
    art = splash_rgb
    if art.mode != "RGBA":
        # treat non-white as logo... but we pass a transparent-logo composited on white already
        pass
    # splash_rgb may be RGB (logo already on white). Centre a cropped content box.
    # Use a copy with a fake alpha from non-white pixels if needed.
    if art.mode == "RGB":
        a = Image.new("L", art.size, 0)
        # Not necessary — just scale the whole square logo image
        fitted = art.resize((logo_w, logo_w), Image.Resampling.LANCZOS)
    else:
        bbox = content_bbox(art)
        cropped = art.crop(bbox)
        fitted_h = int(cropped.height * (logo_w / cropped.width))
        fitted = cropped.resize((logo_w, fitted_h), Image.Resampling.LANCZOS)
        bg = Image.new("RGB", fitted.size, WHITE_RGB)
        bg.paste(fitted, mask=fitted.split()[-1])
        fitted = bg
        logo_w, logo_h = fitted.size
    sx = (screen_w - fitted.size[0]) // 2
    sy = (screen_h - fitted.size[1]) // 2
    screen.paste(fitted, (sx, sy))
    mask = Image.new("L", (screen_w, screen_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, screen_w - 1, screen_h - 1), radius=42, fill=255)
    panel.paste(screen, (inner[0], inner[1]), mask)
    cx = 1024 // 2
    draw.rounded_rectangle((cx - 40, py + 22, cx + 40, py + 32), radius=5, fill=(50, 52, 56))
    return panel


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    STORE.mkdir(parents=True, exist_ok=True)
    LOGO_SVG_PATH.write_text(LOGO_SVG)
    print("wrote", LOGO_SVG_PATH)

    logo = svg_to_rgba(LOGO_SVG, 1024, scale=4)
    print("logo content bbox", content_bbox(logo))

    # 1. App icon: opaque white, logo only, ~70% width
    icon_art = place_scaled(logo, 1024, 0.70)
    icon = opaque_white(icon_art, 1024)
    icon.save(ASSETS / "icon.png", optimize=True)
    print("wrote", ASSETS / "icon.png", icon.size, icon.mode)

    # 2. Adaptive foreground: whole logo inside the centre 2/3 (66.7%) safe zone.
    #    Use 0.62 width so height also stays inside 171–853 after centring.
    adaptive = place_scaled(logo, 1024, 0.62)
    adaptive.save(ASSETS / "adaptive-icon.png", optimize=True)
    bb = content_bbox(adaptive)
    safe = bb and bb[0] >= 171 and bb[1] >= 171 and bb[2] <= 853 and bb[3] <= 853
    print("wrote adaptive", adaptive.size, "bbox", bb, "safe 171–853", "OK" if safe else "CHECK")

    # 3. Splash: LOGO ONLY, transparent (plugin supplies white background)
    splash = make_splash_logo(logo)
    splash.save(ASSETS / "splash.png", optimize=True)
    print("wrote", ASSETS / "splash.png", splash.size, splash.mode)

    # 4. Notification: 96x96 white silhouette
    notify_hi = punch_black_to_transparent(svg_to_rgba(NOTIFY_SVG, 1024, scale=4))
    notify = place_scaled(notify_hi, 96, 0.78)
    notify.save(ASSETS / "notification-icon.png", optimize=True)
    print("wrote", ASSETS / "notification-icon.png", notify.size, "bbox", content_bbox(notify))

    # 5. Play Store assets
    icon512 = opaque_white(place_scaled(logo, 512, 0.70), 512).convert("RGBA")
    # Ensure truly opaque 32-bit
    bg = Image.new("RGBA", (512, 512), (255, 255, 255, 255))
    bg.paste(icon512, mask=icon512.split()[-1] if icon512.mode == "RGBA" else None)
    bg.save(STORE / "icon-512.png", optimize=True)
    print("wrote", STORE / "icon-512.png", bg.size, bg.mode, "bytes", (STORE / "icon-512.png").stat().st_size)

    feature = make_feature_graphic(logo)
    feature.save(STORE / "feature-graphic.png", optimize=True)
    print("wrote", STORE / "feature-graphic.png", feature.size, feature.mode,
          "bytes", (STORE / "feature-graphic.png").stat().st_size)

    # --- Preview ---
    font_title = ImageFont.truetype(FONT_SEMIBOLD, 30)
    font_small = ImageFont.truetype(FONT_MEDIUM, 20)

    circle_bg = Image.new("RGB", (1024, 1024), WHITE_RGB)
    circle_bg.paste(adaptive, mask=adaptive.split()[-1])
    masked = Image.new("RGB", (1024, 1024), (28, 28, 30))
    masked.paste(circle_bg, mask=circle_mask(1024))

    phone = phone_frame(splash, 1024)

    dark = Image.new("RGB", (1024, 1024), (20, 22, 26))
    n6 = notify.resize((96 * 6, 96 * 6), Image.Resampling.LANCZOS)
    dark.paste(n6, ((1024 - n6.width) // 2, 200), n6)
    dark.paste(notify, ((1024 - 96) // 2, 200 + n6.height + 48), notify)
    d = ImageDraw.Draw(dark)
    d.text((512, 160), "6× scale", font=font_small, fill=(180, 180, 180), anchor="mm")
    d.text((512, 200 + n6.height + 28), "actual 96px", font=font_small, fill=(180, 180, 180), anchor="mm")

    icon48 = icon.resize((48, 48), Image.Resampling.LANCZOS)
    icon192 = icon.resize((192, 192), Image.Resampling.LANCZOS)
    ad48 = masked.resize((48, 48), Image.Resampling.LANCZOS)
    ad192 = masked.resize((192, 192), Image.Resampling.LANCZOS)
    icon48.save("/tmp/icon-48.png")
    icon192.save("/tmp/icon-192.png")

    # Feature graphic is 1024x500 — sit it on a labelled 1024x1024 panel
    feat_panel = Image.new("RGB", (1024, 1024), (28, 28, 30))
    fy = (1024 - 500) // 2
    feat_panel.paste(feature, (0, fy))

    gap = 36
    label_h = 72
    strip_h = 80 + 192
    # 5 panels of 1024: icon, adaptive, splash, notification, feature
    n_panels = 5
    width = 1024 * n_panels + gap * (n_panels + 1)
    height = label_h + 1024 + gap + strip_h + gap
    preview = Image.new("RGB", (width, height), (28, 28, 30))

    def paste_panel(img: Image.Image, x: int, label: str) -> None:
        preview.paste(img, (x, label_h))
        ImageDraw.Draw(preview).text(
            (x + img.width // 2, label_h // 2),
            label, font=font_title, fill=(240, 240, 240), anchor="mm",
        )

    paste_panel(icon, gap, "App icon (1024)")
    paste_panel(masked, gap * 2 + 1024, "Adaptive, circle-masked")
    paste_panel(phone, gap * 3 + 1024 * 2, "Splash in phone frame")
    paste_panel(dark, gap * 4 + 1024 * 3, "Notification on dark")
    paste_panel(feat_panel, gap * 5 + 1024 * 4, "Feature graphic 1024×500")

    sy = label_h + 1024 + gap
    ImageDraw.Draw(preview).text(
        (gap, sy + 20), "Legibility  —  48px and 192px",
        font=font_title, fill=(240, 240, 240), anchor="lm",
    )
    row_y = sy + 56

    def paste_on_tile(im: Image.Image, xy, bg=(60, 62, 68)) -> None:
        tile = Image.new("RGB", im.size, bg)
        preview.paste(tile, xy)
        if im.mode == "RGBA":
            preview.paste(im, xy, im)
        else:
            preview.paste(im, xy)

    paste_on_tile(icon48, (gap, row_y + (192 - 48)))
    paste_on_tile(icon192, (gap + 48 + 24, row_y))
    paste_on_tile(ad48, (gap + 48 + 24 + 192 + 48, row_y + (192 - 48)))
    paste_on_tile(ad192, (gap + 48 + 24 + 192 + 48 + 48 + 24, row_y))
    ImageDraw.Draw(preview).text(
        (gap, row_y + 192 + 10),
        "icon 48      icon 192                 adaptive 48      adaptive 192",
        font=font_small, fill=(180, 180, 180), anchor="lt",
    )

    preview.save(PREVIEW, optimize=True)
    print("wrote", PREVIEW, preview.size)


if __name__ == "__main__":
    main()
