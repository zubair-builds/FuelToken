#!/usr/bin/env python3
"""Generate Fuel Subsidy app icons and splash from a clean SVG logo.

Concept (per design spec):
  Fuel     = navy pump + hose/nozzle + droplet
  Reminder = navy notification bell with sound-wave arcs
  Subsidy  = green crescent swoosh under the pump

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
PREVIEW = Path("/workspace/FuelToken-icon-preview-v2.png")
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

# Logo artwork in a 1024 viewBox. The mark is designed near the centre with
# padding; later compositing scales it to 70% width (app icon) or 60% (adaptive).
LOGO_SVG = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <g id="logo">
    <!-- Subsidy: thick green crescent swoosh, left side → under the pump. Behind the body. -->
    <path d="M 272 440
             C 228 490, 198 580, 228 670
             C 258 760, 360 828, 500 842"
          fill="none" stroke="{GREEN}" stroke-width="88"
          stroke-linecap="round" stroke-linejoin="round"/>

    <!-- Fuel: navy rounded-rectangle pump body + white display -->
    <rect x="300" y="230" width="380" height="500" rx="86" fill="{NAVY}"/>
    <!-- Display is inset more on the right so the hose can start in the navy frame. -->
    <rect x="348" y="278" width="252" height="128" rx="20" fill="{WHITE}"/>

    <!-- Fuel: hose rises from the top-right, curves right, ends in a downward nozzle.
         Starts in the navy frame (not the display) so the cap is hidden. -->
    <path d="M 656 300
             C 670 200, 760 148, 850 168
             C 922 186, 948 250, 926 328"
          fill="none" stroke="{NAVY}" stroke-width="62"
          stroke-linecap="round" stroke-linejoin="round"/>
    <!-- Nozzle tip, hanging down from the hose end -->
    <rect x="900" y="316" width="40" height="84" rx="20" fill="{NAVY}"
          transform="rotate(10 920 358)"/>
    <!-- Droplet hanging just below the nozzle tip -->
    <path d="M 912 420
             C 912 420, 878 472, 878 504
             C 878 530, 894 548, 912 548
             C 930 548, 946 530, 946 504
             C 946 472, 912 420, 912 420 Z"
          fill="{NAVY}"/>

    <!-- Reminder: bell overlapping the lower-right corner; waves stay in open space. -->
    <g transform="translate(722 736)">
      <path d="M -96 -6 C -114 10, -114 42, -96 58"
            fill="none" stroke="{NAVY}" stroke-width="18" stroke-linecap="round"/>
      <path d="M -124 -28 C -154 0, -154 56, -124 84"
            fill="none" stroke="{NAVY}" stroke-width="18" stroke-linecap="round"/>
      <path d="M 96 -6 C 114 10, 114 42, 96 58"
            fill="none" stroke="{NAVY}" stroke-width="18" stroke-linecap="round"/>
      <path d="M 124 -28 C 154 0, 154 56, 124 84"
            fill="none" stroke="{NAVY}" stroke-width="18" stroke-linecap="round"/>
      <!-- Yoke -->
      <rect x="-14" y="-128" width="28" height="28" rx="12" fill="{NAVY}"/>
      <!-- Bell body: narrow dome, gentle flare, clearly a bell -->
      <path d="M -48 -14
               C -48 -108, 48 -108, 48 -14
               L 54 32
               C 62 60, 36 76, 0 76
               C -36 76, -62 60, -54 32
               Z"
            fill="{NAVY}"/>
      <circle cx="0" cy="96" r="16" fill="{NAVY}"/>
    </g>
  </g>
</svg>
"""

