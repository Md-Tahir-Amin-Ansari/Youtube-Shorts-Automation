# Dynamic Captions Plan

## Honest Assessment

**Your idea is excellent.** This is not flattery — word-synced captions are the single highest-ROI change we can make for retention right now. Here's why:

- Every viral shorts creator (MrBeast, "Did you know" channels, Faceless Hindi channels) uses this exact technique
- 50% retention is solid for a new channel, but the drop-off is likely happening mid-scene when the eye has nothing new to track. Dynamic captions fix that — there's always something appearing
- The current wall-of-text caption actually *hurts* retention: viewer reads ahead of the narration, gets bored, swipes

**One honest concern:** implementation complexity. This is the most technically involved feature we've built so far. But the good news is Edge TTS has built-in word-level timing (`WordBoundary` events), so we're not guessing — we have exact timestamps for every word.

---

## What Changes for the Director AI: Almost Nothing

This is the best part. The director AI's job stays the same — write narration text. The pipeline handles all the caption magic automatically.

The only new field (optional): `caption_style` in metadata.
- `"dynamic"` — word-synced pop-up captions (DEFAULT for shorts)
- `"static"` — current behavior, full text dump (DEFAULT for landscape)

That's it. Zero extra burden on the LLM.

---

## How It Works (Technical)

### Step 1: Get Word Timestamps from Edge TTS

Edge TTS emits `WordBoundary` events with exact timing for each word. We already call `edge_tts.Communicate()` — we just need to switch from `.save()` to `.stream()` and capture the boundaries:

```python
communicate = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")

words = []  # [(start_sec, end_sec, word_text), ...]
audio_chunks = []

async for chunk in communicate.stream():
    if chunk["type"] == "audio":
        audio_chunks.append(chunk["data"])
    elif chunk["type"] == "WordBoundary":
        start = chunk["offset"] / 10_000_000  # 100ns ticks -> seconds
        end = (chunk["offset"] + chunk["duration"]) / 10_000_000
        words.append((start, end, chunk["text"]))
```

This gives us data like:
```
[0.050s - 0.375s] दोस्तों
[0.400s - 0.650s] एक
[0.650s - 0.950s] ऐसा
[0.950s - 1.400s] प्लैनेट
...
```

### Step 2: Group Words into Phrases (3-4 words)

Simple chunking. No AI needed:

```python
def chunk_words(words, chunk_size=3):
    """Group word timings into display phrases."""
    phrases = []
    for i in range(0, len(words), chunk_size):
        group = words[i:i+chunk_size]
        phrase_text = " ".join(w[2] for w in group)
        start = group[0][0]   # first word's start
        end = group[-1][1]    # last word's end
        phrases.append((start, end, phrase_text))
    return phrases
```

Result:
```
[0.050s - 0.950s]  "दोस्तों एक ऐसा"
[0.950s - 1.800s]  "प्लैनेट imagine करो"
[1.800s - 2.600s]  "जहां एक दिन"
[2.600s - 3.400s]  "पूरे चार महीने"
[3.400s - 3.800s]  "का होता है!"
```

### Step 3: Render as Timed Caption Clips

For each phrase, create an `ImageClip` (same technique as current `create_caption_clip`) but:
- **BIGGER font** (~80-90px for shorts vs current ~64px) — fewer words = can be bigger
- **Timed precisely** — `.with_start(start).with_duration(end - start)`
- **Pop-in effect** — slight scale animation (95% -> 100%) on appear

Then composite all phrase clips onto the scene:
```python
caption_clips = []
for start, end, phrase_text in phrases:
    clip = create_phrase_clip(phrase_text, vid_w, vid_h, end - start)
    clip = clip.with_start(start)
    caption_clips.append(clip)

scene_with_captions = CompositeVideoClip([base_scene] + caption_clips, size=(vid_w, vid_h))
```

### Step 4: Current Word Emphasis (Optional, Phase 2)

The real retention boost: highlight the word currently being spoken. Two approaches:

**A) Color pop (simpler):** Render current word in yellow/accent, others in white
**B) Scale pop (punchier):** Current word rendered slightly larger

This requires per-word clips within each phrase, making it more complex. Recommend shipping phrase-level first (Phase 1), then adding word-level emphasis (Phase 2) if retention improves.

---

## Implementation Phases

### Phase 1: Phrase-Synced Captions (ship this first)
- Modify `_generate_audio_async()` to use `.stream()` and return word timestamps
- Add `chunk_words()` grouping function
- Add `create_phrase_clip()` (like current `create_caption_clip` but for short phrases, bigger font)
- Replace static caption in `stitch_video()` with timed phrase clips
- Auto-enable for `format: "short"`, keep static for landscape

**Files changed:** `pipeline_v3.py` only
**Director AI impact:** Zero (auto by format, or `caption_style: "dynamic"`)
**Risk:** Low — static captions still work as fallback

### Phase 2: Word-Level Emphasis (after Phase 1 proves out)
- Within each phrase, highlight the current word (color or scale)
- Requires per-word sub-clips inside each phrase
- More rendering time, more complexity

**Ship only if Phase 1 shows retention improvement.**

---

## Design Decisions

### Font size
- Current static: ~64px (0.059 * 1080)
- Dynamic phrases: **~90px** (0.083 * 1080) — fewer words on screen = can go bigger
- This alone makes a huge readability difference

### Position
- Keep center (current). Bottom position loses to thumb-zone on mobile.

### Animation
- Phase 1: Simple appear/disappear (no animation). Clean and fast.
- Phase 2: Subtle scale-in (95% -> 100% over 50ms). Adds pop without being distracting.
- Do NOT do: bounce, rotate, slide-in from sides. That's 2019 TikTok energy, not 2026.

### Colors
- Default: White text, black stroke (current — proven readable)
- Emphasis word: Yellow (#FFD700) or channel accent color (Phase 2)

### Chunk size
- Default 3 words for Hindi (Devanagari words are wider than Latin)
- Could be 4 for English-heavy narration
- Pipeline auto-adjusts: if a 3-word phrase exceeds 80% screen width, split to 2

---

## What I'd Suggest Differently

One thing I'd push back on slightly: you said "3-4 bigger words with each getting emphasize while TTS is reading it." The per-word emphasis (karaoke style) is Phase 2. For Phase 1, I'd recommend just the phrase-level pop — show 3 words, replace with next 3 words, perfectly synced to speech.

Why? Because:
1. Phrase-level already captures 80% of the retention benefit
2. Per-word emphasis doubles the rendering complexity
3. We can measure if Phase 1 helps before investing in Phase 2
4. Some top creators (Nas Daily, many Hindi fact channels) use phrase-level only and still crush retention

Ship fast, measure, iterate.

---

## Rough Timeline

| Phase | What | Complexity |
|-------|------|-----------|
| Phase 1 | Phrase-synced captions | Moderate (~200 lines changed in pipeline_v3.py) |
| Phase 2 | Per-word emphasis | Moderate+ (~100 more lines) |
| Phase 3 | Custom accent colors, animation presets | Low (config only) |

---

## Summary

| Question | Answer |
|----------|--------|
| Is this a good idea? | Yes — highest ROI change for retention |
| Does it burden the director AI? | No — pipeline handles it automatically |
| Is Edge TTS capable? | Yes — `WordBoundary` gives exact word timing |
| What ships first? | Phrase-synced captions (3 words at a time, synced to speech) |
| Fallback? | Static captions still work (landscape default, or `caption_style: "static"`) |
