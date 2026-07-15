"""
Emphasis text — on-screen visual anchor overlay at top of frame.

Renders 1-2 line emphasis text with background box. Supports presets
for quick styling and full customization via per-field overrides.

Auto-split: if "text" is too wide for one line, it auto-splits at a
word boundary into two lines. LLM just writes the text, pipeline handles layout.

Presets:
  "colourful"      — colored bg boxes (line 1: red, line 2: cyan) — best for scene 1/thumbnails
  "minimal"        — black bg (100% opacity) + white text + rounded corners
  "black-and-white" — no bg box, white text with black stroke only

Controlled per-scene via emphasis_text field in scene plan:
  "emphasis_text": {
      "text": "NEPTUNE MEIN DIAMONDS 💎 KI BARISH 🌧️",  # auto-splits if too long
      "preset": "colourful"
  }
"""

import re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import ImageClip, vfx

from config import (
    EMPHASIS_FONT, EMPHASIS_FONT_SIZE, EMPHASIS_STROKE_WIDTH,
    EMPHASIS_STROKE_COLOR, EMPHASIS_TEXT_COLOR,
    EMPHASIS_Y1, EMPHASIS_Y2,
    EMPHASIS_BG_COLOR, EMPHASIS_BG_OPACITY,
    EMPHASIS_BG_CORNER_RADIUS, EMPHASIS_BG_PADDING_X, EMPHASIS_BG_PADDING_Y,
)

# === PRESETS ===
# Each preset defines per-line overrides. Missing keys fall back to config defaults.
PRESETS = {
    "colourful": {
        "line_1": {
            "text_color": "#ffffff",
            "bg_box": True,
            "bg_color": "#ff0000",
            "bg_opacity": 184,       # 72%
            "bg_corner_radius": 19,
        },
        "line_2": {
            "text_color": "#ffffff",
            "bg_box": True,
            "bg_color": "#00eeff",
            "bg_opacity": 184,
            "bg_corner_radius": 18,
        },
    },
    "minimal": {
        "line_1": {
            "text_color": "#ffffff",
            "bg_box": True,
            "bg_color": "#000000",
            "bg_opacity": 255,
            "bg_corner_radius": 30,
        },
        "line_2": {
            "text_color": "#ffffff",
            "bg_box": True,
            "bg_color": "#000000",
            "bg_opacity": 255,
            "bg_corner_radius": 30,
        },
    },
    "black-and-white": {
        "line_1": {
            "text_color": "#ffffff",
            "bg_box": False,
        },
        "line_2": {
            "text_color": "#ffffff",
            "bg_box": False,
        },
    },
}


def _strip_emoji(text):
    """Remove emoji characters — PIL can't render them (no font fallback)."""
    emoji_pattern = re.compile(
        "[\U0001F300-\U0001FAFF"   # Misc symbols, emoticons, dingbats, etc.
        "\U00002702-\U000027B0"    # Dingbats
        "\U0000FE00-\U0000FE0F"    # Variation selectors
        "\U0000200D"               # Zero-width joiner
        "]+", flags=re.UNICODE
    )
    cleaned = emoji_pattern.sub("", text)
    # Clean up double spaces left by emoji removal
    return " ".join(cleaned.split())


def _hex_to_rgb(hex_str):
    """Convert '#RRGGBB' to (R, G, B) tuple."""
    h = hex_str.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def _load_font(font_path, size):
    """Load font, fallback to Arial Black then default."""
    for path in [font_path, EMPHASIS_FONT, "C:/Windows/Fonts/impact.ttf"]:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def _measure_text_width(text, font):
    """Measure text width in pixels."""
    dummy = Image.new("RGBA", (1, 1))
    draw = ImageDraw.Draw(dummy)
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def _auto_split_text(text, font, max_width):
    """Split text into two lines at a word boundary if it exceeds max_width.

    Returns (line_1, line_2). line_2 is "" if no split needed.
    """
    text_w = _measure_text_width(text, font)
    if text_w <= max_width:
        return text, ""

    # Split at the word boundary closest to the midpoint
    words = text.split()
    if len(words) <= 1:
        return text, ""  # Can't split a single word

    best_split = len(words) // 2
    best_diff = float('inf')

    for i in range(1, len(words)):
        line_1 = " ".join(words[:i])
        line_2 = " ".join(words[i:])
        w1 = _measure_text_width(line_1, font)
        w2 = _measure_text_width(line_2, font)
        # Prefer balanced lines, but also penalize overflow
        diff = abs(w1 - w2)
        if max(w1, w2) > max_width:
            diff += 10000  # Heavy penalty for overflow
        if diff < best_diff:
            best_diff = diff
            best_split = i

    return " ".join(words[:best_split]), " ".join(words[best_split:])


