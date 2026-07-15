# Roadmap & Pipeline Improvements

## The Goal
Maximum automation + money (YouTube monetization) + quality content.
Monetization requires: **1,000 subscribers + 4,000 watch hours (long-form) OR 10M Shorts views (90 days).**

Current stats (Feb 2025, 29-day window):
- 3,573 views, 10.3 hours watch time, 11 subs gained, 60.4% retention
- 94.3% India, 74.4% male 25-54 (target uncle demo)
- ~13 videos published (all shorts)

---

## CRITICAL RISK: AI Image Generation Dependency

### The Problem
Pollinations.ai is our #1 media source and the reason our videos look good (AI-generated > stock photos).
But they're a small startup in beta, and costs are already climbing:

| When | Cost | Models |
|------|------|--------|
| Early days | 1 pollen/day | Full model access + text-to-video |
| Now (Feb 2025) | 1.5 pollen/week | Some models removed, text-to-video gone |
| Future? | ???  | Could go fully paid, shut down, or rate-limit harder |

**If Pollinations dies or goes expensive, our pipeline falls back to stock photos (Wikimedia/Unsplash/Pexels) which are generic and rarely match scene descriptions. Visual quality drops 80%.**

### Current Cascade Fallback Order
```
Pollinations (AI) → ImageRouter (AI backup) → Wikimedia → Unsplash → Google → Pexels → Pixabay → NASA
```
Only the first two produce custom images. The rest are search-based stock.

### Mitigation Strategies (Ranked)

#### 1. Multi-Provider AI Gen (IMMEDIATE)
Don't depend on one provider. Rotate across multiple free/cheap AI image APIs:

| Provider | Model | Free Tier | Status |
|----------|-------|-----------|--------|
| Pollinations.ai | FLUX variants | 1.5 pollen/week (shrinking) | Current primary |
| ImageRouter.io | FLUX-2-klein | 50/day after deposit | Current backup |
| Together.ai | FLUX.1-schnell | Free tier available | Not integrated |
| fal.ai | FLUX, SDXL | $0.01-0.03/image, free credits on signup | Not integrated |
| Replicate | FLUX, SDXL | Pay-per-use ~$0.01/image | Not integrated |
| Stability AI | SD3, SDXL | Free tier (limited) | Not integrated |
| HuggingFace Inference | FLUX, SDXL | Free (rate-limited) | Not integrated |

**Action**: Integrate 2-3 more providers into media_fetcher cascade. Spread load = no single point of failure.

#### 2. Local Image Generation (MEDIUM-TERM)
Run FLUX/SDXL locally. Eliminates API dependency entirely.

| Requirement | Details |
|-------------|---------|
| GPU | NVIDIA GPU with 8GB+ VRAM (RTX 3060+ recommended) |
| Software | ComfyUI or AUTOMATIC1111 with FLUX/SDXL models |
| Speed | ~5-15 sec/image on RTX 3060, ~2-5 sec on RTX 4070 |
| Cost | Free after hardware (electricity only) |
| Tradeoff | Needs decent GPU. Generation slower than API but unlimited. |

**Check**: Do you have a GPU that can handle this? If yes, this is the ultimate solution — unlimited free images, no API dependency, no rate limits, works offline.

#### 3. Smart Caching & Reuse (QUICK WIN)
- Cache generated images permanently (not just per-session)
- Build a local image library over time
- For common queries (space backgrounds, nature scenes), reuse from cache instead of generating fresh
- Tag cached images by topic/mood for smart retrieval

#### 4. Hybrid Strategy
- AI gen for hero scenes (scene 1 hook, key reveals) — worth the pollen cost
- Stock photos for filler scenes (transitions, generic backgrounds) — free and unlimited
- This stretches the AI budget across more videos

#### 5. Budget Tracking
- Track pollen/credit usage per video
- Alert when approaching limits
- Auto-switch to stock-heavy mode when budget is low

### Worst Case Scenario Plan
If ALL free AI image gen disappears:
1. Fall back to stock photos with better query engineering
2. Use Google Images (50/month premium) more strategically
3. Invest in local GPU setup
4. Consider paid API at ~$0.01-0.03/image (a 6-scene short = $0.06-0.18, still very cheap)

**Bottom line**: Even at $0.03/image, a 6-scene short costs ~$0.18. At 20 videos/month that's $3.60/month. Not a crisis — just need to plan for it.

---

## ROADMAP

### Phase 1: Shorts Growth Machine (NOW → Monetization)
**Goal**: Hit 1,000 subs + 10M Shorts views OR 4,000 watch hours.

Priority: Volume + consistency + quality. Post 3-5 shorts/week minimum.

| Task | Why | Effort |
|------|-----|--------|
| Batch rendering (run.py takes multiple videos) | Produce 4-5 videos in one sitting, walk away | Small |
| Draft mode (--draft, 360p, no effects) | Iterate on narration/pacing 5x faster | Small |
| Thumbnail generation (auto from scene 1) | CTR is everything on Shorts, free views | Medium |
| Subtitle export (.srt from word timestamps) | YouTube indexes subs for search = free discovery | Small |
| Diversify topics (body, food, psychology, plants) | Broader audience, more shareable | Content work |
| Upload scheduling automation | Batch upload + schedule across the week | Small |

