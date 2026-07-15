# LLM Instructions for Video Generation

This document explains how an LLM (like Claude, GPT, etc.) should generate video content from user prompts.

## Overview

```
User Prompt -> LLM generates Scene Plan (JSON) -> Pipeline executes -> Video
```

When a user gives you a video request like:
> "Make a 15 second video about solar power in Hindi"

You should generate a structured **Scene Plan** that the pipeline can execute.

---

## Scene Plan Format

```json
{
  "metadata": {
    "title": "Solar Power Explained",
    "duration_target": 15,
    "language": "hindi",
    "format": "short",
    "bgm_mood": ["Bright", "Calm", "Happy", "Romantic", "Lazy"],
    "bgm_volume": 0.15
  },
  "scenes": [
    {
      "id": 1,
      "narration": "Solar energy converts sunlight into electricity.",
      "media": {
        "query": "solar panels on a rooftop with bright sunlight, clean energy, photorealistic aerial view",
        "type": "image",
        "fallback_queries": ["solar panels field sunlight", "photovoltaic panels"]
      },
      "effects": {
        "ken_burns": "random",
        "transition": "crossfade"
      }
    }
  ]
}
```

---

## Field Reference

### metadata

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | Yes | Video title (for reference) |
| `duration_target` | number | Yes | Target video length in seconds |
| `language` | string | Yes | Language code (hindi, urdu, english, etc.) |
| `format` | string | Yes | `"short"` (1080x1920, 9:16 portrait) or `"landscape"` (1920x1080, 16:9) |
| `bgm_mood` | array | No | 5 moods for BGM matching (see BGM section) |
| `bgm_volume` | number | No | BGM volume 0-1, default 0.15 (15%) |
| `bgm` | string | No | Direct BGM filename override (skips mood matching) |
| `trim_silence` | boolean | No | Trim TTS silence. Auto `true` for shorts. |
| `bgm_offset` | number | No | Seconds to skip from BGM start. Default 0. |
| `caption_highlight` | string | No | Hex color for karaoke highlight. Default `"#FFD700"` (yellow). Use `"#FF6B6B"` (soft red) for dramatic topics. |
| `transition_sfx` | boolean | No | Subtle whoosh+impact at scene boundaries. Default `false`. Set `true` to enable. |
| `youtube_title` | string | No | YouTube title (printed at end for upload) |
| `youtube_description` | string | No | YouTube description (printed at end for upload) |

**Note:** Voice and TTS rate are automatic. Murf AI (Miles) is always used, with Edge TTS (Swara) as fallback. Rate is +20% for shorts, +0% for landscape.

### scenes[] (array of scene objects)

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | integer | Yes | Scene number (1, 2, 3...) |
| `narration` | string | Yes | Text to speak for this scene |
| `media.query` | string | Yes | Primary search query for media |
| `media.type` | string | Yes | `"image"` or `"video"` |
| `media.preferred_sources` | array | No | Sources to try first (overrides default cascade) |
| `media.fallback_queries` | array | No | Alternative queries if primary fails |
| `effects.ken_burns` | string | No | `random` / `zoom_in` / `zoom_out` / `pan_left` / `pan_right` / `none` (default: `random`) |
| `effects.transition` | string | No | `crossfade` / `fade_black` / `none` (default: `crossfade`) |
| `tts_style` | string | No | Per-scene voice style: `Promo` (default) / `Conversational` / `Inspirational` / `Narration` / `Calm` / `Angry` |
| `emphasis_text.text` | string | No | Single-line emphasis (up to ~40 chars). e.g. `"10,000 KG!"` |
| `emphasis_text.text_1` | string | No | First line for two-line emphasis. e.g. `"NEPTUNE MEIN DIAMONDS 💎"` |
| `emphasis_text.text_2` | string | No | Second line (shown below text_1). e.g. `"KI BARISH 🌧️"` |
| `emphasis_text.preset` | string | No | `"minimal"` (default), `"black-and-white"`, `"colourful"` |
| `emphasis_text.animation` | string | No | `fade` (default) or `none` |

---

## Voice (Automatic)

Voice is **not an LLM decision**. The pipeline always uses:
- **Primary**: Murf AI — Miles (en-US, natural Hinglish support)
- **Fallback**: Edge TTS — Swara (hi-IN, if Murf fails)