def _render_emphasis_line(text, font, text_color_hex, stroke_width, stroke_color_hex,
                          bg_box, bg_color_hex, bg_opacity, bg_corner_radius,
                          padding_x, padding_y, y_position, vid_w, vid_h):
    """Render a single emphasis line onto a full-frame RGBA canvas.

    Returns PIL RGBA Image or None if text is empty.
    """
    if not text or not text.strip():
        return None

    # Strip emoji — PIL can't render them
    text = _strip_emoji(text)
    if not text.strip():
        return None

    text_color = _hex_to_rgb(text_color_hex)
    stroke_color = _hex_to_rgb(stroke_color_hex)

    # Measure text width from tight glyph bbox (accurate horizontal sizing).
    # For height, use font line metrics (ascent+descent) to match CSS box model —
    # CSS padding is relative to line-height, not tight glyph bbox. PIL's tight
    # bbox is ~40px shorter than CSS line-height for Arial Black 59px, causing
    # boxes to be too thin and gaps too large vs the HTML tweaker.
    dummy = Image.new("RGBA", (1, 1))
    draw = ImageDraw.Draw(dummy)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    ascent, descent = font.getmetrics()
    line_h = ascent + descent  # CSS-equivalent line height

    # Full-frame canvas
    canvas = Image.new("RGBA", (vid_w, vid_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    if bg_box:
        # Background rounded rect — use line_h for height (matches CSS)
        bg_rgb = _hex_to_rgb(bg_color_hex)
        box_w = text_w + padding_x * 2
        box_h = line_h + padding_y * 2
        box_x = (vid_w - box_w) // 2
        box_y = y_position

        draw.rounded_rectangle(
            [box_x, box_y, box_x + box_w, box_y + box_h],
            radius=bg_corner_radius,
            fill=(*bg_rgb, bg_opacity),
        )

        # Text vertically centered in box using line metrics
        tx = box_x + padding_x - bbox[0]
        ty = box_y + padding_y
    else:
        # No bg box — text centered at y_position
        tx = (vid_w - text_w) // 2 - bbox[0]
        ty = y_position - bbox[1]

    # Stroke outline
    if stroke_width > 0:
        draw.text(
            (tx, ty), text, font=font,
            fill=(*text_color, 255),
            stroke_width=stroke_width,
            stroke_fill=(*stroke_color, 255),
        )
    else:
        draw.text((tx, ty), text, font=font, fill=(*text_color, 255))

    return canvas


def create_emphasis_clip(emphasis_config, duration, vid_w, vid_h):
    """Create an emphasis text overlay clip from scene config.

    Supports:
      - Single text with auto-split: {"text": "LONG TEXT HERE"}
      - Explicit two lines: {"text_1": "LINE ONE", "text_2": "LINE TWO"}
      - Presets: {"preset": "colourful"} or {"preset": "minimal"}
      - Per-field overrides on top of preset defaults

    Auto-split: if "text" exceeds frame width, it splits at a word boundary
    into two lines automatically. LLM doesn't need to worry about layout.

    Args:
        emphasis_config: dict with text/text_1/text_2, preset, style overrides
        duration: clip duration in seconds
        vid_w, vid_h: video dimensions

    Returns:
        MoviePy clip or None on error/empty text.
    """
    if not emphasis_config:
        return None

    # Font (load early — needed for auto-split measurement)
    font_size = emphasis_config.get("font_size", EMPHASIS_FONT_SIZE)
    font_path = emphasis_config.get("font", EMPHASIS_FONT)
    font = _load_font(font_path, font_size)

    # Resolve text lines (strip emoji — PIL can't render them)
    text_1 = _strip_emoji(emphasis_config.get("text_1", ""))
    text_2 = _strip_emoji(emphasis_config.get("text_2", ""))

    # If explicit text_1/text_2 not set, use "text" with auto-split
    if not text_1 and not text_2:
        raw_text = _strip_emoji(emphasis_config.get("text", ""))
        if not raw_text:
            return None
        # Max width = frame width minus padding for bg box
        max_line_width = vid_w - (EMPHASIS_BG_PADDING_X * 4)
        text_1, text_2 = _auto_split_text(raw_text, font, max_line_width)

    if not text_1 and not text_2:
        return None

    # Resolve preset
    preset_name = emphasis_config.get("preset", "minimal")
    preset = PRESETS.get(preset_name, PRESETS["minimal"])

    # Build per-line configs by merging: config defaults -> preset -> explicit overrides
    def _line_config(line_key):
        """Get merged config for a line (line_1 or line_2)."""
        p = preset.get(line_key, preset.get("line_1", {}))
        return {
            "text_color": emphasis_config.get("text_color", p.get("text_color", EMPHASIS_TEXT_COLOR)),
            "bg_box": emphasis_config.get("bg_box", p.get("bg_box", True)),
            "bg_color": emphasis_config.get("bg_color", p.get("bg_color", EMPHASIS_BG_COLOR)),
            "bg_opacity": emphasis_config.get("bg_opacity", p.get("bg_opacity", EMPHASIS_BG_OPACITY)),
            "bg_corner_radius": emphasis_config.get("bg_corner_radius", p.get("bg_corner_radius", EMPHASIS_BG_CORNER_RADIUS)),
            "padding_x": emphasis_config.get("padding_x", p.get("padding_x", EMPHASIS_BG_PADDING_X)),
            "padding_y": emphasis_config.get("padding_y", p.get("padding_y", EMPHASIS_BG_PADDING_Y)),
            "stroke_width": emphasis_config.get("stroke_width", p.get("stroke_width", EMPHASIS_STROKE_WIDTH)),
            "stroke_color": emphasis_config.get("stroke_color", p.get("stroke_color", EMPHASIS_STROKE_COLOR)),
        }

    # Render lines onto separate canvases, then composite
    layers = []

    if text_1:
        cfg1 = _line_config("line_1")
        y1 = emphasis_config.get("y_position_1", EMPHASIS_Y1)
        img1 = _render_emphasis_line(
            text_1, font, cfg1["text_color"], cfg1["stroke_width"], cfg1["stroke_color"],
            cfg1["bg_box"], cfg1["bg_color"], cfg1["bg_opacity"], cfg1["bg_corner_radius"],
            cfg1["padding_x"], cfg1["padding_y"], y1, vid_w, vid_h,
        )
        if img1:
            layers.append(img1)

    if text_2:
        cfg2 = _line_config("line_2")
        y2 = emphasis_config.get("y_position_2", EMPHASIS_Y2)
        img2 = _render_emphasis_line(
            text_2, font, cfg2["text_color"], cfg2["stroke_width"], cfg2["stroke_color"],
            cfg2["bg_box"], cfg2["bg_color"], cfg2["bg_opacity"], cfg2["bg_corner_radius"],
            cfg2["padding_x"], cfg2["padding_y"], y2, vid_w, vid_h,
        )
        if img2:
            layers.append(img2)

    if not layers:
        return None

    # Composite all layers
    combined = layers[0]
    for layer in layers[1:]:
        combined = Image.alpha_composite(combined, layer)

    # Convert to MoviePy clip
    arr = np.array(combined)
    clip = ImageClip(arr, transparent=True).with_duration(duration)

    # Animation
    animation = emphasis_config.get("animation", "fade")
    if animation == "fade":
        clip = clip.with_effects([vfx.FadeIn(0.4)])

    return clip
