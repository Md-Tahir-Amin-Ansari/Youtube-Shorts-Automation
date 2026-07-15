"""
Sound effects — subtle transition whoosh + light emphasis at scene boundaries.

Only two SFX: woosh.wav (transition) and impact_very_light.wav (emphasis).
Both play together at each scene boundary for a subtle cinematic feel.

Controlled by metadata flag:
  "transition_sfx": true    -> enables transition SFX
  (absent/false)            -> disabled (default)
"""

import os
from moviepy import AudioFileClip

from config import ASSETS_DIR

SFX_DIR = os.path.join(ASSETS_DIR, "sfx")

WOOSH_FILE = os.path.join(SFX_DIR, "woosh.wav")
IMPACT_FILE = os.path.join(SFX_DIR, "impact_very_light.wav")

SFX_WOOSH_VOLUME = 0.45
SFX_IMPACT_VOLUME = 0.25


def build_sfx_track(audio_files: list) -> list:
    """Build timed SFX clips for scene boundaries.

    Places a whoosh + light impact at every scene transition point.

    Args:
        audio_files: List of audio info dicts (with duration)

    Returns:
        List of AudioClips with .start set, ready for CompositeAudioClip.
        Empty list if SFX files are missing.
    """
    if not os.path.exists(WOOSH_FILE) or not os.path.exists(IMPACT_FILE):
        print("      [SFX] Missing SFX files, skipping")
        return []

    num_scenes = len(audio_files)
    if num_scenes < 2:
        return []

    sfx_clips = []

    # Calculate scene boundary times
    cumulative = 0
    for idx in range(num_scenes - 1):
        cumulative += audio_files[idx]["duration"]
        boundary_t = cumulative

        # Whoosh — centered on boundary
        woosh = AudioFileClip(WOOSH_FILE)
        woosh = woosh.with_volume_scaled(SFX_WOOSH_VOLUME)
        woosh_start = max(0, boundary_t - woosh.duration / 2)
        woosh = woosh.with_start(woosh_start)
        sfx_clips.append(woosh)

        # Light impact — at the boundary (scene start)
        impact = AudioFileClip(IMPACT_FILE)
        impact = impact.with_volume_scaled(SFX_IMPACT_VOLUME)
        impact = impact.with_start(boundary_t)
        sfx_clips.append(impact)

        print(f"      [SFX] Whoosh+impact at {boundary_t:.2f}s "
              f"(scene {idx+1}->{idx+2})")

    print(f"      [SFX] Total: {len(sfx_clips)} clips "
          f"({num_scenes - 1} transitions)")
    return sfx_clips