# Monochrome (white) silhouette: pump + hose + droplet + bell. No swoosh, no
# sound waves (too fine at 96px). Display is a cutout so it reads as a pump.
NOTIFY_SVG = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <rect x="300" y="230" width="380" height="500" rx="86" fill="#fff"/>
  <rect x="348" y="278" width="252" height="128" rx="20" fill="#000"/>
  <path d="M 656 300
           C 670 200, 760 148, 850 168
           C 922 186, 948 250, 926 328"
        fill="none" stroke="#fff" stroke-width="62"
        stroke-linecap="round"/>
  <rect x="900" y="316" width="40" height="84" rx="20" fill="#fff"
        transform="rotate(10 920 358)"/>
  <path d="M 912 420
           C 912 420, 878 472, 878 504
           C 878 530, 894 548, 912 548
           C 930 548, 946 530, 946 504
           C 946 472, 912 420, 912 420 Z"
        fill="#fff"/>
  <g transform="translate(722 736)">
    <rect x="-14" y="-128" width="28" height="28" rx="12" fill="#fff"/>
    <path d="M -48 -14
             C -48 -108, 48 -108, 48 -14
             L 54 32
             C 62 60, 36 76, 0 76
             C -36 76, -62 60, -54 32
             Z"
          fill="#fff"/>
    <circle cx="0" cy="96" r="16" fill="#fff"/>
  </g>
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
    scale = target_w / cropped.width
    target_h = max(1, int(cropped.height * scale))
    fitted = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    x = (canvas_size - target_w) // 2
    y = (canvas_size - target_h) // 2
    canvas.paste(fitted, (x, y), fitted)
    return canvas


def opaque_white(art: Image.Image, size: int = 1024) -> Image.Image:
    bg = Image.new("RGB", (size, size), WHITE_RGB)
    if art.size != (size, size):
        art = art.resize((size, size), Image.Resampling.LANCZOS)
    bg.paste(art, mask=art.split()[-1])
    return bg


def punch_black_to_transparent(im: Image.Image, threshold: int = 80) -> Image.Image:
    """Turn near-black pixels (the display cutout) fully transparent."""
    im = im.copy()
    pix = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a and r < threshold and g < threshold and b < threshold:
                pix[x, y] = (255, 255, 255, 0)
            elif a:
                # Force remaining opaque pixels to pure white
                pix[x, y] = (255, 255, 255, a)
    return im


def draw_tracked(draw: ImageDraw.ImageDraw, text: str, cx: int, cy: int,
                 font: ImageFont.FreeTypeFont, fill, tracking: int, anchor="mm") -> None:
    """Draw centred (or otherwise anchored) text with extra letter-spacing."""
    glyphs = list(text)
    widths = [font.getlength(ch) for ch in glyphs]
    total = sum(widths) + tracking * (len(glyphs) - 1)
    # Convert anchor to a left/baseline starting point, assuming mm-like centre.
    if "m" in anchor:
        x = cx - total / 2
    else:
        x = cx
    # Use a dummy to get vertical centre
    bbox = font.getbbox("Ag")
    mid_y = cy - (bbox[1] + bbox[3]) / 2 if "m" in anchor else cy
    for ch, w in zip(glyphs, widths):
        draw.text((x, mid_y), ch, font=font, fill=fill, anchor="lt")
        x += w + tracking


