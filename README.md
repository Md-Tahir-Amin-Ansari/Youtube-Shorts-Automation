# VideoGen — Automated Video Production Pipeline

**From JSON script to published YouTube Short — fully automated.**

A production-grade Python pipeline that takes a structured JSON scene plan and produces a publish-ready video with AI-generated visuals, TTS narration, karaoke captions, mood-matched BGM, and YouTube upload — no manual editing required.

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-blue?style=flat&logo=linkedin)](https://www.linkedin.com/in/md-tahir-amin-ansari-68a558228/)
[![GitHub](https://img.shields.io/badge/GitHub-Follow-black?style=flat&logo=github)](https://github.com/Md-Tahir-Amin-Ansari/)

---

## Sample Output

These are real videos produced end-to-end by this pipeline — from JSON script to final upload:

<div align="center">
<table>
<tr>
<td align="center"><strong>Video 1</strong></td>
<td align="center"><strong>Video 2</strong></td>
<td align="center"><strong>Video 3</strong></td>
</tr>
<tr>
<td><a href="https://www.youtube.com/shorts/0czEojKWijs"><img src="https://img.youtube.com/vi/0czEojKWijs/hqdefault.jpg" width="200"></a></td>
<td><a href="https://www.youtube.com/shorts/ddngc2UnniA"><img src="https://img.youtube.com/vi/ddngc2UnniA/hqdefault.jpg" width="200"></a></td>
<td><a href="https://www.youtube.com/shorts/vZqnjL6hLvc"><img src="https://img.youtube.com/vi/vZqnjL6hLvc/hqdefault.jpg" width="200"></a></td>
</tr>
</table>
</div>

<details>
<summary><strong>Watch on YouTube</strong></summary>

- [Video 1](https://www.youtube.com/shorts/0czEojKWijs)
- [Video 2](https://www.youtube.com/shorts/ddngc2UnniA)
- [Video 3](https://www.youtube.com/shorts/vZqnjL6hLvc)

</details>

---

## What It Does

This system automates short-form video production for YouTube. A single JSON file defines the narration script, visual queries, effects, and music — the pipeline handles everything else:

1. **TTS Narration** — Generates voice audio per scene (Murf AI primary, Edge TTS fallback) with word-level timestamps
2. **AI Image Generation** — Produces visuals via OpenAI gpt-image-2, with an 8-source fallback cascade (HuggingFace FLUX, Wikimedia, Unsplash, Pexels, Pixabay, NASA, Google Images, ImageRouter)
3. **Visual Effects** — Ken Burns zoom/pan, blur-fill for aspect ratio mismatches, crossfade transitions
4. **Caption Rendering** — 4 styles: karaoke (word-tracking), hormozi (keyword highlight), dynamic (phrase pop-ups), static
5. **BGM Matching** — ML-powered mood classification matches background music from a 130+ track catalog, with professional audio ducking
6. **YouTube Upload** — OAuth-authenticated upload with scheduled publishing and playlist management

**Production stats:** 75+ videos published, real-time YouTube analytics tracking.

---

## Python Skills Demonstrated

This project is built entirely in **Python 3.13** and demonstrates skills directly relevant to production software engineering:

| Skill | What I Built | Libraries Used |
|-------|-------------|----------------|
| **API Integration** | 9-source image cascade with retry logic, fallback chains, and rate limiting | `requests`, `openai` |
| **Audio/Video Processing** | Multi-track composition, frame-by-frame rendering, audio ducking, crossfade transitions | `MoviePy`, `Pillow`, `NumPy` |
| **Machine Learning** | RandomForest multi-label classifier for audio mood prediction (30+ features, 18 mood labels) | `scikit-learn`, `librosa` |
| **CLI Design** | argparse-based runner with batch processing, flags, and structured logging | `argparse` |
| **Error Handling & Resilience** | Graceful degradation across 9 API providers, automatic provider failover | Custom retry logic |
| **Data Pipelines** | JSON-driven multi-stage render pipeline with intermediate file management | `json`, `os`, `shutil` |
| **OAuth & Auth** | YouTube Data API v3 with token refresh, scheduled publishing | `google-auth`, `google-api-python-client` |
| **ML Feature Extraction** | 30+ audio features (BPM, spectral centroid, MFCCs, chroma, tonnetz) for mood classification | `librosa`, `numpy` |

---

## Architecture

```
scene_plan.json
       │
       ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  TTS Engine  │───▶│ Media Fetcher│───▶│   Effects    │
│  (Murf/Edge) │    │ (9 sources)  │    │ (Ken Burns)  │
└──────────────┘    └──────────────┘    └──────────────┘
       │                   │                   │
       ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  Captions    │    │  BGM Mixer   │    │   Stitcher   │
│ (4 styles)   │    │ (ML mood)    │    │ (MoviePy)    │
└──────────────┘    └──────────────┘    └──────────────┘
                                              │
                                              ▼
                                     ┌──────────────┐
                                     │   YouTube    │
                                     │   Upload     │
                                     └──────────────┘
```

### Module Breakdown

| Module | Purpose | Lines |
|--------|---------|-------|
| `pipeline.py` | Main orchestrator — ties all stages together | ~200 |
| `audio.py` | TTS generation with word-level timestamps | ~300 |
| `media_fetcher.py` | 9-source cascading image/video fetcher | ~400 |
| `captions.py` | 4 caption rendering styles | ~350 |
| `effects.py` | Ken Burns, blur fill, transitions | ~150 |
| `emphasis.py` | On-screen text overlays with presets | ~200 |
| `bgm.py` | Mood matching, audio ducking, compression | ~300 |
| `stitcher.py` | Final video assembly and encoding | ~250 |
| `yt_publisher.py` | YouTube OAuth, upload, scheduling | ~200 |
| `config.py` | All constants, presets, and tuning values | ~130 |
| `audio_analyzer/` | ML mood classifier (librosa + sklearn) | ~400 |

---

## Tech Stack

`Python 3.13` `MoviePy` `Pillow` `NumPy` `scikit-learn` `librosa` `OpenAI API` `HuggingFace` `Edge TTS` `YouTube Data API v3` `Murf AI`

---

## Quick Start

See [SETUP_AND_ENV_GUIDE.md](SETUP_AND_ENV_GUIDE.md) for full API key links, OAuth setup, and model retraining.

```bash
# Clone
git clone https://github.com/Md-Tahir-Amin-Ansari/Video-gen.git
cd Video-gen

# Install dependencies
pip install -r requirements.txt

# Set up API keys
cp .env.example .env
# Edit .env with your keys (see SETUP_AND_ENV_GUIDE.md)

# Run a video
python run.py <project_name>
```

See [Docs/README_TECHNICAL.md](Docs/README_TECHNICAL.md) for detailed usage and all CLI flags.

---

## Links

- **LinkedIn:** [Md Tahir Amin Ansari](https://www.linkedin.com/in/md-tahir-amin-ansari-68a558228/)
- **GitHub:** [Md-Tahir-Amin-Ansari](https://github.com/Md-Tahir-Amin-Ansari/)
- **Technical Docs:** [Docs/README_TECHNICAL.md](Docs/README_TECHNICAL.md)