### Phase 2: Long-Form Videos (After monetization basics)
**Goal**: Unlock 4,000 watch hours path. Shorts views count for subs but NOT watch hours (unless 10M shorts views path).

Long-form = 5-10 minute videos = completely different beast.

| Challenge | What's needed |
|-----------|--------------|
| Script length | 800-1500 words narration vs 50-150 for shorts |
| Scene count | 40-80 scenes vs 3-6 |
| BGM management | Need mood shifts (intro → body → conclusion) |
| Pacing variety | Can't be punchy for 10 minutes straight, need breathing room |
| Visual variety | 60+ AI images gets repetitive — need video clips, diagrams, animations |
| Viewer retention | Shorts = hook once. Long-form = hook every 30 seconds |
| Captions | Karaoke for 10 min = exhausting. Need section-aware caption style |
| Chapter markers | YouTube chapters for navigation |
| Intro/outro | Branding, subscribe CTA, end screens |

Pipeline changes needed for long-form:
| Feature | Description | Effort |
|---------|-------------|--------|
| Per-scene BGM switching | Different mood per video segment (not just one global mood) | Medium |
| Per-scene TTS rate override | Slow for dramatic, fast for lists, normal for explanation | Small |
| Video clip support in media fetcher | Pexels/Pixabay video integration (not just images) | Medium |
| Scene grouping / chapters | Group scenes into segments with chapter markers | Medium |
| Intro/outro templates | Reusable branded intro + subscribe CTA outro | Medium |
| Long-form caption style | Less aggressive than karaoke — maybe hormozi or sectioned static | Small |
| Quality profiles | Draft (360p) for testing, Final (1080p) for upload | Small |
| Render time optimization | 80 scenes at 1080p = very slow without parallel processing | Large |

### Phase 3: Full Automation Pipeline
**Goal**: Prompt → Video → Upload → Scheduled. Minimal human intervention.

| Feature | Description | Effort |
|---------|-------------|--------|
| LLM-generated scene plans | Feed topic → Claude/GPT generates scene_plan.json automatically | Medium |
| Topic research automation | Trending topics API + niche analysis → topic queue | Large |
| A/B thumbnail testing | Generate 2-3 thumbnail variants, test which performs | Medium |
| Analytics-driven feedback loop | pull_analytics.py → identify what works → feed back into topic selection | Large |
| Upload + schedule + metadata automation | One command: render → upload → set title/desc/tags/schedule | Medium |
| Content calendar | Plan 2 weeks ahead, auto-generate and queue | Medium |

### Phase 4: Revenue Optimization
**Goal**: Maximize RPM (revenue per mille) once monetized.

