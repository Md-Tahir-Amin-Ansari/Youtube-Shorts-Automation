"""
Scene Plan Schema
=================
Defines the JSON structure that LLMs should generate for video creation.

This schema gives the LLM control over:
- Narration text and language/voice
- Scene sequence and timing
- Media queries and preferred sources
- Media type (image vs video)
- Visual effects (Ken Burns, transitions)
- Background music selection
"""

# Example scene plan that an LLM would generate:
EXAMPLE_SCENE_PLAN = {
    "metadata": {
        "title": "Solar Power Explained",
        "duration_target": 15,  # seconds
        "language": "hindi",
        # TTS provider: "auto" (Murf primary, Edge fallback), "murf", or "edge"
        # "tts_provider": "auto",
        "format": "short",  # "short" = 1080x1920 (9:16 portrait), "landscape" = 1920x1080 (16:9)
        # BGM: mood-based matching (pipeline finds best song from catalog)
        "bgm_mood": ["Bright", "Calm", "Happy", "Romantic", "Lazy"],
        "bgm_volume": 0.15,  # 0-1, default 0.15 (15%)
        # Or specify exact file: "bgm": "Hopeful - Nat Keefe.mp3"
        # Pacing overrides (optional - format defaults are usually fine):
        # "tts_rate": "+15%",         # auto "+15%" for shorts, "+0%" for landscape
        # "trim_silence": True,       # auto True for shorts, False for landscape
        # "caption_style": "karaoke", # auto "karaoke" for shorts, "static" for landscape
        #                             # options: "karaoke", "dynamic", "static"
        # "caption_highlight": "#FF6B6B",  # accent color for karaoke (default: yellow #FFD700)
        # "bgm_offset": 0,           # seconds to skip from BGM start (skip slow intros)
        # Transition SFX: subtle whoosh+impact at scene boundaries (default: off)
        # Set to true to enable — only when transition sounds improve the atmosphere
        # "transition_sfx": True,
        # YouTube upload metadata (optional, printed at end for easy copy-paste):
        "youtube_title": "Solar Power Explained | सौर ऊर्जा",
        "youtube_description": "Solar energy explained in Hindi. #shorts #science #solar",
    },
    "scenes": [
        {
            "id": 1,
            "narration": "सौर ऊर्जा सूर्य की रोशनी से बिजली बनाती है।",
            "tts_style": "Promo",   # Optional: per-scene voice style (default: Promo)
            "media": {
                "query": "solar panels field sunlight",
                "type": "video",
                "preferred_sources": ["pexels", "pixabay"],
                "fallback_queries": ["solar farm", "photovoltaic panels"]
            },
            # Optional: effects block (all have sensible defaults)
            # "effects": {
            #     "ken_burns": "random",    # random|zoom_in|zoom_out|pan_left|pan_right|none
            #     "transition": "crossfade" # crossfade|fade_black|none
            # }
        },
        {
            "id": 2,
            "narration": "सोलर पैनल में फोटोवोल्टिक सेल होते हैं।",
            "media": {
                "query": "photovoltaic cell diagram",
                "type": "image",
                "preferred_sources": ["wikimedia"],
                "fallback_queries": ["solar cell structure", "PV cell"]
            },
            # Optional: emphasis text overlay — visual anchor at top of frame
            # Auto-splits into 2 lines if text is too wide for one line
            "emphasis_text": {
                "text": "SOLAR POWER ☀️ KI TAKAT 💪",  # auto-splits if too wide
                "preset": "colourful",     # "colourful" (scene 1), "minimal" (default), "black-and-white"
                # "animation": "fade",     # optional: fade|none, default: fade
            }
        },
        {
            "id": 3,
            "narration": "यह स्वच्छ और नवीकरणीय ऊर्जा का स्रोत है।",
            "media": {
                "query": "clean energy renewable sun",
                "type": "video",
                "preferred_sources": ["pexels", "unsplash"],
                "fallback_queries": ["green energy", "sustainable power"]
            }
        }
    ]
}

