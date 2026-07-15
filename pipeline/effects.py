"""
Visual effects — blur fill for aspect ratio mismatches and Ken Burns zoom/pan.
"""

import random
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from moviepy import ImageClip, CompositeVideoClip, VideoClip

from config import BLUR_RADIUS, KEN_BURNS_SCALE, KEN_BURNS_OPTIONS


def fit_to_frame(clip, target_w: int, target_h: int, duration: float = None):
    """Fit any clip into target dimensions using blur fill.

    Shows the original centered at its natural size with a blurred,
    darkened background filling the frame. No cropping = no context loss.
    """
    cw, ch = clip.size
    target_aspect = target_w / target_h
    clip_aspect = cw / ch

    # Close enough — just resize to fill
    if abs(clip_aspect - target_aspect) < 0.05:
        result = clip.resized(width=target_w, height=target_h)
        if duration is not None:
            result = result.with_duration(duration)
        return result

    # --- Blur fill needed ---
    frame = clip.get_frame(0)
    bg_img = Image.fromarray(frame)

    # Scale to cover full target frame
    bg_scale = max(target_w / cw, target_h / ch)
    bg_size = (int(cw * bg_scale), int(ch * bg_scale))
    bg_img = bg_img.resize(bg_size, Image.LANCZOS)

    # Center crop to exact target size
    left = (bg_img.width - target_w) // 2
    top = (bg_img.height - target_h) // 2
    bg_img = bg_img.crop((left, top, left + target_w, top + target_h))

    # Heavy blur + darken
    bg_img = bg_img.filter(ImageFilter.GaussianBlur(radius=BLUR_RADIUS))
    bg_img = ImageEnhance.Brightness(bg_img).enhance(0.5)
    bg_clip = ImageClip(np.array(bg_img))

    # Scale foreground to fit within frame (preserving aspect ratio)
    fg_scale = min(target_w / cw, target_h / ch)
    fg = clip.resized(fg_scale)

    # Composite
    if duration is not None:
        bg_clip = bg_clip.with_duration(duration)
        fg = fg.with_duration(duration)

    return CompositeVideoClip(
        [bg_clip, fg.with_position("center")],
        size=(target_w, target_h)
    )


def apply_ken_burns(clip, effect_type: str, duration: float,
                    target_w: int, target_h: int):
    """Apply Ken Burns (zoom/pan) effect to an ImageClip.

    Oversizes the image by ~10%, then animates a crop window.
    Returns a clip at exactly target_w x target_h.
    """
    if effect_type == "random":
        effect_type = random.choice(KEN_BURNS_OPTIONS)
    if effect_type == "none":
        return fit_to_frame(clip, target_w, target_h, duration)

    orig_w, orig_h = clip.size
    scale_factor = 1 + KEN_BURNS_SCALE

    if effect_type in ("zoom_in", "zoom_out"):
        max_scale = 1.0 + KEN_BURNS_SCALE
        fit = max((target_h * max_scale) / orig_h,
                  (target_w * max_scale) / orig_w) * 1.01

        big = clip.resized(fit)
        base_frame = big.get_frame(0)
        bh, bw = base_frame.shape[:2]

        if bw < target_w or bh < target_h:
            return fit_to_frame(clip, target_w, target_h, duration)

        tw, th = target_w, target_h

        def _make_zoom_frame(t, zoom_in=True):
            progress = t / duration if duration > 0 else 0
            if not zoom_in:
                progress = 1.0 - progress
            view_w = int(bw - (bw - tw) * progress)
            view_h = int(bh - (bh - th) * progress)
            cx = (bw - view_w) // 2
            cy = (bh - view_h) // 2
            cropped = base_frame[cy:cy + view_h, cx:cx + view_w]
            pil_img = Image.fromarray(cropped)
            pil_img = pil_img.resize((tw, th), Image.LANCZOS)
            return np.array(pil_img)

        is_zoom_in = effect_type == "zoom_in"
        return VideoClip(lambda t: _make_zoom_frame(t, is_zoom_in), duration=duration)

    elif effect_type in ("pan_left", "pan_right"):
        fit = max((target_h * scale_factor) / orig_h,
                  (target_w * scale_factor) / orig_w)
        oversized = clip.resized(fit)
        ow, oh = int(oversized.size[0]), int(oversized.size[1])

        if ow < target_w or oh < target_h:
            return fit_to_frame(clip, target_w, target_h, duration)

        max_x_offset = max(ow - target_w, 1)
        max_y_offset = max(oh - target_h, 1)

        if effect_type == "pan_left":
            def position_func(t):
                progress = t / duration if duration > 0 else 0
                return (-int(max_x_offset * (1 - progress)), -(max_y_offset // 2))
        else:
            def position_func(t):
                progress = t / duration if duration > 0 else 0
                return (-int(max_x_offset * progress), -(max_y_offset // 2))

        return CompositeVideoClip(
            [oversized.with_duration(duration).with_position(position_func)],
            size=(target_w, target_h)
        )

    # Fallback
    return fit_to_frame(clip, target_w, target_h, duration)
