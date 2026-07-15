# Plan: Sound Effects (SFX) System

## Context
Videos currently have narration + BGM only. Adding well-placed sound effects is the single biggest quality gap between our shorts and polished fact channels. Even 3-4 SFX per video (transition whooshes, impact on reveals) make videos feel immediately more professional and increase retention.

## Overview

Three types of SFX, ordered by impact:

| Type | When it plays | Purpose | Example |
|------|--------------|---------|---------|
| **Transition SFX** | Every scene boundary (crossfade) | Smooth scene changes, feel professional | Whoosh, swoosh |
| **Emphasis SFX** | On the "big fact" reveal per scene | Punch up the hook moment | Impact boom, bass drop |
| **Ambient SFX** | Optional per-scene background | Atmosphere (space hum, wind) | Low drone, cosmic hum |

## SFX You Need to Download

### Required (Phase 1)
Download from [Pixabay SFX](https://pixabay.com/sound-effects/), [Freesound.org](https://freesound.org), or YouTube Audio Library (all free for commercial use):

**Transition sounds (3-5 files):**
- `whoosh_01.wav` — Quick cinematic whoosh (~0.3-0.5s)
- `whoosh_02.wav` — Slightly different whoosh for variety
- `swoosh_soft.wav` — Softer swoosh for gentler transitions
- `whoosh_deep.wav` — Deeper, bass-heavy swoosh for dramatic transitions

**Emphasis/impact sounds (3-5 files):**
- `impact_bass.wav` — Deep bass hit for big reveals (~0.2-0.4s)
- `impact_boom.wav` — Cinematic boom/thud
- `riser_short.wav` — Quick tension riser before reveal (~0.5-1s)
- `punch_hit.wav` — Sharp punch/hit for shocking facts

**Naming:** Keep filenames simple, lowercase, underscored. Place all in `pipeline/assets/sfx/`.

**Total: ~7-9 short WAV/MP3 files.** Keep them SHORT (under 1 second for transitions/impacts, under 2s for risers). Shorter = punchier.

### Optional (Phase 2 — ambient)
- `space_drone.wav` — Low ambient space hum (~5-10s, loopable)
- `cosmic_shimmer.wav` — Ethereal shimmer texture
- These are lower priority — BGM already handles atmosphere.

## How It Works in the Pipeline

### Automatic SFX (no schema changes needed)
The pipeline auto-places SFX without LLM involvement:

1. **Transition whoosh** — Randomly picks from `transition` category SFX, plays at every scene boundary (aligned to crossfade timing). No LLM input needed.

2. **Emphasis hit** — Plays at the START of each scene's narration (the first word). The first word is typically the hook setup. Volume-matched to not overpower narration.

This means **zero changes to scene_plan.json** — SFX just works automatically for all existing and future videos.

### SFX Catalog (`assets/sfx_catalog.json`)
Follows the same pattern as `bgm_catalog.json`:

```json
[
  {
    "file": "whoosh_01.wav",
    "category": "transition",
    "duration": 0.35
  },
  {
    "file": "impact_bass.wav",
    "category": "emphasis",
    "duration": 0.25
  }
]
```

Categories: `transition`, `emphasis`, `ambient`

### Audio Mixing
SFX clips get added as additional tracks to the existing `CompositeAudioClip`:

```
Current:  CompositeAudioClip([narration, ducked_bgm])
With SFX: CompositeAudioClip([narration, ducked_bgm] + sfx_clips)
```

Each SFX clip has a `.start` time set so it plays at the right moment.

## Implementation — Files to Create/Modify

### New file: `pipeline/sfx.py` (~120 lines)
- `load_sfx_catalog()` — Load `sfx_catalog.json`
- `pick_random_sfx(category)` — Pick a random SFX from a category
- `load_sfx_clip(filename, volume)` — Load WAV/MP3 as AudioFileClip, apply volume
- `build_sfx_track(scenes, audio_files, transition_times)` — Main function:
  - For each scene boundary: place a random `transition` SFX
  - For each scene start: place a random `emphasis` SFX
  - Returns list of AudioFileClips with `.start` set

### Modify: `pipeline/config.py` (add ~8 lines)
```python
# SFX SETTINGS
SFX_CATALOG_PATH = os.path.join(ASSETS_DIR, "sfx_catalog.json")
SFX_TRANSITION_VOLUME = 0.5    # Transition whoosh volume
SFX_EMPHASIS_VOLUME = 0.35     # Emphasis hit volume (subtle, don't overpower narration)
```

### Modify: `pipeline/stitcher.py` (~15 lines changed)
- Import `build_sfx_track` from `sfx`
- After concatenating clips, calculate scene boundary timestamps
- Call `build_sfx_track()` to get timed SFX clips
- Add them to the `CompositeAudioClip` alongside narration + ducked BGM

### New file: `pipeline/assets/sfx_catalog.json`
- Catalog of downloaded SFX files with category and duration

### No changes to:
- `scene_schema.py` — No new fields needed (SFX is automatic)
- `LLM_INSTRUCTIONS.md` — LLM doesn't need to know about SFX
- `audio.py`, `captions.py`, `effects.py`, `bgm.py` — Untouched
- `pipeline.py` — No orchestration changes needed

## SFX Timing Diagram

```
Scene 1 (3.0s)        Scene 2 (4.0s)        Scene 3 (3.5s)
|--- narration ---|   |--- narration ---|   |--- narration ---|
|                 |   |                 |   |
[emphasis]        [whoosh]              [whoosh]
^                 ^   ^                 ^   ^
t=0.0           t=3.0 t=3.0          t=7.0 t=7.0
                      [emphasis]            [emphasis]
                      ^                     ^
                      t=3.0                 t=7.0

Note: whoosh + emphasis at scene boundary overlap intentionally
      (whoosh fades old scene, emphasis punches new scene)
```

## Verification
1. Download 4-5 SFX files into `assets/sfx/`, create `sfx_catalog.json`
2. Run pipeline on an existing video project (e.g., `python run.py venus_din_short`)
3. Listen for: whoosh at every scene change, subtle impact at each scene start
4. Verify narration is still clearly audible (SFX doesn't overpower)
5. Check that emphasis volume is subtle enough — should feel like seasoning, not the main dish
