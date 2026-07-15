"""
Pipeline configuration — constants, paths, and format presets.
"""

import os

# =============================================================================
# PATHS
# =============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
MEDIA_DIR = os.path.join(OUTPUT_DIR, "media")
AUDIO_DIR = os.path.join(OUTPUT_DIR, "audio")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
BGM_DIR = os.path.join(ASSETS_DIR, "bgm")
SFX_DIR = os.path.join(ASSETS_DIR, "sfx")

# =============================================================================
# FORMAT PRESETS
# =============================================================================
FORMAT_PRESETS = {
    "short": (1080, 1920),      # 9:16 portrait (YT Shorts, Reels, TikTok)
    "landscape": (1920, 1080),  # 16:9 (regular YouTube)
}

# =============================================================================
# VISUAL EFFECTS
# =============================================================================
DEFAULT_TRANSITION = "crossfade"
TRANSITION_DURATION = 0.5
KEN_BURNS_SCALE = 0.08  # 8% zoom range
KEN_BURNS_OPTIONS = ["zoom_in", "zoom_out", "pan_left", "pan_right"]
BLUR_RADIUS = 30  # Gaussian blur radius for background fill

# =============================================================================
# PACING PRESETS (auto-applied based on metadata.format)
# =============================================================================
SHORTS_DEFAULTS = {
    "tts_rate": "+20%",
    "trim_silence": True,
    "caption_style": "karaoke",
}
LANDSCAPE_DEFAULTS = {
    "tts_rate": "+0%",
    "trim_silence": False,
    "caption_style": "static",
}

# =============================================================================
# CAPTION SETTINGS
# =============================================================================
# Static captions (landscape default)
CAPTION_FONT_PRIMARY = "mangalb.ttf"     # Mangal Bold (Hindi/Devanagari support)
CAPTION_FONT_FALLBACK = "arialbd.ttf"    # Arial Bold (Latin fallback)
CAPTION_COLOR = (255, 255, 255)          # White text
CAPTION_STROKE_COLOR = (0, 0, 0)         # Black outline
CAPTION_STROKE_WIDTH = 4                 # Outline thickness in pixels
CAPTION_PADDING = 40                     # Padding from screen edges in pixels
CAPTION_POSITION = "center"              # "center" or "bottom"

# Dynamic captions (phrase-synced pop-ups for shorts)
DYNAMIC_CAPTION_FONT_SCALE = 0.085  # Bigger font (fewer words on screen)
DYNAMIC_CAPTION_CHUNK_SIZE = 4      # Max words per phrase
CAPTION_PRE_ROLL = 0.1              # Show text 100ms before speech (feels synced)
CAPTION_PAUSE_THRESHOLD = 0.15      # Seconds gap between words = natural break point

# Karaoke captions (default for shorts — word tracking with accent color)
KARAOKE_FONT = "mangalb.ttf"  # Mangal Bold (Devanagari support — Arial Black can't render Hindi)
KARAOKE_FONT_SIZE = 85             # px (OBSERVATION.MD tuned)
KARAOKE_Y_POSITION = 1200          # px from top (OBSERVATION.MD tuned)
KARAOKE_NORMAL_COLOR = (255, 255, 255)    # White
KARAOKE_HIGHLIGHT_COLOR = (255, 215, 0)   # Yellow (#FFD700) default
KARAOKE_STROKE_WIDTH = 9           # Thick stroke for readability
KARAOKE_STROKE_COLOR = (0, 0, 0)   # Black outline
KARAOKE_CHUNK_SIZE = 3             # Max words per phrase

# =============================================================================
# EMPHASIS TEXT SETTINGS
# =============================================================================
EMPHASIS_FONT = "C:/Windows/Fonts/ariblk.ttf"  # Arial Black
EMPHASIS_FONT_SIZE = 59            # px (OBSERVATION.MD tuned)
EMPHASIS_STROKE_WIDTH = 7          # px
EMPHASIS_STROKE_COLOR = "#000000"
EMPHASIS_TEXT_COLOR = "#ffffff"
EMPHASIS_Y1 = 240                  # y position for emphasis line 1 (clamped to 3:4 thumb top)
EMPHASIS_Y2 = 352                  # y position for emphasis line 2 (zero gap with line 1)
EMPHASIS_BG_COLOR = "#000000"      # Default bg: black
EMPHASIS_BG_OPACITY = 255          # 100% opacity (0-255)
EMPHASIS_BG_CORNER_RADIUS = 30     # Rounded corners
EMPHASIS_BG_PADDING_X = 30         # Horizontal padding inside box
EMPHASIS_BG_PADDING_Y = 16         # Vertical padding inside box

# =============================================================================
# AUDIO DUCKING & LEVELING
# =============================================================================
DUCK_VOLUME = 0.08      # BGM volume during narration
GAP_VOLUME = 0.25       # BGM volume during silence gaps
DUCK_ATTACK = 0.3       # Seconds to duck down when speech starts
DUCK_RELEASE = 0.5      # Seconds to rise when speech stops
SPEECH_THRESHOLD = 0.01  # RMS threshold to detect speech vs silence
DUCK_WINDOW = 0.05      # Analysis window size in seconds (50ms)

# Professional Leveling Constants
BGM_TARGET_RMS = -20.0       # Perceived loudness level for all background tracks
BGM_COMP_THRESHOLD = -18.0   # Tame peaks that exceed this level
BGM_COMP_RATIO = 2.5         # Gentle 2.5:1 compression ratio
BGM_COMP_ATTACK = 0.04       # 40ms attack (catch energetic hooks quickly)
BGM_COMP_RELEASE = 0.15      # 150ms release (natural decay)

# =============================================================================
# BGM CATALOG
# =============================================================================
BGM_CATALOG_PATH = os.path.join(ASSETS_DIR, "bgm_catalog.json")

# =============================================================================
# YOUTUBE SETTINGS
# =============================================================================
YOUTUBE_PLAYLIST_ID = os.getenv("YOUTUBE_PLAYLIST_ID", "")

# =============================================================================
# MURF AI TTS
# =============================================================================
MURF_VOICE = "en-US-miles"              # Hardcoded — always Miles
MURF_DEFAULT_STYLE = "Promo"            # Default style for all scenes
MURF_DEFAULT_LOCALE = "hi-IN"           # multiNativeLocale for Hinglish
EDGE_FALLBACK_VOICE = "hi-IN-SwaraNeural"  # Auto-fallback voice
