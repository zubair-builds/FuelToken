#!/usr/bin/env python3
"""Generate Fuel Subsidy icons from the option-D mark.

Faithful recreation of the chosen artwork: a tall navy pump, a slim
hose ending in a pistol nozzle and teardrop, a bell with a white
halo and two sound-wave arcs, and a tapered green crescent under
the whole mark. Colors: navy #104B85, green #20C779, white #FFFFFF.
Flat: no gradients or shadows.
"""
from __future__ import annotations

import io
from pathlib import Path

import cairosvg
from PIL import Image, ImageDraw, ImageFont, ImageChops

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
STORE = ROOT / "store-assets"
PREVIEW = Path("/workspace/FuelToken-icon-preview-D.png")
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


def place_scaled(src: Image.Image, canvas_size: int, width_frac: float,
                 bg=None) -> Image.Image:
    bbox = content_bbox(src)
    cropped = src.crop(bbox)
    target_w = int(canvas_size * width_frac)
    target_h = max(1, int(cropped.height * (target_w / cropped.width)))
    # If height would exceed the fraction, fit by height instead so the
    # whole mark stays inside a square of that fraction.
    max_h = int(canvas_size * width_frac * (cropped.height / cropped.width) + 0)
    # Keep the aspect; if the mark is slightly shorter than wide, width_frac is enough.
    fitted = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    if bg is None:
        canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    else:
        canvas = Image.new("RGBA", (canvas_size, canvas_size), bg)
    x = (canvas_size - target_w) // 2
    y = (canvas_size - target_h) // 2
    canvas.paste(fitted, (x, y), fitted)
    return canvas