Murf handles English nouns natively in Hinglish text — no need to write nouns in Devanagari (write "Venus" not "वीनस").

The only voice-related field the LLM controls is **`tts_style`** per scene (see Per-Scene Voice Style section).

---

## Per-Scene Voice Style

You can set `tts_style` per scene to vary the voice tone. This is the **only** TTS field the LLM controls — voice, rate, and provider are all automatic.

| Scene Role | `tts_style` | Effect |
|------------|-------------|--------|
| Hook (scene 1) | `"Promo"` (default) | Energetic, punchy — grabs attention |
| Explanation | `"Conversational"` | Casual, natural — easy to follow |
| Dramatic reveal | `"Inspirational"` | Weighty, impactful — builds tension |
| CTA (last scene) | `"Promo"` (default) | Energetic — drives action |

If omitted, defaults to `"Promo"`. Available styles: `Promo`, `Conversational`, `Inspirational`, `Narration`, `Calm`, `Angry`.

### Example:
```json
{
  "id": 1,
  "narration": "दोस्तों, imagine करो एक चम्मच जो 6 अरब टन heavy हो!",
  "tts_style": "Promo",
  "media": { "query": "...", "type": "image" }
}
```

---

## Media Sources

The pipeline uses a **smart cascade** - it tries sources in order and stops on the first hit.
**AI image generation is the default #1 source** - it generates exactly what the scene describes.
You usually do NOT need to specify `preferred_sources` - the default cascade handles everything.

### Default cascade order:
1. **Pollinations.ai** (AI gen, FLUX.2 Klein) - generates exactly what you describe (~125 images/day free)
2. **ImageRouter.io** (AI gen, backup) - FLUX backup if Pollinations is down
3. **Wikimedia** (free, unlimited) - diagrams, educational, scientific
4. **Unsplash** (free tier) - high-quality photos
5. **Google Images** (PREMIUM - 50/month) - best coverage, only used when free sources fail
6. **Pexels** (free tier) - stock photos + videos (inaccurate search)
7. **Pixabay** (free tier) - stock photos + videos (inaccurate search)
8. **NASA** (free) - space/science imagery

### Writing queries for AI image generation:
Since AI generates images from your query as a **prompt**, be descriptive and cinematic:
- **Good**: `"dramatic cinematic view of planet Venus glowing in dark space, photorealistic, deep black background with stars"`
- **Bad**: `"venus planet dark space"` (too vague, may hallucinate)

Tips for AI prompts:
- Add style keywords: `"photorealistic"`, `"cinematic"`, `"clean infographic style"`
- Describe the scene you want, not just the subject
- Add lighting/mood: `"golden light"`, `"deep black background"`, `"dramatic lighting"`
- For diagrams: `"clean infographic style"`, `"labeled diagram"`, `"scientific illustration"`

### When to specify preferred_sources:
Usually **don't** - AI gen produces the best results. Only override for:

| Topic | Override With | Reason |
|-------|--------------|--------|
| B-roll video clips | `["pexels"]` | AI gen only makes images, not video |
| Ambient/mood video | `["pexels", "pixabay"]` | Stock video sources |

### IMPORTANT: Do NOT set `preferred_sources` to stock sources for images - AI generation will almost always be better.

### Choose media type based on narration:

| Narration Type | Recommended Type | Reason |
|----------------|------------------|--------|
| Explaining a process | `image` | AI generates perfect diagrams |
| Setting atmosphere | `image` or `video` | AI images with Ken Burns work great |
| Showing examples | `image` | AI generates exactly what you describe |
| Emotional/abstract | `video` | B-roll creates mood (only use case for stock video) |
| Technical details | `image` | AI can generate labeled infographics |

---

## Video Format

Set `format` in metadata to control the output dimensions and orientation.

| Format | Dimensions | Aspect Ratio | Use Case |
|--------|-----------|--------------|----------|
| `"short"` | 1080x1920 | 9:16 portrait | YouTube Shorts, Instagram Reels, TikTok |
| `"landscape"` | 1920x1080 | 16:9 | Regular YouTube, presentations |

