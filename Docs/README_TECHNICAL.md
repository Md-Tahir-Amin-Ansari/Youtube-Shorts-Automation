> **Note:** This is the original technical README. For the project overview, see [README.md](../README.md).

# Video Gen — Technical Reference

Automated Hindi/Hinglish short-form video pipeline. Takes a JSON scene plan → generates TTS audio, AI images, captions, BGM → exports a ready-to-upload video.

## Quick Start

```bash
# Run a video project
python run.py <project_name>

# Example: Generate and Upload
python run.py venus_din_short

# Run without uploading
python run.py venus_din_short --no-upload

# Use existing media (skip AI generation)
python run.py venus_din_short --no-new-media

# Skip rendering and just upload existing final video
python run.py venus_din_short --direct-upload
```

### Command Flags
- `--no-upload`: Skips the YouTube upload step.
- `--no-new-media`: Skips fetching/generating new images; uses whatever is already in `_temp/media`.
- `--direct-upload`: Skips the entire rendering pipeline and uploads the existing `<project_name>_final.mp4` using the metadata in `scene_plan.json`. Useful if rendering was successful but upload failed.

Each video project lives in `videos/<project_name>/` with a `scene_plan.json` inside.

## Project Structure

```
├── pipeline/              # Core pipeline modules
│   ├── pipeline.py        # Main orchestrator
│   ├── audio.py           # TTS (Murf AI + Edge TTS fallback)
│   ├── media_fetcher.py   # AI image gen + stock image cascade
│   ├── captions.py        # Karaoke/dynamic/static captions
│   ├── effects.py         # Blur fill + Ken Burns
│   ├── emphasis.py        # On-screen emphasis text overlays
│   ├── bgm.py             # BGM mood matching + audio ducking
│   ├── sfx.py             # Transition sound effects
│   ├── stitcher.py        # Final video assembly
│   ├── yt_publisher.py    # YouTube upload automation
│   ├── config.py          # Constants, paths, presets
│   └── assets/            # BGM tracks, SFX, catalogs
│
├── videos/                # Video projects (each has scene_plan.json)
├── Docs/
│   └── Instructions/      # LLM scene plan generation guides
│       ├── LLM_INSTRUCTIONS_v2.md   # Core rules (start here)
│       ├── SCENE_PLAN_SCHEMA.md     # JSON field reference
│       └── SCENE_PLAN_EXAMPLE.md    # Worked example
│
├── run.py                 # Project runner entry point
├── pull_analytics.py      # YouTube analytics fetcher
├── audio_analyzer/        # BGM catalog generator
├── Analytical/            # YouTube stats CSVs
├── VIDEO_HISTORY.md       # Production log
└── ANALYTICS_HISTORY.md   # Performance tracking
```

## How It Works

1. Write a `scene_plan.json` (or have an LLM generate one using the [instructions](Docs/Instructions/LLM_INSTRUCTIONS_v2.md))
2. Place it in `videos/<project_name>/`
3. Run `python run.py <project_name>`

The pipeline automatically:
- Generates TTS audio (Murf AI primary, Edge TTS fallback)
- Generates AI images via Pollinations.ai (stock image fallback cascade)
- Applies Ken Burns effects, blur fill, karaoke captions
- Matches BGM by mood, applies audio ducking
- Stitches with crossfade transitions
- Optionally uploads to YouTube

## Config

API keys go in `.env` (gitignored). See `pipeline/config.py` for all settings.
