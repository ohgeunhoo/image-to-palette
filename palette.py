"""Image-to-Palette: image analysis and practical slide color suggestions."""
from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#" + "".join(f"{int(v):02X}" for v in rgb)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    channels = np.array(rgb, dtype=float) / 255.0
    linear = np.where(channels <= .04045, channels / 12.92, ((channels + .055) / 1.055) ** 2.4)
    return float(np.dot(linear, [.2126, .7152, .0722]))


def contrast_ratio(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    x, y = sorted((relative_luminance(a), relative_luminance(b)), reverse=True)
    return (x + .05) / (y + .05)


def best_text_color(bg: tuple[int, int, int]) -> tuple[int, int, int]:
    black, white = (0, 0, 0), (255, 255, 255)
    return black if contrast_ratio(bg, black) >= contrast_ratio(bg, white) else white


def analyze(image: Image.Image, count: int = 5, seed: int = 7) -> dict:
    """Extract five representative colors using OpenCV k-means clustering.

    Color shares are approximate sample-cluster proportions, not exact pixel frequencies.
    """
    if count < 1 or count > 10:
        raise ValueError("count must be between 1 and 10")
    src = np.asarray(image.convert("RGB"))
    height, width = src.shape[:2]
    # Avoid spending memory/time on huge pictures.
    scale = min(1.0, 480 / max(height, width))
    if scale < 1:
        src = cv2.resize(src, (max(1, round(width * scale)), max(1, round(height * scale))), interpolation=cv2.INTER_AREA)
    pixels = src.reshape(-1, 3)
    rng = np.random.default_rng(seed)
    if len(pixels) > 16000:
        pixels = pixels[rng.choice(len(pixels), 16000, replace=False)]
    unique = np.unique(pixels, axis=0)
    k = min(count, len(unique))
    cv2.setRNGSeed(seed)
    _, labels, centers = cv2.kmeans(
        pixels.astype(np.float32).reshape(-1, 1, 3), k, None,
        (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 35, .25),
        8, cv2.KMEANS_PP_CENTERS,
    )
    sizes = np.bincount(labels.ravel(), minlength=k)
    order = np.argsort(-sizes, kind="stable")
    colors = [tuple(map(int, np.clip(np.rint(centers[i]), 0, 255))) for i in order]
    shares = [round(100 * int(sizes[i]) / len(pixels), 1) for i in order]
    # A natural photo may have fewer than five distinct colors; don't fabricate new hues.
    colors_and_shares = [{"rgb": c, "hex": rgb_to_hex(c), "share": share} for c, share in zip(colors, shares)]
    brightness = float(np.mean(cv2.cvtColor(src, cv2.COLOR_RGB2GRAY)))
    if brightness < 85:
        brightness_label = "어두운 사진"
    elif brightness > 175:
        brightness_label = "밝은 사진"
    else:
        brightness_label = "중간 밝기"
    return {"colors": colors_and_shares, "brightness": round(brightness, 1), "brightness_label": brightness_label, "dimensions": (width, height)}


def recommend_roles(result: dict) -> dict:
    """Simple explainable heuristic; not an aesthetic AI evaluation.

    Choose lighter swatch as background; use highest-contrast extracted swatch
    when practical, otherwise use accessible near-black/white text.
    """
    colors = [x["rgb"] for x in result["colors"]]
    bg = max(colors, key=relative_luminance)
    extracted_text = max(colors, key=lambda c: contrast_ratio(bg, c))
    text = extracted_text if contrast_ratio(bg, extracted_text) >= 4.5 else best_text_color(bg)
    candidates = [c for c in colors if c != bg and c != text]
    accent = max(candidates, key=lambda c: (abs(relative_luminance(c) - relative_luminance(bg)), max(c) - min(c))) if candidates else colors[0]
    return {"background": bg, "title": text, "accent": accent,
            "title_contrast": round(contrast_ratio(bg, text), 2),
            "accent_text": best_text_color(accent)}


def make_preview(result: dict, roles: dict) -> Image.Image:
    """Create a presentation cover mockup using a restrained, photo-inspired palette.

    Use an accessible neutral canvas and reserve saturated extracted colors for
    accents. This is an illustrative color application, not a slide deck export.
    """
    bg, title, accent = (roles[k] for k in ("background", "title", "accent"))
    def blend(a, b, amount):
        return tuple(round(x * (1 - amount) + y * amount) for x, y in zip(a, b))

    def font(size, bold=False):
        candidates = (
            ["/System/Library/Fonts/Supplemental/Arial Bold.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
             "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]
            if bold else
            ["/System/Library/Fonts/Supplemental/Arial.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
             "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
        )
        for path in candidates:
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
        return ImageFont.load_default()

    neutral = blend(bg, (255, 255, 255), 0.89)
    # A slightly stronger shade grounds the right-hand decorative area.
    panel = blend(title, (15, 20, 28), 0.26)
    # Ensure pale text is readable on the colored panel.
    if contrast_ratio(panel, (255, 255, 255)) < 4.5:
        panel = blend(panel, (10, 15, 22), 0.58)
    ink = (31, 37, 43) if contrast_ratio(neutral, (31, 37, 43)) >= 4.5 else (0, 0, 0)
    secondary = blend(ink, neutral, 0.31)

    im = Image.new("RGB", (1200, 675), neutral)
    d = ImageDraw.Draw(im)

    # Editorial split-cover composition: typography first, photo colors second.
    d.rectangle((745, 0, 1200, 675), fill=panel)
    d.rectangle((75, 93, 113, 99), fill=accent)
    d.text((126, 78), "IMAGE TO PALETTE", font=font(19, True), fill=secondary)
    d.text((75, 189), "A better palette", font=font(58, True), fill=ink)
    d.text((75, 270), "starts with a photo.", font=font(50, True), fill=ink)
    d.text((77, 384), "Create a cohesive visual style", font=font(24), fill=secondary)
    d.text((77, 420), "for your next presentation.", font=font(24), fill=secondary)
    d.rounded_rectangle((75, 529, 282, 583), radius=15, fill=accent)
    action_ink = best_text_color(accent)
    d.text((99, 544), "COLOR CONCEPT", font=font(19, True), fill=action_ink)
    d.text((76, 620), "01  /  DESIGN SYSTEM", font=font(16, True), fill=secondary)

    # Right panel: stacked color cards and swatches give a clear visual hierarchy.
    colors = [entry["rgb"] for entry in result["colors"]]
    if not colors:
        colors = [bg, title, accent]
    d.rounded_rectangle((806, 104, 1137, 451), radius=27, fill=neutral)
    d.rounded_rectangle((827, 125, 1116, 358), radius=17, fill=colors[0])
    d.rounded_rectangle((855, 273, 1030, 402), radius=16, fill=accent)
    d.rounded_rectangle((985, 323, 1090, 424), radius=16, fill=colors[-1])
    d.text((808, 494), "PHOTO-INSPIRED COLORS", font=font(18, True), fill=(255, 255, 255))
    chip_colors = [x["rgb"] for x in result["colors"]]
    for i, c in enumerate(chip_colors[:5]):
        x = 808 + i * 65
        d.rounded_rectangle((x, 537, x + 53, 590), radius=13, fill=c)
    d.text((808, 614), "FIVE COLORS  ·  ONE DIRECTION", font=font(15), fill=(235, 237, 240))
    return im


def make_palette_card(image: Image.Image, result: dict) -> Image.Image:
    original = image.convert("RGB")
    thumb = original.copy()
    thumb.thumbnail((850, 460))
    output = Image.new("RGB", (900, 690), "#FFFFFF")
    output.paste(thumb, ((900 - thumb.width) // 2, (475 - thumb.height) // 2))
    d = ImageDraw.Draw(output)
    colors = result["colors"]
    n = len(colors)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    except OSError:
        f = ImageFont.load_default()
    for i, swatch in enumerate(colors):
        left = int(i * 900 / n)
        right = int((i + 1) * 900 / n)
        d.rectangle((left, 485, right, 620), fill=swatch["rgb"])
        d.text((left + 12, 635), swatch["hex"], fill="#20242A", font=f)
    return output