def place_inside_safe_zone(src: Image.Image, canvas_size: int = 1024,
                           safe_frac: float = 0.66) -> Image.Image:
    """Scale the whole mark to fit inside the centre `safe_frac` square."""
    bbox = content_bbox(src)
    cropped = src.crop(bbox)
    safe = int(canvas_size * safe_frac)
    scale = min(safe / cropped.width, safe / cropped.height)
    tw, th = int(cropped.width * scale), int(cropped.height * scale)
    fitted = cropped.resize((tw, th), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    canvas.paste(fitted, ((canvas_size - tw) // 2, (canvas_size - th) // 2), fitted)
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


def to_black_silhouette(im: Image.Image) -> Image.Image:
    """White-or-any opaque pixels become black; transparent stays transparent."""
    im = im.copy()
    pix = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a and not (r < 80 and g < 80 and b < 80):
                pix[x, y] = (0, 0, 0, 255)
            elif a:
                pix[x, y] = (0, 0, 0, 0)
    return im


def circle_mask(size: int) -> Image.Image:
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((1, 1, size - 2, size - 2), fill=255)
    return m


def squircle_mask(size: int, r_frac: float = 0.22) -> Image.Image:
    m = Image.new("L", (size, size), 0)
    r = int(size * r_frac)
    ImageDraw.Draw(m).rounded_rectangle((1, 1, size - 2, size - 2), radius=r, fill=255)
    return m


def make_feature_graphic(logo: Image.Image) -> Image.Image:
    W, H = 1024, 500
    canvas = Image.new("RGB", (W, H), WHITE_RGB)
    draw = ImageDraw.Draw(canvas)

    mark = logo.crop(content_bbox(logo))
    mark_h = 380
    mark_w = int(mark.width * (mark_h / mark.height))
    mark = mark.resize((mark_w, mark_h), Image.Resampling.LANCZOS)
    logo_x, logo_y = 48, (H - mark_h) // 2
    canvas.paste(mark, (logo_x, logo_y), mark)

    title_font = ImageFont.truetype(FONT_BOLD, 68)
    tag_font = ImageFont.truetype(FONT_SEMIBOLD, 34)
    text_left = logo_x + mark_w + 36
    title, tag = "Fuel Subsidy", "SMS Reminders"
    title_bb = title_font.getbbox(title)
    tag_bb = tag_font.getbbox(tag)
    title_h = title_bb[3] - title_bb[1]
    tag_h = tag_bb[3] - tag_bb[1]
    gap = 14
    stack_h = title_h + gap + tag_h
    ty = (H - stack_h) // 2 - title_bb[1]
    draw.text((text_left, ty), title, font=title_font, fill=NAVY_RGB)
    draw.text((text_left, ty + title_h + gap - tag_bb[1]), tag, font=tag_font, fill=GREEN_RGB)
    return canvas


def phone_frame(splash_rgba: Image.Image, frame: int = 1024) -> Image.Image:
    bezel = 14
    phone_h = frame - 40
    phone_w = int(phone_h * 9 / 19.5)
    panel = Image.new("RGB", (frame, frame), (28, 28, 30))
    px, py = (frame - phone_w) // 2, (frame - phone_h) // 2
    draw = ImageDraw.Draw(panel)
    draw.rounded_rectangle((px, py, px + phone_w, py + phone_h), radius=56, fill=(20, 22, 26))
    inner = (px + bezel, py + bezel, px + phone_w - bezel, py + phone_h - bezel)
    sw, sh = inner[2] - inner[0], inner[3] - inner[1]
    screen = Image.new("RGB", (sw, sh), WHITE_RGB)
    # Logo-only splash, similar visual weight to imageWidth 220 on a ~360dp phone
    bbox = content_bbox(splash_rgba)
    cropped = splash_rgba.crop(bbox)
    logo_w = int(sw * 0.62)
    logo_h = int(cropped.height * (logo_w / cropped.width))
    fitted = cropped.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
    screen.paste(fitted, ((sw - logo_w) // 2, (sh - logo_h) // 2), fitted)
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=42, fill=255)
    panel.paste(screen, (inner[0], inner[1]), mask)
    cx = frame // 2
    draw.rounded_rectangle((cx - 40, py + 22, cx + 40, py + 32), radius=5, fill=(50, 52, 56))
    return panel


def overlay_compare(logo_1024: Image.Image, src_path: Path, out: Path) -> None:
    """Side-by-side + difference vs the option-D source, for visual QA."""
    src = Image.open(src_path).convert("RGB")
    ours = opaque_white(logo_1024, 1024)
    # Align by content bbox
    def content_on_white(im):
        a = im if im.mode == "RGB" else opaque_white(im, im.size[0])
        # bbox of non-white
        import numpy as np
        arr = __import__("numpy").array(a)
        mask = __import__("numpy").any(arr < 245, axis=2)
        ys, xs = __import__("numpy").where(mask)
        return a, (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)

    s, sb = content_on_white(src)
    o, ob = content_on_white(ours)
    # scale ours content to source content width and centre on a 1024 canvas
    sc = s.crop(sb)
    oc = o.crop(ob)
    oc2 = oc.resize(sc.size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (1024 * 3, 1024), (240, 240, 240))
    canvas.paste(s, (0, 0))
    ours_full = Image.new("RGB", (1024, 1024), WHITE_RGB)
    # paste resized content at the source bbox
    ours_full.paste(oc2, sb[:2])
    canvas.paste(ours_full, (1024, 0))
    # difference
    diff = ImageChops.difference(s, ours_full)
    canvas.paste(diff, (2048, 0))
    canvas.save(out)
    print("wrote compare", out)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    STORE.mkdir(parents=True, exist_ok=True)
    LOGO_SVG = (ROOT / "scripts" / "logo.svg").read_text()
    NOTIFY_SVG = (ROOT / "scripts" / "logo-mono.svg").read_text()
    print("loaded", LOGO_SVG_PATH)

    logo = svg_to_rgba(LOGO_SVG, 1024, scale=4)
    print("logo content bbox", content_bbox(logo))

    # Keep the same generous padding as option D (~66% of the canvas).
    # The source art already sits in a 1024 square; use the native layout
    # for the app icon so it "fills a square cleanly" with no extra tile.
    icon = opaque_white(logo, 1024)
    icon.save(ASSETS / "icon.png", optimize=True)
    print("wrote", ASSETS / "icon.png", icon.size, icon.mode)

    # Adaptive: whole mark inside the centre ~66% safe zone, transparent
    adaptive = place_inside_safe_zone(logo, 1024, 0.66)
    adaptive.save(ASSETS / "adaptive-icon.png", optimize=True)
    bb = content_bbox(adaptive)
    safe = bb and bb[0] >= 171 and bb[1] >= 171 and bb[2] <= 853 and bb[3] <= 853
    print("wrote adaptive", "bbox", bb, "safe", "OK" if safe else "CHECK")

    # Splash: logo-only, white background (same padding as the app icon)
    splash = opaque_white(logo, 1024)
    # Also keep a transparent logo-only variant if preferred; plugin uses
    # backgroundColor #FFFFFF, so either works. White-bg is safer for cropping.
    splash.save(ASSETS / "splash.png", optimize=True)
    print("wrote splash", splash.size, splash.mode)

    # Notification: 96x96 white silhouette
    notify_hi = punch_black_to_transparent(svg_to_rgba(NOTIFY_SVG, 1024, scale=4))
    notify = place_inside_safe_zone(notify_hi, 96, 0.84)
    notify.save(ASSETS / "notification-icon.png", optimize=True)
    print("wrote notify", notify.size, "bbox", content_bbox(notify))

    # Adaptive monochrome (Android 13+ themed icons): black glyph on transparent
    mono = to_black_silhouette(place_inside_safe_zone(
        punch_black_to_transparent(svg_to_rgba(NOTIFY_SVG, 1024, scale=4)),
        1024, 0.66,
    ))
    mono.save(ASSETS / "adaptive-monochrome.png", optimize=True)
    print("wrote monochrome", mono.size, "bbox", content_bbox(mono))

    # Play Store
    icon512 = opaque_white(logo, 512)  # scale whole 1024 including padding
    # 512 from 1024 is a clean downsample
    icon512 = icon.resize((512, 512), Image.Resampling.LANCZOS)
    icon512.save(STORE / "icon-512.png", optimize=True)
    print("wrote icon-512", icon512.size, icon512.mode,
          "bytes", (STORE / "icon-512.png").stat().st_size)

    feature = make_feature_graphic(logo)
    feature.save(STORE / "feature-graphic.png", optimize=True)
    print("wrote feature", feature.size, "bytes", (STORE / "feature-graphic.png").stat().st_size)

    # Overlay compare vs option D for QA
    src = Path("/tmp/option-d.jpg")
    if src.exists():
        overlay_compare(logo, src, Path("/tmp/option-d-compare.png"))

    # Preview
    font_title = ImageFont.truetype(FONT_SEMIBOLD, 32)

    circle_bg = Image.new("RGB", (1024, 1024), WHITE_RGB)
    circle_bg.paste(adaptive, mask=adaptive.split()[-1])
    circled = Image.new("RGB", (1024, 1024), (28, 28, 30))
    circled.paste(circle_bg, mask=circle_mask(1024))

    squir_bg = Image.new("RGB", (1024, 1024), WHITE_RGB)
    squir_bg.paste(adaptive, mask=adaptive.split()[-1])
    squir = Image.new("RGB", (1024, 1024), (28, 28, 30))
    squir.paste(squir_bg, mask=squircle_mask(1024, 0.22))

    phone = phone_frame(logo if logo.mode == "RGBA" else splash, 1024)

    feat_panel = Image.new("RGB", (1024, 1024), (28, 28, 30))
    feat_panel.paste(feature, (0, (1024 - 500) // 2))

    gap, label_h, strip_h = 36, 72, 80 + 192
    n = 4  # icon, circle, splash, feature
    width = 1024 * n + gap * (n + 1)
    height = label_h + 1024 + gap + strip_h + gap
    preview = Image.new("RGB", (width, height), (28, 28, 30))
    font_sm = ImageFont.truetype(FONT_MEDIUM, 22)

    def paste_panel(img, x, label):
        preview.paste(img, (x, label_h))
        ImageDraw.Draw(preview).text(
            (x + 512, label_h // 2), label,
            font=font_title, fill=(240, 240, 240), anchor="mm",
        )

    paste_panel(icon, gap, "App icon (1024)")
    paste_panel(circled, gap * 2 + 1024, "Adaptive, circle mask")
    paste_panel(phone, gap * 3 + 1024 * 2, "Splash (logo only)")
    paste_panel(feat_panel, gap * 4 + 1024 * 3, "Feature graphic 1024×500")

    # Bottom strip: squircle at 48 (also @4x so the pixels are visible) and 192
    sq48 = squir.resize((48, 48), Image.Resampling.LANCZOS)
    sq48_4x = sq48.resize((192, 192), Image.Resampling.NEAREST)
    sq192 = squir.resize((192, 192), Image.Resampling.LANCZOS)
    sq48.save("/tmp/icon-48.png")
    sq192.save("/tmp/icon-192.png")

    sy = label_h + 1024 + gap
    draw = ImageDraw.Draw(preview)
    # Fixed-width columns so the 48px tile and its label don't collide
    col_w = 240
    items = [
        (sq48, "Squircle 48px"),
        (sq48_4x, "Squircle 48px @4x"),
        (sq192, "Squircle 192px"),
    ]
    x = gap
    for im, label in items:
        draw.text((x + col_w // 2, sy + 18), label,
                  font=font_sm, fill=(240, 240, 240), anchor="mm")
        preview.paste(im, (x + (col_w - im.size[0]) // 2,
                           sy + 56 + (192 - im.size[1])))
        x += col_w
    preview.save(PREVIEW, optimize=True)
    print("wrote", PREVIEW, preview.size)


if __name__ == "__main__":
    main()
