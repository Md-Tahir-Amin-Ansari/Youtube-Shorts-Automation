# 🔊 Project: Automated SFX Integration (The "Acoustic Omnissiah")

## 1. Executive Summary
The goal is to move from "Narrated Slideshows" to "Immersive Cinematic Experiences." For our "Curious Uncle" audience, sound is the most powerful psychological hook. By synchronizing impactful sound effects (SFX) with specific keywords in the narration, we increase the perceived production value and audience retention.

## 2. Core Architecture: The "SFX Trigger" Loop

The system will operate in three distinct phases during the `generate_video` process:

### Phase A: Keyword Extraction
As the LLM generates the `scene_plan.json`, or as the pipeline parses it, the system will scan the `narration` text for "Impact Keywords."
- **Examples**: *Dhamaka* (Explosion), *Bijli* (Lightning), *Sannata* (Silence), *Space*, *Underwater*.

### Phase B: The SFX Catalog (Mapping)
We will maintain a `sfx_catalog.json` that maps keywords to file paths in `assets/sfx/`.
```json
{
  "boom": ["explosion_deep.wav", "distant_blast.wav"],
  "lightning": ["thunder_crack.wav"],
  "whoosh": ["clean_swoosh.wav"],
  "glitch": ["data_static.wav"]
}
```

### Phase C: Temporal Alignment
Using the word-level timestamps (which we will get from the captioning engine), the pipeline will layer the SFX audio on top of the narration and BGM at the exact millisecond the word is spoken.

---

## 3. Technical Implementation Details

### 1. Keyword Mapping Logic
We won't just look for exact matches. We will use **Levenstein distance** or **Stemming** to catch variations:
- Trigger: `Dhamaka` -> Match: `Dhamake`, `Dhamako`.
- Trigger: `Space` -> Match: `Antariksh`.

### 2. Audio Layering & ducking
- **Audio Ducking**: When an SFX plays, the BGM volume will "micro-duck" (drop by 10-20%) for a split second to make the SFX "pop."
- **Stereo Panning**: For wide scenes (Landscape), we can randomly pan SFX slightly left or right (20%) to create a 3D soundstage.

### 3. File Structure
```text
/assets/sfx/
  ├── impacts/
  │    └── boom_01.wav
  ├── nature/
  │    └── wind_ambience.wav
  └── cinematic/
       └── riser_hit.wav
```

---

## 4. Integration with `pipeline_v3`

We will add a new step in `generate_video`:
1. `generate_scene_audio()` (TTS)
2. `fetch_all_media()` (Images/Video)
3. **`layer_sfx_elements()`** (New Step)
4. `stitch_video()` (Final Render)

The `layer_sfx_elements` function will:
- Receive the audio clips from Step 1.
- Identify "Hot Zones" in the narration.
- Load the SFX using `AudioFileClip`.
- Use `CompositeAudioClip` to mix the Narration + SFX + BGM.

---

## 5. Phase 2: AI-Generated SFX (Future)
If a keyword is found but no local file exists, the machine will eventually have the capability to:
1. Call an API like **ElevenLabs Sound Effects**.
2. Download a unique SFX based on the prompt "Cinematic deep explosion in space."
3. Cache it in `assets/sfx/` for future use.

---

## 6. Success Metrics
- **Retention**: +10-15% increase in "Average Percentage Viewed" for videos with SFX.
- **Engagement**: Increase in comments mentioning the "Quality" or "Vibe" of the video.

**Status**: *Planning Phase*
**Next Action**: Create `sfx_catalog.json` and collect base 50 high-quality wav files.