**Aspect ratio handling**: The pipeline uses **blur fill** instead of cropping. If an image doesn't match the target aspect ratio, it is displayed at its natural size centered on screen, with a blurred version of itself filling the background. This preserves full image context (no awkward crops cutting off important parts of diagrams).

### Format guidelines:
- Quick facts, single-topic explainers -> `"short"`
- In-depth educational, multi-topic -> `"landscape"`
- If user says "short", "reel", "TikTok", "vertical" -> use `"short"`
- If user says "video", "YouTube", "horizontal" -> use `"landscape"`

---

## Shorts Pacing (Auto-Applied)

When `format: "short"`, the pipeline **automatically** applies punchy pacing optimized for YouTube Shorts:

| Setting | Short Default | Landscape Default |
|---------|--------------|-------------------|
| TTS speech rate | `"+20%"` (faster) | `"+0%"` (normal) |
| Silence trimming | ON (trims lead/trail silence) | OFF |

**You don't need to set any of these fields.** Just set `format: "short"` and it works.

### Override fields (optional)

If you need manual control, these metadata fields override the format defaults:

| Field | Type | Description |
|-------|------|-------------|
| `trim_silence` | boolean | Trim leading/trailing TTS silence |
| `bgm_offset` | number | Seconds to skip from BGM start (skip slow intros) |

**Note:** TTS rate and voice are fixed and cannot be overridden.

---

## YouTube Metadata

Add `youtube_title` and `youtube_description` to metadata for easy upload copy-paste. These are **not used in video generation** — the pipeline just prints them at the end.

```json
"metadata": {
  "youtube_title": "Venus Ka Din Uske Saal Se Bada Hai | शुक्र ग्रह",
  "youtube_description": "Venus facts in Hindi. #shorts #space #venus"
}
```

After the video is generated, the pipeline prints:
```
=== YOUTUBE UPLOAD INFO ===
Title: Venus Ka Din Uske Saal Se Bada Hai | शुक्र ग्रह
Description:
Venus facts in Hindi. #shorts #space #venus
===========================
```

---

## Visual Effects

Effects are applied automatically with sensible defaults. You only need to specify them when overriding.

### Ken Burns Effect (images only)
Static images automatically get a subtle zoom/pan effect to feel alive.
- **Default**: `"random"` (pipeline picks zoom_in, zoom_out, pan_left, or pan_right)
- Set `"none"` for technical diagrams where motion would be distracting

### Transitions
Smooth crossfade transitions are applied between all scenes by default.
- **Default**: `"crossfade"` (0.5s overlap between scenes)
- `"fade_black"`: fade to black between scenes (more dramatic)
- `"none"`: hard cut (for sudden reveals or dramatic effect)

---

## Background Music (BGM)

### How it works
Set `bgm_mood` in metadata to **5 moods ordered by importance**.
The pipeline scores every song in the catalog using position-weighted matching and picks the best fit.

**Position matters**: The 1st mood carries the most weight, the 5th mood the least.

### Available moods
`Happy`, `Sad`, `Angry`, `Calm`, `Energetic`, `Romantic`, `Dark`,
`Melancholic`, `Euphoric`, `Groovy`, `Focus`, `Tense`, `Epic`, `Lazy`,
`Dreamy`, `Scary`, `Mysterious`, `Bright`

### BGM guidelines by video length

| Video Length | Scenes | BGM Recommendation |
|-------------|--------|-------------------|
| < 60 seconds | 2-10 | **1 track** - set `bgm_mood` once in metadata |
| 1-5 minutes | 10-40 | **1-2 tracks** - one mood covers the whole video |
| 5-10 minutes | 40-80 | **2-3 tracks** - shift mood at major topic changes |

### CRITICAL RULES for BGM:
1. **DO NOT change BGM every scene.** Changing music every 5-10 seconds sounds terrible.
2. **For short videos (<60s)**: ONE mood in metadata. That's it.
3. **For long videos**: Group scenes into segments (intro, body, conclusion). Each segment can have its own mood, but a single segment should be at least 1-2 minutes.
4. **Keep volume low**: 0.10-0.20 range. The pipeline uses **audio ducking** - BGM automatically dips during narration and rises in silent gaps between sentences. So `bgm_volume` controls the volume during speech; gap volume is ~2.5x higher automatically.
5. **Match mood to content**: A video about war crimes should not have happy upbeat music. A video about cute animals should not have dark tense music.