# JSON Schema for validation (optional)
SCENE_PLAN_SCHEMA = {
    "type": "object",
    "required": ["metadata", "scenes"],
    "properties": {
        "metadata": {
            "type": "object",
            "required": ["title", "duration_target", "language"],
            "properties": {
                "title": {"type": "string"},
                "duration_target": {"type": "number", "minimum": 5, "maximum": 180},
                "language": {"type": "string"},
                "format": {
                    "enum": ["short", "landscape"],
                    "default": "landscape",
                    "description": "short = 1080x1920 (9:16 portrait), landscape = 1920x1080 (16:9)"
                },
                "tts_provider": {
                    "enum": ["auto", "murf", "edge"],
                    "default": "auto",
                    "description": "TTS provider strategy. auto = Murf with Edge fallback."
                },
                "bgm": {"type": "string", "description": "Direct BGM filename (legacy)"},
                "bgm_mood": {
                    "type": "array",
                    "description": "5 moods ordered by importance for BGM matching",
                    "items": {"type": "string"},
                    "minItems": 1,
                    "maxItems": 5
                },
                "bgm_volume": {"type": "number", "minimum": 0, "maximum": 1, "default": 0.15},
                "tts_rate": {
                    "type": "string",
                    "description": "TTS speech rate override (e.g. '+15%', '+0%'). Auto-set by format."
                },
                "trim_silence": {
                    "type": "boolean",
                    "description": "Trim leading/trailing TTS silence. Auto True for shorts."
                },
                "caption_style": {
                    "enum": ["karaoke", "hormozi", "dynamic", "static"],
                    "description": "Caption style. 'karaoke' = word tracking with accent color (auto for shorts). 'hormozi' = key word highlight per chunk (fixed). 'dynamic' = phrase-synced pop-ups. 'static' = full text overlay."
                },
                "caption_highlight": {
                    "type": "string",
                    "description": "Hex color for karaoke word highlight. Default '#FFD700' (yellow). Use '#FF6B6B' (soft red) for dramatic topics."
                },
                "bgm_offset": {
                    "type": "number", "minimum": 0,
                    "description": "Seconds to skip from BGM start (skip slow intros). Default 0."
                },
                "transition_sfx": {
                    "type": "boolean", "default": False,
                    "description": "Subtle whoosh+impact at scene boundaries. Default false. Set true to enable."
                },
                "youtube_title": {
                    "type": "string",
                    "description": "YouTube video title (for upload, not used in generation)"
                },
                "youtube_description": {
                    "type": "string",
                    "description": "YouTube video description (for upload, not used in generation)"
                }
            }
        },
        "scenes": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["id", "narration", "media"],
                "properties": {
                    "id": {"type": "integer"},
                    "narration": {"type": "string"},
                    "tts_style": {
                        "enum": ["Promo", "Narration", "Inspirational", "Conversational", "Calm", "Angry"],
                        "default": "Promo",
                        "description": "Per-scene voice style. Default Promo. Use Conversational/Inspirational for explain scenes."
                    },
                    "media": {
                        "type": "object",
                        "required": ["query", "type", "preferred_sources"],
                        "properties": {
                            "query": {"type": "string"},
                            "type": {"enum": ["image", "video"]},
                            "preferred_sources": {
                                "type": "array",
                                "items": {"enum": ["wikimedia", "unsplash", "google", "pexels", "pixabay", "nasa"]}
                            },
                            "fallback_queries": {
                                "type": "array",
                                "items": {"type": "string"}
                            }
                        }
                    },
                    "effects": {
                        "type": "object",
                        "properties": {
                            "ken_burns": {
                                "enum": ["random", "zoom_in", "zoom_out", "pan_left", "pan_right", "none"],
                                "default": "random"
                            },
                            "transition": {
                                "enum": ["crossfade", "fade_black", "none"],
                                "default": "crossfade"
                            }
                        }
                    },
                    "emphasis_text": {
                        "type": "object",
                        "description": "On-screen emphasis overlay at top of frame. Supports 1-2 lines with bg box.",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "Single line emphasis text (up to ~40 chars). e.g. 'NEPTUNE MEIN DIAMONDS 💎'"
                            },
                            "text_1": {
                                "type": "string",
                                "description": "First line (use with text_2 for two-line emphasis)"
                            },
                            "text_2": {
                                "type": "string",
                                "description": "Second line (optional, shown below text_1)"
                            },
                            "preset": {
                                "enum": ["minimal", "black-and-white", "colourful"],
                                "default": "minimal",
                                "description": "Style preset. 'minimal' = black bg + white text. 'black-and-white' = no bg, stroke only. 'colourful' = red/cyan bg boxes."
                            },
                            "animation": {
                                "enum": ["fade", "none"],
                                "default": "fade",
                                "description": "Entrance animation. 'fade' = 0.4s fade-in. 'none' = instant appear."
                            }
                        }
                    }
                }
            }
        }
    }
}

