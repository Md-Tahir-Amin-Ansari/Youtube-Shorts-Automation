# Scene Plan — Full Worked Example

See [LLM_INSTRUCTIONS.md](LLM_INSTRUCTIONS.md) for writing rules and [SCENE_PLAN_SCHEMA.md](SCENE_PLAN_SCHEMA.md) for the field reference.

---

## Prompt

> "Make a short video explaining black holes in Hindi"

## Generated Scene Plan

```json
{
  "metadata": {
    "title": "Black Holes Explained",
    "duration_target": 25,
    "language": "hindi",
    "format": "short",
    "bgm_mood": ["Dark", "Mysterious", "Tense", "Epic", "Focus"],
    "bgm_volume": 0.12,
    "caption_highlight": "#FF6B6B",
    "youtube_title": "Black Hole Mein Kya Hota Hai? ⚫ | #shorts #space #blackhole",
    "youtube_description": "Black hole space mein sabse mysterious cheez hai — light bhi escape nahi kar sakti! #shorts #space #blackhole #science #facts"
  },
  "scenes": [
    {
      "id": 1,
      "narration": "दोस्तों, space में एक ऐसी जगह है जहां gravity इतनी powerful है कि light भी escape नहीं कर सकती!",
      "tts_style": "Promo",
      "media": {
        "query": "massive black hole in deep space with glowing accretion disk, photorealistic, cinematic dark background with stars",
        "type": "image",
        "fallback_queries": ["black hole space visualization", "event horizon"]
      },
      "emphasis_text": {
        "text": "BLACK HOLE ⚫",
        "preset": "colourful"
      },
      "effects": {
        "ken_burns": "zoom_in",
        "transition": "crossfade"
      }
    },
    {
      "id": 2,
      "narration": "जब कोई बहुत बड़ा तारा मर जाता है, तो वो सिकुड़ कर black hole बन जाता है।",
      "tts_style": "Conversational",
      "media": {
        "query": "giant star collapsing into itself in a supernova explosion, dramatic cosmic debris, cinematic space scene",
        "type": "image",
        "fallback_queries": ["star collapse supernova", "dying star explosion"]
      },
      "effects": {
        "ken_burns": "zoom_out",
        "transition": "crossfade"
      }
    },
    {
      "id": 3,
      "narration": "Scientists ने 2019 में पहली बार black hole की असली photo ली — और वो दिखने में ऐसी थी!",
      "tts_style": "Inspirational",
      "media": {
        "query": "famous first real photograph of M87 black hole, orange glowing ring in black void, Event Horizon Telescope image",
        "type": "image",
        "fallback_queries": ["first black hole image M87", "black hole photograph EHT"]
      },
      "emphasis_text": {
        "text": "FIRST PHOTO 2019! 📸",
        "preset": "minimal"
      },
      "effects": {
        "ken_burns": "zoom_in",
        "transition": "crossfade"
      }
    },
    {
      "id": 4,
      "narration": "इतनी ताकत कि time भी slow हो जाता है इसके पास! Follow करो ऐसे और crazy facts के लिए।",
      "tts_style": "Promo",
      "media": {
        "query": "warped spacetime visualization around black hole, bending light and distorted stars, cinematic sci-fi",
        "type": "image",
        "fallback_queries": ["spacetime warp black hole", "gravitational lensing"]
      },
      "effects": {
        "ken_burns": "pan_right",
        "transition": "crossfade"
      }
    }
  ]
}
```

## Why This Plan Works

| # | Point |
|---|-------|
| 1 | **Devanagari narration** with natural English words mixed in |
| 2 | **4 scenes, ~320 chars total** → lands ~25-28s after TTS + silence trim |
| 3 | **Voice**: Automatic (Murf Miles primary, Edge TTS Swara fallback) |
| 4 | **Per-scene style**: Hook=Promo → Explain=Conversational → Dramatic=Inspirational → CTA=Promo |
| 5 | **BGM**: Dark/Mysterious mood matches black holes perfectly |
| 6 | **Emphasis**: Scene 1 "colourful" for thumbnail, scene 3 "minimal" for the key fact |
| 7 | **caption_highlight**: Soft red (#FF6B6B) for dramatic topic |
| 8 | **AI image prompts**: Descriptive + cinematic, with simpler fallbacks |
| 9 | **No preferred_sources**: Default AI gen cascade handles everything |
| 10 | **Karaoke captions**: Auto-enabled for shorts |

## Character Count Breakdown

| Scene | Chars | Notes |
|-------|-------|-------|
| 1 | ~88 | Hook — grabs attention |
| 2 | ~72 | Explanation — how they form |
| 3 | ~78 | Key fact — first photo |
| 4 | ~80 | Time warp + CTA |
| **Total** | **~318** | Under 350 limit for 30s short |
