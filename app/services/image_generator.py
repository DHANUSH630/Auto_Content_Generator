"""
Auto Content Generator — Image Generator
Creates Instagram-style post images using Pillow.
"""
import os
import random
import textwrap
from pathlib import Path
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from app.config import (
    IMAGE_WIDTH, IMAGE_HEIGHT, IMAGES_DIR, FONTS_DIR,
    GRADIENT_PRESETS, IMAGE_QUALITY
)


# ── Font Loading ───────────────────────────────────────

def _load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    """Load a font from the assets/fonts directory, with fallback."""
    font_path = FONTS_DIR / name
    if font_path.exists():
        return ImageFont.truetype(str(font_path), size)

    # Try system fonts
    system_fonts = [
        "arial.ttf", "Arial.ttf",
        "segoeui.ttf",
        "calibri.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ]
    for sf in system_fonts:
        try:
            return ImageFont.truetype(sf, size)
        except (IOError, OSError):
            continue

    return ImageFont.load_default()


def _get_quote_font(size: int = 58) -> ImageFont.FreeTypeFont:
    """Get the primary quote/heading font."""
    for name in ["PlayfairDisplay-Bold.ttf", "Playfair-Bold.ttf"]:
        font = _load_font(name, size)
        if font:
            return font
    return _load_font("arial.ttf", size)


def _get_body_font(size: int = 36) -> ImageFont.FreeTypeFont:
    """Get the body/caption font."""
    for name in ["Poppins-Regular.ttf", "Poppins-Medium.ttf"]:
        font = _load_font(name, size)
        if font:
            return font
    return _load_font("arial.ttf", size)


def _get_brand_font(size: int = 28) -> ImageFont.FreeTypeFont:
    """Get the branding font."""
    for name in ["Poppins-Bold.ttf", "Poppins-SemiBold.ttf"]:
        font = _load_font(name, size)
        if font:
            return font
    return _load_font("arial.ttf", size)


# ── Gradient Backgrounds ──────────────────────────────

def _create_gradient(width: int, height: int, color1: tuple, color2: tuple, direction: str = "vertical") -> Image.Image:
    """Create a smooth gradient background."""
    img = Image.new("RGB", (width, height))
    pixels = img.load()

    for y in range(height):
        for x in range(width):
            if direction == "vertical":
                ratio = y / height
            elif direction == "horizontal":
                ratio = x / width
            elif direction == "diagonal":
                ratio = (x + y) / (width + height)
            else:
                ratio = y / height

            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            pixels[x, y] = (r, g, b)

    return img


def _add_noise_texture(img: Image.Image, intensity: int = 15) -> Image.Image:
    """Add subtle noise texture for depth."""
    import struct
    noise = Image.new("RGB", img.size)
    pixels = noise.load()
    for y in range(img.height):
        for x in range(img.width):
            n = random.randint(-intensity, intensity)
            pixels[x, y] = (128 + n, 128 + n, 128 + n)

    from PIL import ImageChops
    return ImageChops.add(img, noise, scale=2, offset=0)


def _add_decorative_elements(draw: ImageDraw.Draw, width: int, height: int, color: tuple):
    """Add subtle decorative elements like lines and dots."""
    # Top decorative line
    line_y = int(height * 0.12)
    line_w = int(width * 0.15)
    center_x = width // 2
    draw.line(
        [(center_x - line_w, line_y), (center_x + line_w, line_y)],
        fill=(*color, 180), width=3
    )

    # Bottom decorative line
    line_y2 = int(height * 0.88)
    draw.line(
        [(center_x - line_w, line_y2), (center_x + line_w, line_y2)],
        fill=(*color, 180), width=3
    )

    # Corner dots
    dot_r = 4
    margin = 50
    for pos in [(margin, margin), (width - margin, margin),
                (margin, height - margin), (width - margin, height - margin)]:
        draw.ellipse(
            [pos[0] - dot_r, pos[1] - dot_r, pos[0] + dot_r, pos[1] + dot_r],
            fill=(*color, 120)
        )


# ── Text Rendering ────────────────────────────────────

def _wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list:
    """Wrap text to fit within max_width pixels."""
    words = text.split()
    lines = []
    current_line = ""

    # Create a temporary image for measurement
    temp_img = Image.new("RGB", (1, 1))
    temp_draw = ImageDraw.Draw(temp_img)

    for word in words:
        test_line = f"{current_line} {word}".strip()
        bbox = temp_draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines


def _draw_text_with_shadow(
    draw: ImageDraw.Draw,
    position: tuple,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple = (255, 255, 255),
    shadow_color: tuple = (0, 0, 0, 80),
    shadow_offset: int = 3,
):
    """Draw text with a subtle shadow for readability."""
    x, y = position
    # Shadow
    draw.text((x + shadow_offset, y + shadow_offset), text, font=font, fill=shadow_color)
    # Main text
    draw.text((x, y), text, font=font, fill=fill)


# ── Main Image Generation ─────────────────────────────

def create_post_image(
    text: str,
    gradient_name: str = None,
    layout: str = "centered",
    brand_text: str = "AutoContentGen",
    size: tuple = None,
    topic: str = "",
) -> str:
    """
    Create an Instagram-style post image.

    Args:
        text: The content text to render
        gradient_name: Name of gradient preset (random if None)
        layout: Layout style - 'centered', 'top', 'bottom'
        brand_text: Branding watermark text
        size: Tuple of (width, height), defaults to config values
        topic: Topic for filename

    Returns:
        str: Path to the saved image
    """
    width = size[0] if size else IMAGE_WIDTH
    height = size[1] if size else IMAGE_HEIGHT

    # ── Pick gradient ──
    if gradient_name and gradient_name in GRADIENT_PRESETS:
        colors = GRADIENT_PRESETS[gradient_name]
    else:
        gradient_name = random.choice(list(GRADIENT_PRESETS.keys()))
        colors = GRADIENT_PRESETS[gradient_name]

    direction = random.choice(["vertical", "diagonal"])
    img = _create_gradient(width, height, colors[0], colors[1], direction)

    # Add subtle texture
    img = _add_noise_texture(img, intensity=8)

    # Apply slight blur for smoothness
    img = img.filter(ImageFilter.GaussianBlur(radius=1))

    # ── Create RGBA overlay for transparency effects ──
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Add semi-transparent overlay for text readability
    padding = 60
    overlay_rect_alpha = 50
    draw.rectangle(
        [padding, padding, width - padding, height - padding],
        fill=(0, 0, 0, overlay_rect_alpha),
        outline=(255, 255, 255, 40),
        width=2,
    )

    # ── Decorative elements ──
    _add_decorative_elements(draw, width, height, (255, 255, 255))

    # ── Render text ──
    text_area_width = width - (padding * 2) - 80
    quote_font = _get_quote_font(size=54)
    lines = _wrap_text(text, quote_font, text_area_width)

    # Calculate total text height
    temp_img = Image.new("RGB", (1, 1))
    temp_draw = ImageDraw.Draw(temp_img)
    line_heights = []
    for line in lines:
        bbox = temp_draw.textbbox((0, 0), line, font=quote_font)
        line_heights.append(bbox[3] - bbox[1])

    line_spacing = 16
    total_text_height = sum(line_heights) + (len(lines) - 1) * line_spacing

    # Position based on layout
    if layout == "top":
        start_y = int(height * 0.2)
    elif layout == "bottom":
        start_y = int(height * 0.6) - total_text_height // 2
    else:  # centered
        start_y = (height - total_text_height) // 2

    # Draw each line centered
    current_y = start_y
    for i, line in enumerate(lines):
        bbox = temp_draw.textbbox((0, 0), line, font=quote_font)
        line_width = bbox[2] - bbox[0]
        x = (width - line_width) // 2
        _draw_text_with_shadow(draw, (x, current_y), line, quote_font)
        current_y += line_heights[i] + line_spacing

    # ── Quote marks (decorative) ──
    accent_font = _get_quote_font(size=120)
    quote_mark_color = (255, 255, 255, 60)
    draw.text((padding + 20, start_y - 90), "❝", font=accent_font, fill=quote_mark_color)

    # ── Branding strip ──
    if brand_text:
        brand_font = _get_brand_font(size=22)
        # Separator line
        sep_y = height - padding - 60
        draw.line(
            [(width // 2 - 60, sep_y), (width // 2 + 60, sep_y)],
            fill=(255, 255, 255, 100), width=1
        )
        # Brand text
        bbox = temp_draw.textbbox((0, 0), brand_text, font=brand_font)
        brand_w = bbox[2] - bbox[0]
        draw.text(
            ((width - brand_w) // 2, sep_y + 15),
            brand_text,
            font=brand_font,
            fill=(255, 255, 255, 160),
        )

    # ── Topic tag ──
    if topic:
        tag_font = _get_body_font(size=20)
        tag_text = f"#{topic.replace(' ', '').lower()}"
        draw.text(
            (padding + 30, height - padding - 30),
            tag_text,
            font=tag_font,
            fill=(255, 255, 255, 100),
        )

    # ── Composite ──
    img = img.convert("RGBA")
    img = Image.alpha_composite(img, overlay)
    img = img.convert("RGB")

    # ── Save ──
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = topic.replace(" ", "_").lower()[:30] if topic else "post"
    filename = f"{safe_topic}_{gradient_name}_{timestamp}.png"
    filepath = IMAGES_DIR / filename
    img.save(str(filepath), "PNG", quality=IMAGE_QUALITY)

    return str(filepath)


def get_available_gradients() -> list:
    """Return list of available gradient preset names."""
    return list(GRADIENT_PRESETS.keys())


def get_available_layouts() -> list:
    """Return available layout options."""
    return ["centered", "top", "bottom"]