# Source recommendations for LLMs
SOURCE_GUIDE = """
## Source Selection Guide for LLMs

Choose sources based on content type. DEFAULT cascade order is:
wikimedia → unsplash → google (premium) → pexels → pixabay → nasa

Only specify preferred_sources if you want to OVERRIDE the default cascade.

| Content Type | Recommended Sources | Why |
|--------------|---------------------|-----|
| Scientific diagrams | wikimedia | Verified educational content (free, unlimited) |
| Space, astronomy | nasa, wikimedia | NASA has official space imagery |
| Nature, landscapes | unsplash | High-quality stock photos |
| B-roll, ambient video | pexels | Good stock video clips |
| Historical | wikimedia | Public domain historical images |
| Technology | unsplash | Modern tech imagery |
| Biology, anatomy | wikimedia | Accurate diagrams |
| Abstract concepts | unsplash | Metaphorical imagery |
| Hard-to-find specific | google | Best coverage but PREMIUM (50/month limit) |

NOTE: pexels and pixabay have inaccurate image search - use as last resort.
NOTE: google (OpenWebNinja) is PREMIUM - only 50 searches/month on free tier.

## Video Format

Set "format" in metadata:
- "short" = 1080x1920 (9:16 portrait) for YouTube Shorts, Reels, TikTok
- "landscape" = 1920x1080 (16:9) for regular YouTube

The pipeline uses blur fill for aspect ratio mismatches - no image cropping.
Images that don't match the target ratio are shown centered with a blurred
version of themselves as background.

## Effects (optional - all have sensible defaults)

Ken Burns effect is applied automatically to images (random by default).
Crossfade transitions are applied between all scenes by default.

Only specify effects if you want to override defaults:
- "ken_burns": "none" for static diagrams that shouldn't move
- "transition": "none" for hard cuts (e.g. dramatic reveals)

## Emphasis Text (optional per-scene)

Add "emphasis_text" to a scene to overlay a visual anchor at the top of frame.
- Up to ~40 characters total. Can be 1 line or split across 2 lines.
- Single line: {"text": "10,000 KG!"}
- Two lines: {"text_1": "NEPTUNE MEIN DIAMONDS 💎", "text_2": "KI BARISH 🌧️"}
- STRONGLY RECOMMENDED on scene 1 (hook/thumbnail scene).
- Use on 1-3 scenes per video. NOT every scene.
- Default preset: "minimal" (black bg box + white text).
- Presets: "colourful" (red+cyan — best for scene 1/thumbnails), "minimal" (black bg), "black-and-white" (no bg, stroke only).
- Auto-split: if text is too wide for one line, pipeline splits at word boundary into two lines.
- Use "colourful" on scene 1 for maximum thumbnail impact.

## Background Music (mood-based matching)

Set "bgm_mood" in metadata to 5 moods ordered by importance.
The pipeline scores every song in bgm_catalog.json and picks the best match.
Position matters: mood 1 = strongest signal, mood 5 = weakest.

Available moods: Happy, Sad, Angry, Calm, Energetic, Romantic, Dark,
Melancholic, Euphoric, Groovy, Focus, Tense, Epic, Lazy, Dreamy,
Scary, Mysterious, Bright

Example: "bgm_mood": ["Calm", "Dreamy", "Melancholic", "Focus", "Sad"]

Keep "bgm_volume" low (0.10-0.20) so narration stays clear.
BGM is optional - videos work fine without it.
Legacy: "bgm": "filename.mp3" still works for direct file selection.

## Media Type Selection

| Narration Type | Recommended Media |
|----------------|-------------------|
| Explaining a process | image (diagram) |
| Setting a scene | video (ambient) |
| Showing real examples | image or video |
| Abstract/emotional | video (B-roll) |

## Voice (Automatic)

TTS defaults to "auto" — Murf AI Miles (en-US, Hinglish native) with
Edge TTS Swara (hi-IN) fallback. Set metadata.tts_provider to "edge" to
use Edge for every scene in a video, or "murf" to require Murf.

Per-scene "tts_style" is the only LLM control:
Promo (default), Conversational, Inspirational, Narration, Calm, Angry
"""

if __name__ == "__main__":
    import json
    print(json.dumps(EXAMPLE_SCENE_PLAN, indent=2, ensure_ascii=False))
