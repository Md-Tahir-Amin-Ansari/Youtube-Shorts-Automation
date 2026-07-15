# TTS Research & Decisions

## Current Setup
- **Voice**: Edge TTS `hi-IN-SwaraNeural` (Female, Hindi)
- **Rate**: +15% global for shorts, +0% for landscape
- **Word timestamps**: Edge TTS WordBoundary events (100ns ticks → seconds)
- **Cost**: Free (Microsoft service)
- **Known issues**: Robotic/monotone, mispronounces English nouns (need Devanagari workaround: Venus → वीनस)

---

## Research: ElevenLabs (Feb 2025)

**Verdict: Not worth it right now.**

| Factor | Details |
|--------|---------|
| Free tier | 10,000 chars/month — **non-commercial** (can't use on YouTube) |
| Minimum paid | $5/month (Starter, 30k chars) for commercial use |
| Hindi | Supported, native Hinglish code-switching |
| Word timestamps | Yes (character-level, more granular than Edge TTS) |
| Speed control | 0.7x-1.2x only — narrower than Edge TTS |
| Quality | Noticeably better than Edge TTS |
| SSML | Not supported on newer models |
| Concurrency | 3 on Starter plan |

**Why we passed**: Non-commercial free tier is a dealbreaker. $5-22/month for pre-monetization channel isn't justified when free alternatives exist. Speed range too narrow for variable pacing. No SSML on new models.

---

## Research: Murf AI (Feb 2025)

**Verdict: ADOPT — Primary TTS going forward.**

### Free Tier
- **100,000 characters free trial** (~50-65 complete shorts)
- No explicit non-commercial restriction
- After free: $0.03/1k chars (pay-as-you-go, $2 minimum purchase)
- 20 videos/month × 1,500 chars = 30k chars = **$0.90/month after free tier**

### API Details
- Endpoint: `POST https://api.murf.ai/v1/speech/generate`
- Auth: `api-key` header
- Output: MP3/WAV/FLAC, base64 or URL
- Word timestamps: **YES** — `wordDurations` array with `startMs`/`endMs` per word
- Response also includes punctuation as separate word entries (filter for karaoke)

### Tested Parameters
| Parameter | Range | Notes |
|-----------|-------|-------|
| `rate` | -50 to +50 (int) | +20 to +30 good for shorts |
| `pitch` | -50 to +50 (int) | 0 is best, leave default |
| `variation` | 0-5 (int) | Subtle differences, 1-3 fine |
| `style` | Per-voice | See style decisions below |
| `audioDuration` | Seconds (float) | Force audio to target duration (Gen2) |
| `multiNativeLocale` | e.g. "hi-IN" | Enables native Hindi from English voices |
| `pronunciationDictionary` | Map | Custom pronunciations (IPA or SAY_AS) |
| `[pause Xs]` | 0.1s - 5s | Inline pause tags in text |

### Voice Decision: Miles (`en-US-miles`)
- **Gender**: Male, Young Adult
- **12 styles** available for Hindi (most of any voice)
- Sounds engaging, deep, natural — good authority voice for science facts
- Handles Hinglish natively — says "Venus" and "Jupiter" correctly without Devanagari hack

### Style Decisions for Miles

**USE for Shorts:**
| Style | Use Case |
|-------|----------|
| **Promo** | Hooks, exciting reveals, CTA — fast and energetic |
| **Narration** | Calmer explanation scenes, facts — steady and clear |
| **Inspirational** | Dramatic reveals, emotional payoff — weight and pause |
| **Conversational** | General purpose, natural delivery |
| **Angry** | When topic demands intensity (rare) |

**USE for Long-Form (future):**
| Style | Use Case |
|-------|----------|
| **Calm** | Relaxed explainer segments, breathing room |
| **Narration** | Main body of long-form content |
| **Inspirational** | Intro/outro, key takeaways |

**SKIP (not suitable):**
| Style | Why |
|-------|-----|
| Customer Support Agent | Too corporate/bland |
| Newscast | Too stiff for our vibe |
| Sad | Doesn't fit science facts |
| Sports Commentary | Gimmick, not useful |
| Terrified | Gimmick |
| Pirate | Fun but useless |

### Per-Scene Pacing Strategy (Murf)
| Scene Type | Style | Rate | Notes |
|-----------|-------|------|-------|
| Hook (scene 1) | Promo | +15 to +20 | Fast, grab attention |
| Explanation | Narration | 0 to +10 | Clear, steady |
| Dramatic reveal | Inspirational | -10 to 0 | Slow, let it land |
| CTA (last scene) | Promo | +20 to +30 | Quick close, energy |

### Pauses
- **Shorts**: No pauses — keep it punchy
- **Long-form**: Use `[pause 0.3s]` for natural breathing between sentences

---

## Research: Edge TTS Variable Rate (Feb 2025)

**Verdict: Implement regardless of Murf — works as fallback.**

### Tested
- A/B test: flat +15% vs variable rate per scene
- Result: Smooth transition, listener didn't notice the speed changes (good = not jarring)
- Volume control also works (`+0%` to `+50%` range)

### Edge TTS Pacing Strategy (Fallback)
| Scene Type | Rate | Volume |
|-----------|------|--------|
| Hook | +20% to +30% | +30% |
| Explain | +12% to +15% | -10% |
| Dramatic | +0% to +8% | +50% |
| CTA | +18% to +20% | +0% |

---

## TTS Architecture Decision

### Cascade Strategy
```
Murf AI (Miles) → Edge TTS (SwaraNeural) fallback
```

- **Primary**: Murf Miles — better quality, native Hinglish, variable styles
- **Fallback**: Edge TTS SwaraNeural — free, proven, already integrated
- Both provide word timestamps → karaoke captions work with either
- Edge TTS code stays in codebase, not removed

### Voice Switch Decision
- Channel has 13 videos with female voice (SwaraNeural)
- Only 11 subscribers — too early for "brand voice" to matter
- 99% of future audience hasn't discovered channel yet
- **Decision**: Switch to Miles now. Better to lock in the better voice early.
- Old videos stay as-is (SwaraNeural), new videos use Miles

### Character Budget
- Free trial: ~324k chars remaining (as of Feb 25, 2025)
- At ~1,500 chars/video: **~216 more videos free**
- After free: $0.90/month for 20 videos
- Edge TTS fallback costs $0 if Murf goes down

---

## TTS Duration Estimation

**Hindi/Hinglish, SwaraNeural at +15% rate (Edge TTS):**
- ~7-8 seconds per 80-90 characters of narration
- 4-scene short with ~80 chars/scene ≈ 28-32s raw audio
- Keep total narration under 350 chars for 30s short

**Murf Miles at rate 0 (default):**
- Slightly faster than Edge TTS at +15% (depends on style)
- Promo style is ~15-20% faster than Narration style
- Calm style is ~30-40% slower than Promo

---

## Implementation Plan (TODO)
- [ ] Add Murf TTS generation function to `audio.py`
- [ ] Implement cascade: try Murf → fallback to Edge TTS
- [ ] Add per-scene `tts_rate` and `tts_style` to scene_plan schema
- [ ] Convert Murf `wordDurations` (ms) to match Edge TTS format for karaoke
- [ ] Filter punctuation entries from Murf word timestamps
- [ ] Update `LLM_INSTRUCTIONS.md` with new voice/style options
- [ ] Update `scene_schema.py` with new TTS fields
- [ ] Store Murf API key in `.env` (not separate file)
- [ ] Test full pipeline end-to-end with Murf TTS

---

## Test Files
All test scripts and samples in `tests/tts_variable_rate/`:
- `test_variable_rate.py` — Edge TTS variable rate + volume A/B/C test
- `test_murf_vs_edge.py` — Side-by-side Murf vs Edge comparison
- `test_murf_samples.py` — Extended Murf samples (42 samples, all voices/settings)
- `test_murf_miles.py` — Miles deep dive (50 samples, all styles/combos)
- `output/` — All generated audio files
