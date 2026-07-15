"""
Caption rendering — static, dynamic, and karaoke phrase-synced captions.

Styles:
  "static"  — full narration text overlay for entire scene (landscape default)
  "dynamic" — phrase-synced pop-ups, white text (legacy)
  "karaoke" — word tracking with accent color highlight (shorts default)
"""

import numpy as np
from PIL import ImageFont, ImageDraw, Image as PILImage
from moviepy import ImageClip

from config import (
    CAPTION_FONT_PRIMARY, CAPTION_FONT_FALLBACK,
    CAPTION_COLOR, CAPTION_STROKE_COLOR, CAPTION_STROKE_WIDTH,
    CAPTION_PADDING, CAPTION_POSITION,
    DYNAMIC_CAPTION_FONT_SCALE, DYNAMIC_CAPTION_CHUNK_SIZE,
    CAPTION_PRE_ROLL, CAPTION_PAUSE_THRESHOLD,
    KARAOKE_FONT, KARAOKE_FONT_SIZE, KARAOKE_Y_POSITION,
    KARAOKE_NORMAL_COLOR, KARAOKE_HIGHLIGHT_COLOR,
    KARAOKE_STROKE_WIDTH, KARAOKE_STROKE_COLOR, KARAOKE_CHUNK_SIZE,
)


# =============================================================================
# SHARED HELPERS
# =============================================================================
def _load_caption_font(size: int):
    """Load a font that supports Hindi (Devanagari). Falls back gracefully."""
    for font_name in [CAPTION_FONT_PRIMARY, CAPTION_FONT_FALLBACK]:
        try:
            return ImageFont.truetype(font_name, size)
        except (OSError, IOError):
            continue
    print("      [Caption] WARNING: No Hindi font found, using default")
    return ImageFont.load_default()


def _load_karaoke_font(size: int):
    """Load karaoke font (Arial Black). Falls back to caption font."""
    try:
        return ImageFont.truetype(KARAOKE_FONT, size)
    except (OSError, IOError):
        return _load_caption_font(size)


def _wrap_text(text: str, font, max_width: int) -> list:
    """Word-wrap text to fit within max_width pixels."""
    dummy = PILImage.new('RGB', (1, 1))
    draw = ImageDraw.Draw(dummy)

    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = f"{current_line} {word}".strip()
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines if lines else [text]