### BGM examples

**Calm educational video:**
```json
"bgm_mood": ["Calm", "Dreamy", "Focus", "Melancholic", "Sad"]
```

**Dramatic science video (black holes, volcanoes):**
```json
"bgm_mood": ["Dark", "Mysterious", "Tense", "Epic", "Focus"]
```

**Upbeat/positive video:**
```json
"bgm_mood": ["Bright", "Happy", "Calm", "Romantic", "Lazy"]
```

**Intense/action topic:**
```json
"bgm_mood": ["Epic", "Energetic", "Tense", "Dark", "Angry"]
```

### NOTE: Per-scene BGM switching (for long videos) is planned but not yet supported. Currently, ONE bgm_mood in metadata applies to the entire video.

---

## Scene Duration Guidelines

- **15 second video**: 2-4 scenes (3-7 seconds each)
- **30 second video**: 4-6 scenes
- **60 second video**: 6-10 scenes
- **3 minute video**: 15-25 scenes
- **10 minute video**: 50-80 scenes

Aim for ~5 seconds per scene as a baseline. More complex topics = fewer scenes (more time per scene).

**TTS Duration Rule of Thumb (Hindi/Hinglish, Murf Miles at +20% rate):**
- ~7-8 seconds of audio per 80-90 characters of narration
- A 4-scene short with ~80 chars per scene ≈ 28-32s raw audio (lands ~25-28s after silence trim)
- **Always keep total narration under 350 characters for a 30s short, under 500 for a 45s short**
- If in doubt, shorter is better — punchy > wordy

---

## Writing Good Narration

### SCRIPT RULE (CRITICAL):
- **ALL Hindi/Hinglish narration MUST be written in Devanagari script.** Common English words (like, follow, crazy, facts, imagine, diamond, planet, etc.) stay in English.
- CORRECT: `"दोस्तों, एक ऐसा प्लैनेट imagine करो जहां एक दिन पूरे चार महीने का होता है!"`
- WRONG: `"Dostoon, ek aisa planet imagine karo jahan ek din poore chaar mahine ka hota hai!"`
- Roman transliteration (Hinglish in English letters) is NEVER acceptable for narration.

### DO:
- Write conversational, clear sentences
- Keep sentences short (1-2 lines)
- Match the language to the voice selected
- End with a hook or call-to-action for shorts

### DON'T:
- Use complex jargon without explanation
- Write very long sentences
- Include text that references visuals ("as you can see...")

### Hinglish Balance Guide (CRITICAL for Hindi narration)

Our audience is 30-50 year old Indian men. They speak natural Hinglish — easy Hindi with common English words sprinkled in. The test: **would a chai stall uncle say this word in casual conversation?**

**Word Tiers:**

| Tier | Rule | Examples |
|------|------|----------|
| **Green - USE freely** | English words every Indian uses daily | like, comment, follow, subscribe, share, please, crazy, fast, slow, heavy, size, city, weight, imagine, facts, number, second, temperature, hot, cold |
| **Green - USE freely** | Simple Hindi everyone knows | दोस्तों, बड़ा, छोटा, ठंडा, गरम, तारा, दिन, साल, चक्कर, उल्टा, मतलब, सबसे, पूरा, सिर्फ, अजीब |
| **Yellow - USE with "यानी" explainer** | Known but not everyday words | planet, star, galaxy, rotate, surface → OK if you add context ("वीनस, यानी शुक्र ग्रह") |
| **Red - NEVER use** | Academic English no one says casually | collapse, massive, intervention, insanely, dense, simultaneously, approximately |
| **Red - NEVER use** | Formal/literary Hindi | सूर्य (say सन), कल्पना करो (say imagine करो), ब्रह्मांड (say space/universe) |

**Red word replacements:**
| Don't write | Write instead |
|------------|---------------|
| collapse होकर | सिकुड़ कर / छोटा हो जाता है |
| massive तारा | बहुत बड़ा तारा |
| insanely छोटा | बेहद छोटा / इतना छोटा कि |
| dense | heavy / भारी |
| approximately | करीब / लगभग |
| rotate करता | घूमता है |
| orbit | चक्कर |

