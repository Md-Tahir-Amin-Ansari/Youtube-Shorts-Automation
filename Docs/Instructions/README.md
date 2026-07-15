# Video Generation Pipeline

An LLM-driven video generation system for creating educational shorts in multiple languages.

## Quick Start

### For Users
Give a prompt like:
> "Make a 15 second video about black holes in Hindi"

### For LLMs
Generate a scene plan JSON (see `LLM_INSTRUCTIONS.md`) and run:
```python
from pipeline import generate_video
generate_video(scene_plan)
```

---

## Architecture

```
User Prompt
    |
LLM generates Scene Plan (JSON)
    |
Pipeline executes:
    1. Generate TTS audio for each scene (Edge TTS + word timestamps)
    2. Fetch media (images/videos) via smart cascade
    3. Stitch everything with effects, captions, and BGM
    |
final_video.mp4 -> Auto-upload to YouTube
```

---

## Files

| File | Purpose |
|------|---------|
| `pipeline.py` | Main entry point — orchestrates the full pipeline |
| `config.py` | Constants, paths, format presets, pacing defaults |
| `audio.py` | TTS generation, silence trimming, word timestamps |
| `captions.py` | Static + dynamic (phrase-synced) caption rendering |
| `effects.py` | Blur fill (aspect ratio) + Ken Burns zoom/pan |
| `bgm.py` | BGM mood matching, loading, audio ducking |
| `stitcher.py` | Video assembly with transitions and effects |
| `media_fetcher.py` | Multi-source media fetching with cascade |
| `scene_schema.py` | Scene plan format + examples |
| `yt_publisher.py` | YouTube upload automation |
| `LLM_INSTRUCTIONS.md` | Complete LLM guide for scene plan generation |

---

## Running

```bash
# From project root:
python run.py <project_name>
# e.g. python run.py gold_planet

# Reads: videos/<project_name>/scene_plan.json
# Outputs: videos/<project_name>/<project_name>_final.mp4
```

---

## Features

- Format-aware: shorts (9:16) and landscape (16:9)
- Blur fill for aspect ratio mismatches (no cropping)
- Ken Burns effects (zoom/pan on static images)
- Crossfade transitions between scenes
- Dynamic phrase-synced captions (shorts) or static captions (landscape)
- BGM mood matching with audio ducking
- Auto +15% TTS speed for shorts
- Auto silence trimming
- YouTube auto-upload

---

## Dependencies

```bash
pip install edge-tts moviepy pillow requests numpy python-dotenv google-auth google-auth-oauthlib google-api-python-client
```