def _render_text_image(text: str, target_w: int, target_h: int,
                       font_size: int, position: str = "center"):
    """Render text onto a transparent RGBA image with stroke outline.

    Returns:
        (rgb, alpha) arrays, or None on error
    """
    try:
        font = _load_caption_font(font_size)
        text_area_w = target_w - (CAPTION_PADDING * 2)
        lines = _wrap_text(text, font, text_area_w)

        # Measure total text block height
        dummy = PILImage.new('RGB', (1, 1))
        draw = ImageDraw.Draw(dummy)
        line_heights = []
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            line_heights.append(bbox[3] - bbox[1])
        line_spacing = int(font_size * 0.3)
        total_text_h = sum(line_heights) + line_spacing * (len(lines) - 1)

        # Create transparent image
        img = PILImage.new('RGBA', (target_w, target_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Vertical position
        if position == "bottom":
            start_y = target_h - total_text_h - CAPTION_PADDING * 3
        else:  # center
            start_y = (target_h - total_text_h) // 2

        # Draw each line centered with stroke
        y = start_y
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font)
            line_w = bbox[2] - bbox[0]
            x = (target_w - line_w) // 2

            # Black outline (stroke)
            sw = CAPTION_STROKE_WIDTH
            for dx in range(-sw, sw + 1):
                for dy in range(-sw, sw + 1):
                    if dx == 0 and dy == 0:
                        continue
                    draw.text((x + dx, y + dy), line, font=font,
                              fill=(*CAPTION_STROKE_COLOR, 255))

            # White text on top
            draw.text((x, y), line, font=font, fill=(*CAPTION_COLOR, 255))
            y += line_heights[i] + line_spacing

        # Convert to MoviePy clip with transparency
        rgba = np.array(img)
        rgb = rgba[:, :, :3]
        alpha = rgba[:, :, 3].astype(float) / 255.0

        return rgb, alpha

    except Exception as e:
        print(f"      [Caption] Error rendering text: {e}")
        return None


# =============================================================================
# STATIC CAPTIONS — full narration text overlay for entire scene
# =============================================================================
def create_caption_clip(text: str, target_w: int, target_h: int, duration: float):
    """Create a transparent caption overlay clip with full narration text."""
    font_size = max(int(target_w * 0.059), 40)
    result = _render_text_image(text, target_w, target_h, font_size, CAPTION_POSITION)
    if result is None:
        return None

    rgb, alpha = result
    caption_clip = ImageClip(rgb).with_duration(duration)
    mask_clip = ImageClip(alpha, is_mask=True).with_duration(duration)
    return caption_clip.with_mask(mask_clip)


# =============================================================================
# CHUNKING — shared by dynamic and karaoke
# =============================================================================
def chunk_words(word_timings: list, chunk_size: int = DYNAMIC_CAPTION_CHUNK_SIZE,
                pause_threshold: float = CAPTION_PAUSE_THRESHOLD) -> list:
    """Group word timings into display phrases, respecting natural speech breaks.

    Splits on punctuation and speech pauses, then caps at chunk_size words.

    Args:
        word_timings: List of (start_sec, end_sec, word_text)
        chunk_size: Maximum words per phrase
        pause_threshold: Seconds of silence between words that forces a break

    Returns:
        List of (start_sec, end_sec, phrase_text)
    """
    if not word_timings:
        return []

    BREAK_CHARS = set('!?\u0964,;:')  # \u0964 = Hindi danda

    # Find natural break points
    break_after = set()
    for i, (start, end, text) in enumerate(word_timings):
        if text and text[-1] in BREAK_CHARS:
            break_after.add(i)
        if i < len(word_timings) - 1:
            next_start = word_timings[i + 1][0]
            gap = next_start - end
            if gap > pause_threshold:
                break_after.add(i)

    # Build phrases
    phrases = []
    current_group = []

    for i, word in enumerate(word_timings):
        current_group.append(word)

        should_break = (
            i in break_after or
            len(current_group) >= chunk_size or
            i == len(word_timings) - 1
        )

        if should_break and current_group:
            text = " ".join(w[2] for w in current_group)
            start = current_group[0][0]
            end = current_group[-1][1]
            phrases.append((start, end, text))
            current_group = []

    return phrases


# =============================================================================
# DYNAMIC CAPTIONS — phrase-synced pop-ups (legacy, all white)
# =============================================================================
def create_phrase_clip(text: str, target_w: int, target_h: int, duration: float):
    """Create a single phrase caption clip for dynamic captions (bigger font)."""
    font_size = max(int(target_w * DYNAMIC_CAPTION_FONT_SCALE), 50)
    result = _render_text_image(text, target_w, target_h, font_size, "center")
    if result is None:
        return None

    rgb, alpha = result
    clip = ImageClip(rgb).with_duration(duration)
    mask = ImageClip(alpha, is_mask=True).with_duration(duration)
    return clip.with_mask(mask)


def create_dynamic_captions(word_timings: list, target_w: int, target_h: int,
                            chunk_size: int = DYNAMIC_CAPTION_CHUNK_SIZE) -> list:
    """Create timed phrase caption clips from word timings.

    Returns:
        List of ImageClips with .start set, ready for CompositeVideoClip
    """
    if not word_timings:
        return []

    phrases = chunk_words(word_timings, chunk_size)

    # Calculate display start times (with pre-roll)
    display_starts = [max(0, start - CAPTION_PRE_ROLL) for start, end, text in phrases]

    clips = []
    for i, (start, end, text) in enumerate(phrases):
        display_start = display_starts[i]

        # End this phrase when the next one begins — prevents overlap/ghosting
        if i < len(phrases) - 1:
            display_end = display_starts[i + 1]
        else:
            display_end = end

        duration = display_end - display_start
        if duration <= 0.05:
            continue

        clip = create_phrase_clip(text, target_w, target_h, duration)
        if clip is not None:
            clip = clip.with_start(display_start)
            clips.append(clip)

    return clips


# =============================================================================
# KARAOKE CAPTIONS — word tracking with accent color highlight
# =============================================================================
def _render_karaoke_frame(words, highlight_idx, target_w, target_h,
                          font, font_size, y_position,
                          normal_color, highlight_color,
                          stroke_width, stroke_color):
    """Render a phrase with one word highlighted in accent color.

    Words are drawn individually so each can have its own color.
    Position is at y_position (absolute px from top), centered horizontally.

    Returns:
        (rgb, alpha) numpy arrays
    """
    text_area_w = target_w - (CAPTION_PADDING * 2)
    full_text = " ".join(words)
    lines = _wrap_text(full_text, font, text_area_w)

    # Measure line heights
    dummy = PILImage.new('RGB', (1, 1))
    draw = ImageDraw.Draw(dummy)
    line_heights = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_heights.append(bbox[3] - bbox[1])
    line_spacing = int(font_size * 0.3)
    total_h = sum(line_heights) + line_spacing * (len(lines) - 1)

    # Canvas
    img = PILImage.new('RGBA', (target_w, target_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Start y at the configured position
    y = y_position

    word_idx = 0
    for li, line in enumerate(lines):
        line_words = line.split()
        # Measure full line width for centering
        bbox = draw.textbbox((0, 0), line, font=font)
        line_w = bbox[2] - bbox[0]
        x = (target_w - line_w) // 2

        for w in line_words:
            is_highlight = (word_idx == highlight_idx)
            color = highlight_color if is_highlight else normal_color

            # Draw with PIL stroke (much faster than manual offset loop)
            draw.text(
                (x, y), w, font=font,
                fill=(*color, 255),
                stroke_width=stroke_width,
                stroke_fill=(*stroke_color, 255),
            )

            # Advance x by word width + space width
            w_bbox = draw.textbbox((0, 0), w, font=font)
            space_bbox = draw.textbbox((0, 0), " ", font=font)
            x += (w_bbox[2] - w_bbox[0]) + (space_bbox[2] - space_bbox[0])
            word_idx += 1

        y += line_heights[li] + line_spacing

    rgba = np.array(img)
    return rgba[:, :, :3], rgba[:, :, 3].astype(float) / 255.0


def create_karaoke_captions(word_timings: list, target_w: int, target_h: int,
                            highlight_color: tuple = None,
                            chunk_size: int = KARAOKE_CHUNK_SIZE) -> list:
    """Create karaoke-style captions with word tracking.

    Each word lights up in the accent color as TTS reads it.

    Args:
        word_timings: List of (start_sec, end_sec, word_text)
        target_w, target_h: Video dimensions
        highlight_color: (R, G, B) accent color, default yellow
        chunk_size: Max words per phrase

    Returns:
        List of ImageClips with .start set
    """
    if not word_timings:
        return []

    if highlight_color is None:
        highlight_color = KARAOKE_HIGHLIGHT_COLOR

    font = _load_karaoke_font(KARAOKE_FONT_SIZE)
    phrases = chunk_words(word_timings, chunk_size)

    # Map phrases back to individual word timings
    phrase_word_map = []
    wt_idx = 0
    for start, end, text in phrases:
        phrase_words = text.split()
        phrase_wts = []
        for _ in phrase_words:
            if wt_idx < len(word_timings):
                phrase_wts.append(word_timings[wt_idx])
                wt_idx += 1
        phrase_word_map.append((phrase_words, phrase_wts, start, end))

    display_starts = [max(0, s - CAPTION_PRE_ROLL) for _, _, s, _ in phrase_word_map]

    clips = []
    for pi, (words, wts, p_start, p_end) in enumerate(phrase_word_map):
        phrase_end = display_starts[pi + 1] if pi < len(phrase_word_map) - 1 else p_end
        if not words:
            continue

        for wi in range(len(words)):
            # Word start time
            if wi < len(wts):
                w_start = max(0, wts[wi][0] - CAPTION_PRE_ROLL)
            else:
                w_start = display_starts[pi]

            # Word end time = next word start (or phrase end)
            if wi + 1 < len(wts):
                w_end = max(0, wts[wi + 1][0] - CAPTION_PRE_ROLL)
            else:
                w_end = phrase_end

            dur = w_end - w_start
            if dur <= 0.02:
                continue

            rgb, alpha = _render_karaoke_frame(
                words, wi, target_w, target_h,
                font, KARAOKE_FONT_SIZE, KARAOKE_Y_POSITION,
                KARAOKE_NORMAL_COLOR, highlight_color,
                KARAOKE_STROKE_WIDTH, KARAOKE_STROKE_COLOR,
            )

            clip = ImageClip(rgb).with_duration(dur)
            mask = ImageClip(alpha, is_mask=True).with_duration(dur)
            clips.append(clip.with_mask(mask).with_start(w_start))

    return clips


# =============================================================================
# HORMOZI CAPTIONS — key word highlighted per chunk (fixed, no tracking)
# =============================================================================

# Hindi stop words — never highlight these
_STOP_WORDS = {
    'का', 'की', 'के', 'है', 'में', 'पर', 'से', 'को', 'ने', 'और',
    'एक', 'यह', 'वो', 'तो', 'भी', 'कि', 'जो', 'हैं', 'ये', 'इस',
    'उस', 'होती', 'होता', 'होते', 'कर', 'हो', 'या', 'जा', 'बन',
    'पे', 'तक', 'इतना', 'इतने', 'इतनी', 'जैसे', 'जैसा',
}


def _find_key_word_index(words):
    """Find the most important word in a chunk for hormozi highlighting.

    Priority: numbers > English words > long Hindi words.
    Returns index of key word, or -1 if no good candidate.
    """
    best_idx, best_score = -1, -1
    for i, word in enumerate(words):
        clean = word.strip('!?,।;:')
        if not clean or clean.lower() in _STOP_WORDS:
            continue
        score = 0
        if any(c.isdigit() for c in clean):
            score = 100 + len(clean)
        elif any(c.isascii() and c.isalpha() for c in clean):
            score = 50 + len(clean)
        elif len(clean) >= 4:
            score = len(clean)
        if score > best_score:
            best_score = score
            best_idx = i
    return best_idx


def create_hormozi_captions(word_timings: list, target_w: int, target_h: int,
                            highlight_color: tuple = None,
                            chunk_size: int = KARAOKE_CHUNK_SIZE) -> list:
    """Create Hormozi-style captions with key word highlight per chunk.

    Unlike karaoke, the highlight does NOT move — it stays on the most
    important word (noun/number/English word) for the entire chunk duration.

    Args:
        word_timings: List of (start_sec, end_sec, word_text)
        target_w, target_h: Video dimensions
        highlight_color: (R, G, B) accent color, default yellow
        chunk_size: Max words per phrase

    Returns:
        List of ImageClips with .start set
    """
    if not word_timings:
        return []

    if highlight_color is None:
        highlight_color = KARAOKE_HIGHLIGHT_COLOR

    font = _load_karaoke_font(KARAOKE_FONT_SIZE)
    phrases = chunk_words(word_timings, chunk_size)
    display_starts = [max(0, s - CAPTION_PRE_ROLL) for s, e, t in phrases]

    clips = []
    for i, (start, end, text) in enumerate(phrases):
        ds = display_starts[i]
        de = display_starts[i + 1] if i < len(phrases) - 1 else end
        dur = de - ds
        if dur <= 0.05:
            continue

        words = text.split()
        key_idx = _find_key_word_index(words)

        rgb, alpha = _render_karaoke_frame(
            words, key_idx, target_w, target_h,
            font, KARAOKE_FONT_SIZE, KARAOKE_Y_POSITION,
            KARAOKE_NORMAL_COLOR, highlight_color,
            KARAOKE_STROKE_WIDTH, KARAOKE_STROKE_COLOR,
        )

        clip = ImageClip(rgb).with_duration(dur)
        mask = ImageClip(alpha, is_mask=True).with_duration(dur)
        clips.append(clip.with_mask(mask).with_start(ds))

    return clips
