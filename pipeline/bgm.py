"""
Background music — mood matching, loading, looping, and audio ducking.
"""

import json
import os
import random
import numpy as np
from moviepy import AudioFileClip, AudioClip, concatenate_audioclips

from config import (
    BGM_DIR, BGM_CATALOG_PATH,
    DUCK_VOLUME, GAP_VOLUME, DUCK_RELEASE,
    SPEECH_THRESHOLD, DUCK_WINDOW,
    BGM_TARGET_RMS, BGM_COMP_THRESHOLD, BGM_COMP_RATIO,
    BGM_COMP_ATTACK, BGM_COMP_RELEASE
)


# =============================================================================
# AUDIO DUCKING — BGM volume reacts to narration
# =============================================================================
def _numpy_smooth(arr, window_size):
    """Simple moving average using numpy (no scipy dependency)."""
    if window_size <= 1:
        return arr
    kernel = np.ones(window_size) / window_size
    padded = np.pad(arr, window_size // 2, mode='edge')
    smoothed = np.convolve(padded, kernel, mode='same')
    return smoothed[:len(arr)]


def _normalize_rms_frames(bgm_frames):
    """Normalize frames to target RMS dB."""
    rms = np.sqrt(np.mean(bgm_frames**2))
    target = 10 ** (BGM_TARGET_RMS / 20)
    gain = target / (rms + 1e-9)
    return bgm_frames * gain


def _apply_compression_frames(bgm_frames):
    """Apply soft-knee compression to tame energetic peaks."""
    thresh = 10 ** (BGM_COMP_THRESHOLD / 20)
    fps = 44100
    aa = np.exp(-1.0 / (BGM_COMP_ATTACK * fps))
    ar = np.exp(-1.0 / (BGM_COMP_RELEASE * fps))

    # Support mono/stereo (axis=1 if stereo)
    if bgm_frames.ndim > 1 and bgm_frames.shape[1] > 1:
        rect = np.max(np.abs(bgm_frames), axis=1)
    else:
        rect = np.abs(bgm_frames)

    env = np.zeros_like(rect)
    curr = 0
    for i in range(len(rect)):
        if rect[i] > curr:
            curr = aa * curr + (1 - aa) * rect[i]
        else:
            curr = ar * curr + (1 - ar) * curr
        env[i] = curr

    gain = np.ones_like(env)
    mask = env > thresh
    if np.any(mask):
        env_db = 20 * np.log10(env[mask] + 1e-9)
        gain_db = (BGM_COMP_THRESHOLD - env_db) * (1.0 - 1.0 / BGM_COMP_RATIO)
        gain[mask] = 10 ** (gain_db / 20)

    res = bgm_frames * gain.reshape(-1, 1) if (bgm_frames.ndim > 1 and bgm_frames.shape[1] > 1) else bgm_frames * gain
    return np.clip(res, -1.0, 1.0)


def duck_bgm(narration_audio, bgm_audio, duck_vol: float = DUCK_VOLUME,
             gap_vol: float = GAP_VOLUME):
    """Apply audio ducking: BGM dips during speech, rises in gaps.

    Analyzes narration to find speech vs silence, then creates a smooth
    volume envelope for BGM. Uses only numpy (no scipy).
    """
    fps = 44100
    duration = min(narration_audio.duration, bgm_audio.duration)

    narration_frames = narration_audio.to_soundarray(fps=fps)
    if narration_frames.ndim == 1:
        narration_frames = narration_frames.reshape(-1, 1)

    # RMS energy in small windows
    window_samples = max(int(DUCK_WINDOW * fps), 1)
    squared = np.mean(narration_frames ** 2, axis=1)
    rms = np.sqrt(_numpy_smooth(squared, window_samples))

    # Speech mask with smooth transitions
    speech_mask = (rms > SPEECH_THRESHOLD).astype(float)
    smooth_window = max(int(DUCK_RELEASE * fps), 1)
    speech_mask = _numpy_smooth(speech_mask, smooth_window)

    # Map: speech -> duck_vol, silence -> gap_vol
    volume_envelope = duck_vol + (gap_vol - duck_vol) * (1.0 - speech_mask)

    # Apply Leveling & Compression before ducking
    bgm_frames = bgm_audio.to_soundarray(fps=fps)
    if bgm_frames.ndim == 1:
        bgm_frames = bgm_frames.reshape(-1, 1)

    print(f"      [AUDIO] Leveling BGM: {bgm_audio.duration:.1f}s track...")
    bgm_frames = _normalize_rms_frames(bgm_frames)
    bgm_frames = _apply_compression_frames(bgm_frames)

    # Apply ducking envelope
    min_len = min(len(volume_envelope), len(bgm_frames))
    volume_envelope = volume_envelope[:min_len]
    bgm_frames = bgm_frames[:min_len].copy()

    ducked = np.clip(bgm_frames * volume_envelope.reshape(-1, 1), -1.0, 1.0)

    n_channels = bgm_frames.shape[1] if bgm_frames.ndim > 1 else 1

    def make_frame(t):
        indices = np.array(t * fps, dtype=int)
        indices = np.clip(indices, 0, min_len - 1)
        return ducked[indices]

    ducked_audio = AudioClip(make_frame, duration=duration, fps=fps)
    ducked_audio.nchannels = n_channels

    print(f"      [BGM] Ducking applied: {duck_vol:.0%} during speech, {gap_vol:.0%} in gaps")
    return ducked_audio


# =============================================================================
# BGM MOOD MATCHER
# =============================================================================
def _load_catalog() -> list:
    """Load BGM catalog from JSON. Returns list of {name, file, moods}."""
    if not os.path.exists(BGM_CATALOG_PATH):
        print(f"      [BGM] Catalog not found: {BGM_CATALOG_PATH}")
        return []
    with open(BGM_CATALOG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def score_song(scene_moods: list, song_moods: list) -> int:
    """Score a song against scene moods using position-weighted multiplication.

    Both lists ordered by importance (index 0 = strongest).
    Score = sum of (scene_weight * song_weight) for each matching mood.
    """
    total = 0
    n_scene = len(scene_moods)
    n_song = len(song_moods)

    for i, mood in enumerate(scene_moods):
        scene_weight = n_scene - i
        mood_lower = mood.lower()
        for j, song_mood in enumerate(song_moods):
            if song_mood.lower() == mood_lower:
                song_weight = n_song - j
                total += scene_weight * song_weight
                break

    return total


def match_bgm(scene_moods: list) -> tuple[str, float] | None:
    """Find the best matching BGM file for given scene moods.

    Returns (filename, start_offset) of best match, or None if catalog empty.
    """
    catalog = _load_catalog()
    if not catalog:
        return None

    scored = []
    for song in catalog:
        file_path = os.path.join(BGM_DIR, song["file"])
        if not os.path.exists(file_path):
            continue
        s = score_song(scene_moods, song["moods"])
        scored.append((s, song))

    if not scored:
        print(f"      [BGM] No matching BGM files found on disk")
        return None

    scored.sort(key=lambda x: x[0], reverse=True)

    # Salt: pick randomly from top 5 matches
    top_n = min(5, len(scored))
    top_candidates = scored[:top_n]
    pick_score, pick_song = random.choice(top_candidates)

    print(f"      [BGM] Mood match: {scene_moods[:3]}... -> '{pick_song['file']}' (score: {pick_score})")
    
    return pick_song["file"], float(pick_song.get("start_offset", 0))


def load_bgm(bgm_file: str, target_duration: float, offset: float = 0):
    """Load a BGM file, skip intro if offset > 0, loop to target duration.

    Returns AudioFileClip ready for ducking, or None if not found.
    """
    bgm_path = os.path.join(BGM_DIR, bgm_file)
    if not os.path.exists(bgm_path):
        print(f"      [BGM] File not found: {bgm_path}")
        return None

    try:
        bgm = AudioFileClip(bgm_path)

        if offset > 0 and offset < bgm.duration:
            bgm = bgm.subclipped(offset)
            print(f"      [BGM] Skipped first {offset:.1f}s (intro offset)")

        # Loop if shorter than video
        if bgm.duration < target_duration:
            loops_needed = int(target_duration / bgm.duration) + 1
            bgm = concatenate_audioclips([bgm] * loops_needed)

        bgm = bgm.subclipped(0, target_duration)
        print(f"      [BGM] Loaded '{bgm_file}'")
        return bgm

    except Exception as e:
        print(f"      [BGM] Error loading '{bgm_file}': {e}")
        return None