def make_splash(logo: Image.Image) -> Image.Image:
    """Portrait splash with logo + typography baked in (plugin has no text fields)."""
    W, H = 1284, 1700
    canvas = Image.new("RGB", (W, H), WHITE_RGB)
    # Logo: about 52% of width, placed in the upper-middle.
    bbox = content_bbox(logo)
    mark = logo.crop(bbox)
    mark_w = int(W * 0.52)
    mark_h = int(mark.height * (mark_w / mark.width))
    mark = mark.resize((mark_w, mark_h), Image.Resampling.LANCZOS)

    # Vertical layout, optically centred as a group.
    title_font = ImageFont.truetype(FONT_BOLD, 118)
    tag_font = ImageFont.truetype(FONT_MEDIUM, 42)
    line_font = ImageFont.truetype(FONT_REGULAR, 36)

    # Measure typography block
    title = "Fuel Subsidy"
    tag = "Reminder & Notification"
    # tracking for the tagline (px extra between glyphs at this size)
    tag_tracking = 6
    title_bbox = title_font.getbbox(title)
    title_h = title_bbox[3] - title_bbox[1]

    gap_logo_title = 72
    gap_title_tag = 28
    gap_tag_div = 56
    gap_div_copy = 48
    line_gap = 10
    copy1, copy2 = "Stay informed.", "Get your subsidy."
    c1_h = line_font.getbbox(copy1)[3] - line_font.getbbox(copy1)[1]
    c2_h = line_font.getbbox(copy2)[3] - line_font.getbbox(copy2)[1]

    block_h = (
        mark_h
        + gap_logo_title
        + title_h
        + gap_title_tag
        + 50  # tagline line
        + gap_tag_div
        + 18  # divider + dot
        + gap_div_copy
        + c1_h
        + line_gap
        + c2_h
    )
    top = (H - block_h) // 2 - 20  # slightly above geometric centre

    cx = W // 2
    x = cx - mark_w // 2
    canvas.paste(mark, (x, top), mark)
    y = top + mark_h + gap_logo_title

    draw = ImageDraw.Draw(canvas)
    # Title
    draw.text((cx, y), title, font=title_font, fill=NAVY_RGB, anchor="mt")
    y += title_h + gap_title_tag

    # Letter-spaced tagline
    draw_tracked(draw, tag, cx, y + 22, tag_font, NAVY_RGB, tag_tracking, anchor="mm")
    y += 50 + gap_tag_div

    # Thin divider with a green dot in the centre
    div_w = 280
    div_y = y + 8
    draw.line((cx - div_w // 2, div_y, cx + div_w // 2, div_y), fill=NAVY_RGB, width=3)
    # gap under the dot so the line doesn't show through
    dot_r = 10
    draw.rectangle((cx - 18, div_y - 6, cx + 18, div_y + 6), fill=WHITE_RGB)
    draw.ellipse((cx - dot_r, div_y - dot_r, cx + dot_r, div_y + dot_r), fill=GREEN_RGB)
    y += 18 + gap_div_copy

    draw.text((cx, y), copy1, font=line_font, fill=NAVY_RGB, anchor="mt")
    y += c1_h + line_gap
    draw.text((cx, y), copy2, font=line_font, fill=NAVY_RGB, anchor="mt")
    return canvas


def circle_mask(size: int) -> Image.Image:
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((1, 1, size - 2, size - 2), fill=255)
    return m


def phone_frame(splash: Image.Image, frame_h: int = 1024) -> Image.Image:
    """Splash inside a simple rounded phone bezel, letterboxed to a square panel."""
    # Phone aspect ~ 9:19.5
    bezel = 14
    phone_h = frame_h - 40
    phone_w = int(phone_h * 9 / 19.5)
    panel = Image.new("RGB", (1024, 1024), (28, 28, 30))
    px = (1024 - phone_w) // 2
    py = (1024 - phone_h) // 2
    draw = ImageDraw.Draw(panel)
    # Outer bezel
    draw.rounded_rectangle((px, py, px + phone_w, py + phone_h), radius=56, fill=(20, 22, 26))
    inner = (px + bezel, py + bezel, px + phone_w - bezel, py + phone_h - bezel)
    # Screen
    screen_w = inner[2] - inner[0]
    screen_h = inner[3] - inner[1]
    # Scale splash to cover the screen width, centre vertically
    scale = screen_w / splash.width
    sh = int(splash.height * scale)
    fitted = splash.resize((screen_w, sh), Image.Resampling.LANCZOS)
    screen = Image.new("RGB", (screen_w, screen_h), WHITE_RGB)
    sy = (screen_h - sh) // 2
    screen.paste(fitted, (0, sy))
    # Rounded-corner screen via mask
    mask = Image.new("L", (screen_w, screen_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, screen_w - 1, screen_h - 1), radius=42, fill=255)
    panel.paste(screen, (inner[0], inner[1]), mask)
    # Subtle side button / camera pill
    cx = 1024 // 2
    draw.rounded_rectangle((cx - 40, py + 22, cx + 40, py + 32), radius=5, fill=(50, 52, 56))
    return panel


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    LOGO_SVG_PATH.write_text(LOGO_SVG)
    print("wrote", LOGO_SVG_PATH)

    logo = svg_to_rgba(LOGO_SVG, 1024, scale=4)
    print("logo content bbox", content_bbox(logo))

    # App icon: opaque white, logo at ~70% width, centred
    icon_art = place_scaled(logo, 1024, 0.70)
    icon = opaque_white(icon_art, 1024)
    icon.save(ASSETS / "icon.png", optimize=True)
    print("wrote", ASSETS / "icon.png", icon.size, icon.mode)

    # Adaptive foreground: transparent, logo at ~60% width (inside 66% safe zone)
    adaptive = place_scaled(logo, 1024, 0.60)
    adaptive.save(ASSETS / "adaptive-icon.png", optimize=True)
    bb = content_bbox(adaptive)
    print("wrote adaptive", adaptive.size, "bbox", bb, "safe 171–853",
          "inside" if bb and bb[0] >= 171 and bb[1] >= 171 and bb[2] <= 853 and bb[3] <= 853 else "CHECK")

    # Splash: typography baked in (expo-splash-screen has no text props)
    splash = make_splash(logo)
    splash.save(ASSETS / "splash.png", optimize=True)
    print("wrote", ASSETS / "splash.png", splash.size, splash.mode)

    # Notification: 96x96 white silhouette
    notify_hi = svg_to_rgba(NOTIFY_SVG, 1024, scale=4)
    notify_hi = punch_black_to_transparent(notify_hi)
    # Drop fully-transparent leftover, scale content with padding
    notify_placed = place_scaled(notify_hi, 96, 0.78)
    notify_placed.save(ASSETS / "notification-icon.png", optimize=True)
    print("wrote", ASSETS / "notification-icon.png", notify_placed.size,
          "bbox", content_bbox(notify_placed))

    # --- Preview ---
    font_title = ImageFont.truetype(FONT_SEMIBOLD, 30)
    font_small = ImageFont.truetype(FONT_MEDIUM, 20)

    # Adaptive in a circle on white
    circle_bg = Image.new("RGB", (1024, 1024), WHITE_RGB)
    circle_bg.paste(adaptive, mask=adaptive.split()[-1])
    masked = Image.new("RGB", (1024, 1024), (28, 28, 30))
    masked.paste(circle_bg, mask=circle_mask(1024))

    phone = phone_frame(splash, 1024)

    dark = Image.new("RGB", (1024, 1024), (20, 22, 26))
    n6 = notify_placed.resize((96 * 6, 96 * 6), Image.Resampling.LANCZOS)
    dark.paste(n6, ((1024 - n6.width) // 2, 200), n6)
    dark.paste(notify_placed, ((1024 - 96) // 2, 200 + n6.height + 48), notify_placed)
    d = ImageDraw.Draw(dark)
    d.text((512, 160), "6× scale", font=font_small, fill=(180, 180, 180), anchor="mm")
    d.text((512, 200 + n6.height + 28), "actual 96px", font=font_small, fill=(180, 180, 180), anchor="mm")

    # 48 / 192 legibility
    icon48 = icon.resize((48, 48), Image.Resampling.LANCZOS)
    icon192 = icon.resize((192, 192), Image.Resampling.LANCZOS)
    ad48 = masked.resize((48, 48), Image.Resampling.LANCZOS)
    ad192 = masked.resize((192, 192), Image.Resampling.LANCZOS)
    icon48.save("/tmp/icon-48.png")
    icon192.save("/tmp/icon-192.png")

    gap = 36
    label_h = 72
    strip_h = 80 + 192
    width = 1024 * 4 + gap * 5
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

    # 48px on mid-grey so the white icon edge is visible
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