**Good example (Venus - natural Hinglish):**
> "यह इतना slow घूमता है कि इसका एक दिन 243 अर्थ days का होता है!"

**Bad example (unnatural, too many hard English words):**
> "जब कोई massive तारा die करता है, तो वो collapse होकर insanely छोटा हो जाता है!"

**Fixed version:**
> "जब कोई बहुत बड़ा तारा मर जाता है, तो वो सिकुड़ कर बेहद छोटा हो जाता है!"

### TTS Pronunciation Warning (Hindi + English mix)

**Murf AI (`murf:*` voices)**: Murf handles English nouns natively in Hinglish text. Write normally — "Venus", "Jupiter", "Neptune" — Murf pronounces them correctly. **No Devanagari hack needed.**

**Edge TTS (`hi-IN-SwaraNeural` etc.)**: The Hindi TTS voice **mispronounces English nouns/proper nouns** (planet names, place names, technical terms). Common English words (crazy, days, follow, facts, slow, etc.) are pronounced fine.

**Rule for Edge TTS: Write English NOUNS in Devanagari script with phonetic spelling. Keep common English words as-is.**

| Word | Wrong (TTS garbles) | Correct (TTS reads well) |
|------|---------------------|--------------------------|
| Venus | Venus | वीनस |
| Earth | Earth | अर्थ |
| Sun | Sun | सन |
| Planet | Planet | प्लैनेट |
| Jupiter | Jupiter | जूपिटर |
| Saturn | Saturn | सैटर्न |
| Mars | Mars | मार्स |
| Mercury | Mercury | मर्करी |
| Neptune | Neptune | नेपच्यून |

Common English words that TTS handles fine (keep in English):
`imagine`, `slow`, `fast`, `crazy`, `follow`, `facts`, `days`, `west`, `east`, `rotate`, `subscribe`, `like`, `share`, `comment`

---

## Writing Good Media Queries

Since AI generates images from your query, write them as **descriptive prompts**:

### DO:
- Be descriptive and cinematic: `"close-up view of Venus planet surface with volcanic terrain and thick orange atmosphere, cinematic sci-fi style"`
- Include style: `"photorealistic"`, `"cinematic lighting"`, `"clean infographic"`, `"scientific illustration"`
- Describe the full scene: `"solar system orbital diagram showing Venus and Earth orbits around the Sun, clean infographic style with glowing orbits"`
- Add 1-2 fallback queries (shorter/simpler for stock image fallback)
- Keep queries in English (AI models and stock APIs work best in English)

### DON'T:
- Use single words: `"sun"` (too generic for AI or stock)
- Write generic stock-search terms: `"solar panels field"` (AI can do better)
- Skip fallback queries (stock fallback needs simpler queries)
- Use contradictory descriptions: `"dark bright calm intense"` (confuses the model)
- **Over-specify the prompt**: `"Psyche 16 asteroid with shiny gold surface orbiting the sun with Jupiter in background"` is too specific and AI often botches it. Simpler is better: `"golden asteroid floating in deep space, cinematic lighting"`. Generic + cinematic > hyper-specific.

---

## Full Example

### User Prompt:
> "Make a 15 second video explaining black holes in Hindi"

### LLM Should Generate:

```json
{
  "metadata": {
    "title": "Black Holes Explained",
    "duration_target": 15,
    "language": "hindi",
    "format": "short",
    "bgm_mood": ["Dark", "Mysterious", "Tense", "Epic", "Focus"],
    "bgm_volume": 0.12
  },
  "scenes": [
    {
      "id": 1,
      "narration": "Black hole space में एक ऐसी जगह है जहां gravity इतनी powerful है कि light भी escape नहीं कर सकती।",
      "tts_style": "Promo",
      "media": {
        "query": "massive black hole in deep space with glowing accretion disk, photorealistic, cinematic dark background with stars",
        "type": "image",
        "fallback_queries": ["black hole space visualization", "event horizon"]
      }
    },
    {
      "id": 2,
      "narration": "जब एक बहुत बड़ा star मर जाता है, तो वो सिकुड़ कर black hole बन जाता है।",
      "tts_style": "Narration",
      "media": {
        "query": "giant star collapsing into itself in a supernova explosion, dramatic cosmic debris, cinematic space scene",
        "type": "image",
        "fallback_queries": ["star collapse supernova", "dying star explosion"]
      }
    },
    {
      "id": 3,
      "narration": "Scientists ने 2019 में पहली बार black hole की असली photo ली थी।",
      "tts_style": "Inspirational",
      "media": {
        "query": "famous first real photograph of M87 black hole by Event Horizon Telescope, orange glowing ring in black void",
        "type": "image",
        "fallback_queries": ["first black hole image M87", "black hole photograph EHT"]
      },
      "emphasis_text": {
        "text": "2019 📸",
        "preset": "minimal"
      },
      "effects": {
        "ken_burns": "zoom_in"
      }
    }
  ]
}
```

