# LLM Instructions for Video Generation

This document explains how an LLM should generate video scene plans. For the full JSON schema and field reference, see [SCENE_PLAN_SCHEMA.md](SCENE_PLAN_SCHEMA.md). For a complete worked example, see [SCENE_PLAN_EXAMPLE.md](SCENE_PLAN_EXAMPLE.md).

```
User Prompt -> LLM generates Scene Plan (JSON) -> Pipeline executes -> Video
```

---

## NARRATION SCRIPT RULE (CRITICAL — READ FIRST)

**ALL Hindi/Hinglish narration MUST be written in Devanagari script.** Common English words stay in English.

- CORRECT: `"दोस्तों, एक ऐसा प्लैनेट imagine करो जहां एक दिन पूरे चार महीने का होता है!"`
- WRONG: `"Dostoon, ek aisa planet imagine karo jahan ek din poore chaar mahine ka hota hai!"`
- **Roman transliteration (Hinglish in English letters) is NEVER acceptable for narration.**

---

## Hinglish Balance Guide (CRITICAL)

Our audience is 30-50 year old Indian men. The test: **would a chai stall uncle say this word in casual conversation?**

| Tier | Rule | Examples |
|------|------|----------|
| **Green - USE freely** | English words every Indian uses daily | like, comment, follow, subscribe, share, crazy, fast, slow, heavy, size, imagine, facts, number, temperature |
| **Green - USE freely** | Simple Hindi everyone knows | दोस्तों, बड़ा, छोटा, ठंडा, गरम, तारा, दिन, साल, चक्कर, उल्टा, मतलब, सबसे, पूरा, सिर्फ, अजीब |
| **Yellow - USE with "यानी" explainer** | Known but not everyday | planet, star, galaxy, rotate, surface → OK with context ("वीनस, यानी शुक्र ग्रह") |
| **Red - NEVER use** | Academic English | collapse, massive, intervention, insanely, dense, simultaneously, approximately |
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

**Good**: "यह इतना slow घूमता है कि इसका एक दिन 243 अर्थ days का होता है!"
**Bad**: "जब कोई massive तारा die करता है, तो वो collapse होकर insanely छोटा हो जाता है!"
**Fixed**: "जब कोई बहुत बड़ा तारा मर जाता है, तो वो सिकुड़ कर बेहद छोटा हो जाता है!"

---

## Scene Duration & Pacing

| Video Length | Scenes | Total Narration Chars |
|-------------|--------|----------------------|
| **~25-30s short** | 4 scenes | **≤ 350 characters** |
| **~45s short** | 5-6 scenes | **≤ 500 characters** |
| **60s short** | 6-10 scenes | ≤ 650 characters |
| **3 min landscape** | 15-25 scenes | — |

**TTS Duration Rule of Thumb (Hindi/Hinglish, Murf Miles at +20% rate):**
- ~7-8 seconds of audio per 80-90 characters of narration
- A 4-scene short with ~80 chars/scene ≈ 28-32s raw → ~25-28s after silence trim
- **If in doubt, shorter is better — punchy > wordy**

---

## Writing Good Narration

### DO:
- Write conversational, clear sentences
- Keep sentences short (1-2 lines)
- End with the mandatory CTA: `"ऐसे और facts के लिए Like और subscribe करो get science facts को!"`
- **Include 2-3 "Further Reading" links** in the `youtube_description` for educational value.
- ~80-90 characters per scene narration

### DON'T:
- Use complex jargon without explanation
- Write very long sentences
- Include text that references visuals ("as you can see...")

---

## TTS Pronunciation & Script Rules (CRITICAL)

To ensure the TTS (Murf/Edge) handles pronunciation correctly, follow these refined script rules:

1. **Hindi Proper Nouns/Phrases**: **ALWAYS** use Devanagari.
   - Example: `जय हिन्द`, `भारत`, `इसरो` (when referring to the name in Hindi).
2. **English Proper Nouns**: Keep in **ROMAN** script.
   - Example: `North Star`, `Polaris`, `Venus`, `Jupiter`.
3. **Abbreviations (Acronyms)**: **ALWAYS** use Devanagari. They must be pronounced phonetically in Hindi.
   - Example: `इसरो` (ISRO), `नासा` (NASA), `ईएसए` (ESA).
4. **Common Daily English**: Keep in **ROMAN** script (as per the Chai Stall Uncle test).
   - Example: `like`, `subscribe`, `imagine`, `facts`, `temperature`.

