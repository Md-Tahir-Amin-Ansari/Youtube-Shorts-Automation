# Scene Plan JSON Schema

Full field reference for `scene_plan.json`. See [LLM_INSTRUCTIONS.md](LLM_INSTRUCTIONS.md) for writing guidelines and rules.

---

## Minimal Structure

```json
{
  "metadata": {
    "title": "Video Title",
    "duration_target": 25,
    "language": "hindi",
    "format": "short",
    "bgm_mood": ["Mood1", "Mood2", "Mood3", "Mood4", "Mood5"],
    "bgm_volume": 0.13
  },
  "scenes": [
    {
      "id": 1,
      "narration": "दोस्तों, ...",
      "media": {
        "query": "descriptive cinematic prompt here",
        "type": "image",
        "fallback_queries": ["simpler fallback query"]
      }
    }
  ]
}
```

---

## metadata fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | Yes | Video title (for reference) |
| `duration_target` | number | Yes | Target video length in seconds |
| `language` | string | Yes | Language code (hindi, urdu, english, etc.) |
| `format` | string | Yes | `"short"` (1080x1920, 9:16) or `"landscape"` (1920x1080, 16:9) |
| `tts_provider` | string | No | `"auto"` (default: Murf, then Edge fallback), `"murf"` (Murf only), or `"edge"` (Edge for every scene). |
| `bgm_mood` | array | No | 5 moods for BGM matching, ordered by importance |
| `bgm_volume` | number | No | BGM volume 0-1, default 0.15. Keep at 0.10-0.15. |
| `bgm` | string | No | Direct BGM filename override (skips mood matching) |
| `bgm_offset` | number | No | Seconds to skip from BGM start. Default 0. |
| `trim_silence` | boolean | No | Trim TTS silence. Auto `true` for shorts. |
| `caption_style` | string | No | `"karaoke"` (default shorts), `"hormozi"`, `"dynamic"`, `"static"` (default landscape) |
| `caption_highlight` | string | No | Hex color for karaoke highlight. Default `"#FFD700"` (yellow). Use `"#FF6B6B"` (soft red) for dramatic topics. |
| `transition_sfx` | boolean | No | Subtle whoosh+impact at scene boundaries. Default `false`. |
| `youtube_title` | string | No | YouTube title (printed at end for upload) |
| `youtube_description` | string | No | YouTube description (printed at end for upload) |

**Note:** `tts_provider` defaults to `"auto"`: Murf AI (Miles) is used first, with Edge TTS (Swara) as fallback. Set `"tts_provider": "edge"` when the entire video should use Edge. Rate is +20% for shorts, +0% for landscape.

---

## scenes[] fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | integer | Yes | Scene number (1, 2, 3...) |
| `narration` | string | Yes | Text to speak — **Devanagari script** with English words mixed in |
| `tts_style` | string | No | `Promo` (default) / `Conversational` / `Inspirational` / `Narration` / `Calm` / `Angry` |
| `media.query` | string | Yes | Primary image prompt (English, descriptive, cinematic) |
| `media.type` | string | Yes | `"image"` or `"video"` |
| `media.preferred_sources` | array | No | Override default cascade. Usually don't set this. |
| `media.fallback_queries` | array | No | 1-2 simpler queries for stock fallback |
| `effects.ken_burns` | string | No | `random` (default) / `zoom_in` / `zoom_out` / `pan_left` / `pan_right` / `none` |
| `effects.transition` | string | No | `crossfade` (default) / `fade_black` / `none` |
| `emphasis_text.text` | string | No | Up to ~40 chars. Pipeline auto-splits to 2 lines if needed. |
| `emphasis_text.preset` | string | No | `"colourful"` (scene 1) / `"minimal"` (default) / `"black-and-white"` |
| `emphasis_text.animation` | string | No | `fade` (default) or `none` |

---

## Voice Style Guide

| Scene Role | `tts_style` | Effect |
|------------|-------------|--------|
| Hook (scene 1) | `"Promo"` (default) | Energetic, punchy — grabs attention |
| Explanation | `"Conversational"` | Casual, natural — easy to follow |
| Dramatic reveal | `"Inspirational"` | Weighty, impactful — builds tension |
| CTA (last scene) | `"Promo"` (default) | Energetic — drives action |

---

## Media Source Cascade (Default)

The pipeline tries sources in order, stops on first hit. Usually don't override.

1. **Pollinations.ai** (AI gen, FLUX) — generates exactly what you describe
2. **ImageRouter.io** (AI gen, backup)
3. **Wikimedia** (free, unlimited) — diagrams, scientific
4. **Unsplash** (free tier) — high-quality photos
5. **Google Images** (PREMIUM - 50/month) — only when free sources fail
6. **Pexels** (free tier) — stock photos + videos
7. **Pixabay** (free tier) — stock photos + videos
8. **NASA** (free) — space/science imagery

Only override `preferred_sources` for video clips: `["pexels"]` or `["pexels", "pixabay"]`.

---

## Format Details

| Format | Dimensions | Aspect Ratio | Auto Pacing |
|--------|-----------|--------------|-------------|
| `"short"` | 1080x1920 | 9:16 | TTS +20%, silence trim ON, karaoke captions |
| `"landscape"` | 1920x1080 | 16:9 | TTS +0%, silence trim OFF, static captions |

Aspect ratio mismatches handled by **blur fill** (no cropping).

---

## Emphasis Text Presets

| Preset | Look | Best for |
|--------|------|----------|
| `"colourful"` | Red bg (line 1) + cyan bg (line 2), 72% opacity | **Scene 1 / thumbnails** |
| `"minimal"` (default) | Black bg box + white text | Inner scenes |
| `"black-and-white"` | White text with black stroke, no bg box | When bg box feels heavy |

---

## Caption Styles

| Style | Default for | Description |
|-------|-------------|-------------|
| `"karaoke"` | Shorts | Word tracking with accent color highlight |
| `"hormozi"` | — | Key word highlight per chunk, editorial feel |
| `"dynamic"` | — | Phrase pop-ups, 4-word chunks, all white |
| `"static"` | Landscape | Full narration text overlay |

---

## BGM Mood Options

`Happy`, `Sad`, `Angry`, `Calm`, `Energetic`, `Romantic`, `Dark`, `Melancholic`, `Euphoric`, `Groovy`, `Focus`, `Tense`, `Epic`, `Lazy`, `Dreamy`, `Scary`, `Mysterious`, `Bright`

### Mood Examples

| Video Tone | bgm_mood |
|-----------|----------|
| Calm educational | `["Calm", "Dreamy", "Focus", "Melancholic", "Sad"]` |
| Dramatic science | `["Dark", "Mysterious", "Tense", "Epic", "Focus"]` |
| Upbeat/positive | `["Bright", "Happy", "Calm", "Romantic", "Lazy"]` |
| Intense/action | `["Epic", "Energetic", "Tense", "Dark", "Angry"]` |

---

## Transition SFX

- Default: **OFF**. Enable with `"transition_sfx": true` in metadata.
- Use for: action/dramatic/epic topics
- Skip for: calm/educational/minimal topics
