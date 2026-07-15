# Moving to High-Retention Dynamic Captions

## The Strategy
Transition from static per-scene captions to dynamic, word-level "Pop-Up" captions to increase viewer retention on science-based Shorts content.

## Key Principles:
1. **Script vs. Caption Separation**:
   - **Narration (TTS)**: Full, grammatically correct sentences for natural voice flow.
   - **Captions (Visual)**: Emphasis-focused. Only 1-3 critical words on screen at a time.
   - *Example*: 
     - TTS: "This massive golden asteroid is worth 10 quintillion dollars!"
     - Captions: [GOLDEN] -> [ASTEROID] -> [$10 QUINTILLION]

2. **The "Pop" Animation**:
   - Each word/phrase appears with a quick "Scale-In" effect (e.g., scale 0.8 to 1.1 in 0.1s).
   - Use high-contrast fonts (e.g., Arial Black, Montserrat Bold) with a black stroke (outline) and subtle drop shadow.

3. **Keyword Color Mapping**:
   - **Numbers/Values**: Green (#00FF00)
   - **Action/Shock**: Red (#FF0000)
   - **Primary Subject**: Yellow (#FFFF00)
   - **General**: White (#FFFFFF)

## Technical Workflow:
1. **Extract Word-Offsets**: Use `edge-tts` metadata to acquire precise millisecond timestamps for every word in the generated MP3.
2. **The Loop Engine**:
   - Iterate through the timestamps.
   - Create a MoviePy `TextClip` for each segment.
   - Apply a custom `resize` function factor that varies based on the clip's local time.
3. **Composite Overlay**: Use `CompositeVideoClip` to layer the "Stream of Words" over the final B-roll + BGM mix.