| Type | Correct | Wrong |
|------|---------|-------|
| Hindi Phrase | `जय हिन्द` | `Jai Hind` |
| English Name | `North Star` | `नार्थ स्टार` |
| Abbreviation | `इसरो` | `ISRO` |
| Common Verb | `subscribe` | `सब्सक्राइब` |

---

## Writing Good Media Queries (Leveraging GPT Image 2)

We use the **`gpt-image-2`** model for high-performance, photorealistic image generation. It excels at natural language understanding and text rendering.

### Prompting Framework
Structure your queries using this order (the first 50 words carry the most weight):
1. **Scene / Background**: Establish the environment first.
2. **Subject**: The primary focal point.
3. **Key Details**: Actions, poses, specific objects.
4. **Lighting/Style**: Be concrete (e.g., "warm golden-hour light").
5. **Constraints**: Aspect ratio (9:16 for shorts).

**Example**: `"A cinematic wide shot of the Kerala coastline at sunset, golden-hour light hitting the Monazite sands, photorealistic 35mm film style, 8k resolution, 9:16 aspect ratio."`

### Best Practices
- **Photorealism**: Use terms like `"photorealistic"`, `"taken on a real camera"`, or `"35mm film photography"`. Mention textures like `"skin pores"` or `"fabric weave"` for close-ups.
- **Text Rendering**: If you need text in an image, put it in **"QUOTES"** or **ALL CAPS** (e.g., `"a neon sign saying 'INDIA'"`).
- **Specificity**: Avoid vague words like "beautiful". Use `"cinematic lighting"`, `"dramatic shadows"`, or `"high-contrast"`.
- **Negative Prompting**: If needed, specify `"no text overlay, no watermarks"`.
- **Fallbacks**: Always add 1-2 simpler fallback queries for safety.

---

## Emphasis Text Quick Rules

> [!CAUTION]
> **NEVER add emojis in emphasis text.** This will cause the rendering pipeline to CRASH. Keep emphasis text to alphanumeric characters and basic punctuation only.

1. **~40 chars max.** Pipeline auto-splits into 2 lines if needed.
2. **ALWAYS on scene 1** with `"colourful"` preset (hook/thumbnail).
3. **Max 2-3 per video.** Inner scenes use `"minimal"` preset.
4. Use shocking numbers or key phrases: `"10,000 KG!"`, `"DIAMOND"`, `"5,500 C"`
5. NOT generic words ("Facts", "Space") or full sentences.

---

## BGM Quick Rules

1. Set `bgm_mood` in metadata — **5 moods ordered by importance**.
2. **ONE mood per short video.** Don't change BGM every scene.
3. Keep `bgm_volume` at 0.10-0.15 (ducking handles the rest).
4. Match mood to content (dark topic = dark music, not happy).

Available moods: `Happy`, `Sad`, `Angry`, `Calm`, `Energetic`, `Romantic`, `Dark`, `Melancholic`, `Euphoric`, `Groovy`, `Focus`, `Tense`, `Epic`, `Lazy`, `Dreamy`, `Scary`, `Mysterious`, `Bright`

---

## Voice Style (`tts_style`) Rule

**For shorts: use ONE `tts_style` for the entire video. Do not switch between scenes.**

Switching styles mid-short sounds jarring — the video is too short for the change to feel natural. Pick one and stick with it:

| Style | When to use |
|-------|-------------|
| `Promo` (default) | Most shorts — energetic, punchy. Use this when in doubt. |
| `Conversational` | Softer/warmer topics — stories, relatable everyday facts |

If `tts_style` is omitted entirely, the pipeline defaults to `Promo` — which is the correct behavior for most shorts.

**For long-form (landscape)**: switching is acceptable across major segments.

---

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Non-integer scene IDs (e.g. 1.5) | **Use whole numbers (1, 2, 3...) only** |
| Roman Hinglish narration | **Devanagari script always** |
| Too many scenes / too long | 4 scenes, ≤350 chars for 30s short |
| Switching tts_style every scene | ONE style per short — Promo or Conversational |
| Generic media queries | Be descriptive + cinematic |
| No fallback queries | Always add 1-2 |
| Emphasis on every scene | 1-3 max, always on scene 1 |
| BGM too loud / changing every scene | 0.10-0.15, one mood per short |
| Happy music for dark topic | Match bgm_mood to content |
| Skipping emphasis on scene 1 | Scene 1 = hook = always add emphasis |

---

For the full JSON schema, field reference, and all options → [SCENE_PLAN_SCHEMA.md](SCENE_PLAN_SCHEMA.md)
For a complete worked example → [SCENE_PLAN_EXAMPLE.md](SCENE_PLAN_EXAMPLE.md)