### Why this plan works:
1. **Voice**: Automatic (Murf AI Miles, with Edge TTS Swara fallback)
2. **Per-scene style**: Hook = Promo, Explain = Narration, Dramatic = Inspirational
3. **BGM**: Dark/Mysterious mood matches the topic perfectly
4. **Scene 1**: AI generates a dramatic black hole with accretion disk
5. **Scene 2**: AI generates a supernova collapse scene
6. **Scene 3**: AI recreates the famous M87 image, zoom_in Ken Burns for dramatic reveal
7. **Scene 3 emphasis**: "2019 📸" in minimal preset — the key year, visually anchored at top
8. **No preferred_sources**: AI generation handles everything automatically
9. **Fallbacks**: Simpler queries for stock image fallback if AI is down
10. **Karaoke captions**: Auto-enabled for shorts — word tracking with yellow highlight
11. **Auto-fallback**: If Murf credits run out, pipeline falls back to Edge TTS automatically

---

## Transition SFX

The pipeline can add subtle transition sounds (woosh + light impact) at scene boundaries.

- **Default: OFF** — must be explicitly enabled with `"transition_sfx": true` in metadata
- When enabled, a subtle woosh + light impact plays at every scene transition
- Use it when: action/dramatic/epic topics where transition sounds add energy
- Skip it when: calm/educational/minimal topics where silence is better

```json
"metadata": {
  "transition_sfx": true
}
```

---

## Emphasis Text (On-Screen Visual Anchor)

The pipeline overlays **emphasis text with a background box** at the top of the frame. This is NOT a caption — it's a visual anchor that highlights the key phrase being discussed.

### RULES (CRITICAL):
1. **Up to ~40 characters total.** Just write the text — the pipeline **auto-splits** into two lines if it's too wide. No need to manually split.
   - Good: `"NEPTUNE MEIN DIAMONDS 💎 KI BARISH 🌧️"` (auto-splits into 2 lines)
   - Good: `"10,000 KG!"`, `"5,500°C"`, `"DIAMOND 💎"` (fits on 1 line)
   - Bad: `"Scientists Ka Estimate Hai Ki Neptune Par"` (way too long, not punchy)
2. **ALWAYS use on scene 1** with `"colourful"` preset (hook scene, thumbnail). Optional on 1-2 more scenes with `"minimal"`.
3. **Max 2-3 emphasis texts per video.** NOT every scene.
4. **What deserves emphasis:**
   - Key phrases: `"NEPTUNE MEIN DIAMONDS 💎"`, `"BLACK HOLE ⚫"`
   - Shocking numbers: `"10,000 KG!"`, `"5,500°C"`, `"$1,000,000"`
   - Short punchy facts: `"DIAMOND KI BARISH 🌧️"`