| Strategy | Details |
|----------|---------|
| Shorts → Long-form funnel | Use shorts to drive traffic to long-form (higher RPM) |
| Niche RPM optimization | Science/education niche has decent RPM ($2-5 CPM India, $8-15 US/UK) |
| Expand to English | Same pipeline, English voice, 10x RPM from US/UK audience |
| Sponsorships | At 10K+ subs, approach edu-tech brands (Unacademy, BYJU's competitors) |
| Multi-platform | Same video → YouTube + Instagram Reels + Facebook Reels |

---

## PIPELINE IMPROVEMENTS (Technical)

### HIGH PRIORITY (Do Now)

#### 1. Batch Rendering
**What**: `python run.py video1 video2 video3` renders all sequentially.
**Why**: Create 4-5 scene plans, kick off render, go do something else.
**Effort**: Small — loop over args in run.py.

#### 2. Draft Mode (--draft)
**What**: `python run.py video_name --draft` → 360p, skip Ken Burns, skip emphasis, fast encode.
**Why**: Iterate on narration and pacing without waiting 5-10 min per render.
**Effort**: Small — add quality profile to config, pass through pipeline.

#### 3. Thumbnail Generation
**What**: Auto-generate YouTube thumbnail from scene 1 image + emphasis text.
**Why**: CTR is the #1 lever for views. No custom thumbnails = leaving views on the table.
**How**: Scene 1 already has colourful emphasis. Render the image at 1280x720, overlay emphasis text (larger font), save as thumbnail.jpg alongside the video.
**Effort**: Medium — new module, ~100 lines. Reuse emphasis.py rendering logic.

#### 4. Subtitle Export (.srt)
**What**: Generate .srt file from word_timings already captured by Edge TTS.
**Why**: YouTube indexes subtitle text for search. Hindi content with English keywords = discoverability boost. Also accessibility.
**How**: word_timings → group into phrases → write .srt format with timestamps.
**Effort**: Small — ~30 lines, data already exists.

#### 5. BGM Loop Crossfade
**What**: Add 0.1s crossfade when BGM loops (currently hard-cuts, audible click).
**Why**: Sounds unprofessional on videos longer than the BGM track.
**Effort**: Tiny — ~5 lines in bgm.py.

### MEDIUM PRIORITY (Phase 2 Enablers)

#### 6. Per-Scene TTS Rate Override
**What**: Add optional `"tts_rate": "+25%"` per scene in scene_plan.json.
**Why**: Hook scene = fast. Dramatic reveal = slow. Explanation = normal. Currently one rate for all.
**How**: Pass per-scene rate to audio.py, fallback to metadata rate.
**Effort**: Small — 10 lines across audio.py + pipeline.py.

#### 7. Parallel Media Fetching
**What**: Fetch media for all scenes concurrently instead of one-by-one.
**Why**: 6 scenes × 3-5s per API call = 20-30s. Parallel = 3-5s total.
**How**: asyncio.gather() or ThreadPoolExecutor on media_fetcher calls.
**Effort**: Medium — need to handle rate limits and session cache thread-safety.

#### 8. Per-Scene BGM Switching (Long-Form Enabler)
**What**: Allow BGM mood changes at scene boundaries for long videos.
**Why**: A 10-minute video can't have one mood. Intro (bright) → body (mysterious) → conclusion (epic).
**How**: Add optional `"bgm_mood"` per scene. BGM module splits audio into segments.
**Effort**: Medium-Large — significant bgm.py + stitcher.py changes.

#### 9. Video Clip Support
**What**: When `media.type: "video"`, actually fetch and use video clips (not just images).
**Why**: Long-form needs visual variety. 60 AI images = boring. Mix in stock video.
**How**: Pexels/Pixabay video search already partially in media_fetcher. Need download + trim + fit.
**Effort**: Medium — video download exists, but trim/fit/audio-strip needs work.

#### 10. Intro/Outro Templates
**What**: Reusable branded intro (0.5-1s) and outro (3-5s with subscribe CTA).
**Why**: Channel branding. Viewers recognize your channel. Outro drives subs.
**How**: Pre-rendered video clips, stitcher prepends/appends.
**Effort**: Small-Medium — template creation is manual, stitching is easy.

### LOW PRIORITY (Nice to Have)

#### 11. Scene Plan Validation
**What**: Validate scene_plan.json against schema before running pipeline.
**Why**: Catch typos and missing fields early instead of mid-render crash.
**How**: scene_schema.py already has the schema. Add jsonschema validation step.
**Effort**: Small.

#### 12. Ken Burns Frame Caching
**What**: Pre-compute Ken Burns keyframes instead of per-frame calculation.
**Why**: Performance — current approach computes zoom/pan for every single frame.
**Effort**: Medium — need to refactor effects.py animation model.

#### 13. Caption Fade-In/Out
**What**: 0.1s fade on caption appearance/disappearance instead of hard cut.
**Why**: Slightly more polished look.
**Effort**: Small.

#### 14. Multi-Platform Export
**What**: Export same video in multiple aspect ratios (9:16, 1:1, 16:9).
**Why**: One video → YouTube Shorts + Instagram Reels + Facebook.
**Effort**: Medium — blur fill already handles aspect ratio, just need multi-pass.

#### 15. Analytics-Driven Topic Scoring
**What**: Analyze which topics get best retention/views, score future topics.
**Why**: Data-driven content strategy instead of guessing.
**Effort**: Large — needs analytics history + topic tagging + scoring model.

---

## KNOWN BUGS TO FIX

| Bug | Where | Severity |
|-----|-------|----------|
| Bare `except:` clause swallows errors silently | media_fetcher.py line ~394 | Medium |
| Ken Burns silently falls back with no warning | effects.py line ~88 | Low |
| Emoji in print statements crash on Windows cp1252 | pull_analytics.py, yt_publisher.py | Low (workaround: PYTHONUTF8=1) |
| BGM loop hard-cut (audible click at loop point) | bgm.py | Medium |

---

## MONETIZATION MATH

### Shorts Path (10M views in 90 days)
- Current: ~3,573 views/month ≈ ~120 views/day
- Need: 10,000,000 / 90 = ~111,111 views/day
- Gap: 925x current rate
- **Verdict**: Very unlikely with current growth. Need viral hits.

### Long-Form Path (4,000 watch hours + 1,000 subs)
- Current: ~10.3 hours/month watch time, ~11 subs/month
- Need: 4,000 hours = ~333 hours/month for 12 months
- With 5-min videos averaging 60% retention (3 min watched):
  - Need ~6,667 views per video per month, or ~222/day across all long-form
- **Verdict**: More achievable. 10-20 long-form videos with decent SEO could compound.

### Hybrid Strategy (Recommended)
- **Shorts**: Volume play for subscriber growth (cheaper to produce, wider reach)
- **Long-form**: Watch hours play (higher RPM, compounds over time)
- **Target**: 3-5 shorts/week + 1 long-form/week
- Use shorts as trailers/teasers for long-form topics

---

## DECISION LOG

| Date | Decision | Reasoning |
|------|----------|-----------|
| 2025-02-25 | Diversify beyond space topics | 13 videos mostly space, need broader appeal |
| 2025-02-25 | New topics: plants, psychology, food science | Uncle demo loves relatable science |
| | | |

*Add decisions here as they're made.*