5. **What does NOT deserve emphasis:**
   - Generic words: "Facts", "Science", "Space" (too vague)
   - Full sentences (that's what captions are for)
6. **Default preset is `"minimal"`** — black bg box + white text. Works on any background.

### Presets:

| Preset | Look | Best for |
|--------|------|----------|
| `"colourful"` | Red bg (line 1) + cyan bg (line 2), 72% opacity | **Scene 1 / thumbnails** — maximum visual impact |
| `"minimal"` (default) | Black bg box (100% opacity) + white text | Inner scenes — clean, versatile |
| `"black-and-white"` | No bg box, white text with black stroke only | When bg box feels too heavy |

**Scene 1 tip:** Always use `"colourful"` preset on scene 1 — it creates the best thumbnail and hooks viewers immediately.

### Scene 1 example (colourful, auto-splits into 2 lines):
```json
{
  "id": 1,
  "narration": "...",
  "emphasis_text": {
    "text": "NEPTUNE MEIN DIAMONDS 💎 KI BARISH 🌧️",
    "preset": "colourful"
  },
  "media": { ... }
}
```

### Inner scene example (minimal, single line):
```json
{
  "id": 3,
  "narration": "...",
  "emphasis_text": {
    "text": "10,000 KG!"
  },
  "media": { ... }
}
```

### When in doubt: `"colourful"` for scene 1, `"minimal"` for inner scenes.

---

## Captions

The pipeline automatically renders **bold captions** on every scene. Three styles available:

| Style | Default for | Description |
|-------|-------------|-------------|
| `"karaoke"` | Shorts | Word tracking — active word highlighted in accent color as TTS reads it. Bold, 3-word chunks. |
| `"hormozi"` | — | Key word highlight per chunk (fixed, doesn't move). Punchy, editorial feel. |
| `"dynamic"` | — | Phrase pop-ups — 4-word chunks, all white. Legacy style. |
| `"static"` | Landscape | Full narration text overlay for entire scene. |

**Karaoke is the default for shorts.** No config needed — it just works.

### Optional overrides (in metadata):
- `"caption_style": "hormozi"` — key word highlight per chunk (numbers, English words, important nouns)
- `"caption_style": "dynamic"` — switch to legacy phrase pop-ups
- `"caption_highlight": "#FF6B6B"` — soft red accent (default: yellow `#FFD700`)

Use soft red for dramatic/danger topics (volcanoes, black holes, war).
Use default yellow for everything else — it's the most versatile.

---

## Execution

### Step 1: Generate the scene plan JSON
Use any LLM (Claude, GPT, etc.) with these instructions to generate a `scene_plan.json` file.

### Step 2: Place the JSON file anywhere accessible

### Step 3: Run the pipeline
From the `pipeline/` folder:

```bash
cd pipeline
python -c "from pipeline import generate_video_from_json; generate_video_from_json('path/to/scene_plan.json', 'output_name.mp4')"
```

**Examples:**
```bash
# Scene plan in the videos folder
python -c "from pipeline import generate_video_from_json; generate_video_from_json('../videos/venus_din_short/scene_plan.json', 'venus_din_short.mp4')"

# Scene plan in the same folder
python -c "from pipeline import generate_video_from_json; generate_video_from_json('scene_plan.json', 'my_video.mp4')"
```

The output video will be saved to `pipeline/output/<output_name>.mp4`

### What the pipeline does automatically:
1. Generates TTS audio for each scene (Murf AI primary, Edge TTS fallback)
2. Generates AI images via Pollinations (falls back to stock if needed)
3. Applies Ken Burns effects, blur fill, captions
4. Matches BGM by mood, applies audio ducking
5. Stitches everything with crossfade transitions
6. Exports final video

---

## Common Mistakes to Avoid

| Mistake | Problem | Fix |
|---------|---------|-----|
| Generic queries | Returns irrelevant images | Be specific, add context |
| Filler words in queries | Hurts search accuracy | Use nouns only, no adjectives |
| Wrong source for topic | Missing results | Match source to content type, or leave unset |
| Too many scenes | Rushed, no time per scene | Fewer scenes, more depth |
| Video for diagrams | Hard to see details | Use image for technical content |
| No fallback queries | Fails if primary query misses | Always add 1-2 fallbacks |
| Mismatched language/voice | Audio sounds wrong | Ensure voice matches narration language |
| Changing BGM every scene | Sounds jarring and unprofessional | One mood per video (or per major segment) |
| BGM too loud | Drowns out narration | Keep bgm_volume at 0.10-0.15 |
| Happy music for dark topic | Tonal mismatch ruins the video | Match bgm_mood to video content |
| Emphasis text on every scene | Overwhelming, kills impact | 1-3 per video, always on scene 1 |
| Emphasis text too long | Doesn't fit, looks cluttered | ~40 chars max. Split to 2 lines if needed |
| Generic emphasis words | No impact ("Facts", "Space") | Use specific nouns/numbers ("5,500°C", "DIAMOND 💎") |
| Skipping emphasis on scene 1 | Misses hook/thumbnail opportunity | Scene 1 = hook = always add emphasis |
