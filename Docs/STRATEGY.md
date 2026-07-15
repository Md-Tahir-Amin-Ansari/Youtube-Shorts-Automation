# Video Gen - Business Strategy & Growth Roadmap

## Current State (Post-MVP)
- Edge TTS (free, decent quality) - hi-IN-SwaraNeural locked as channel voice
- **AI image generation** via Pollinations.ai (FLUX.2 Klein, ~125 images/day FREE)
- ImageRouter.io as AI gen backup (requires one-time deposit for API access)
- Stock image fallback cascade: Wikimedia -> Unsplash -> Google (50/month) -> Pexels -> Pixabay -> NASA
- Ken Burns effects, crossfade transitions, blur fill (no cropping)
- BGM mood matching with position-weighted scoring (5 songs cataloged)
- **Audio ducking** (BGM dips during narration, rises in gaps)
- **Auto captions** (bold text overlay with stroke, Hindi/Devanagari support)
- Short-form (9:16) + landscape (16:9) output formats
- LLM-driven pipeline: JSON scene plan -> fully automated video generation

---

## Phase 1: Launch & Validate (Revenue = $0) — IN PROGRESS
**Goal**: Get first videos out, validate content-market fit

- [x] First video produced and uploaded (Venus Ka Din)
- [x] AI image generation integrated (FREE - was planned for Phase 4!)
- [x] Audio ducking implemented
- [x] Auto captions implemented
- [x] Single consistent TTS voice locked (hi-IN-SwaraNeural)
- [ ] Produce first batch of short-form content (quick facts)
- [ ] Post on YouTube Shorts, Instagram Reels, TikTok
- [ ] Test different topics, languages, formats
- [ ] Track which topics/styles get traction
- [ ] Build initial audience

**Tech priorities**:
- Complete BGM catalog (all 19 songs)
- Fix any bugs from real-world video production
- Streamline workflow: generate JSON via LLM -> run pipeline -> upload

---

## Phase 2: First Revenue ($1-100/month)
**Goal**: Monetize through YouTube Partner Program, start reinvesting

**Trigger**: Hit YouTube monetization thresholds (1K subs + 4K watch hours OR 10M Shorts views in 90 days)

**Reinvest into**:
- OpenWebNinja paid tier (more Google Image searches)
- More BGM tracks (royalty-free packs)
- Basic hosting/storage for media library

**Tech upgrades when affordable**:
- Pre-downloaded common image library (reduce API calls)
- Per-scene BGM switching for long-form content
- Batch video generation (queue multiple videos)

---

## Phase 3: Growing ($100-500/month)
**Goal**: Improve quality to compete with hand-edited content

**Upgrade: TTS**
- Switch from Edge TTS to a premium TTS service
- Options: ElevenLabs, Play.ht, Azure Neural TTS (premium voices)
- Why: Better prosody, more natural pauses, emotion control
- Estimated cost: $5-30/month depending on usage

**Upgrade: Image/Video sourcing**
- OpenWebNinja higher tier or switch to SerpAPI/Google Custom Search
- Consider Shutterstock/Getty API (paid, but high quality + relevant results)
- Build curated media library for top-performing topics

**Content strategy**:
- Double down on topics that perform well
- Expand to more languages based on audience data
- Start long-form content if Shorts are working

---

## Phase 4: Scaling ($500-2000/month)
**Goal**: Premium quality upgrades, AI video clips

**~~Upgrade: AI Image Generation~~ — DONE (Phase 1!)**
- Achieved for FREE via Pollinations.ai (FLUX.2 Klein model)
- ~125 images/day on free tier (0.008 pollen each, 1 pollen/day)
- ImageRouter.io as backup (needs one-time deposit)
- Perfect context match every time - no more generic stock photos

**Upgrade: AI Video Generation**
- Short AI-generated video clips for b-roll
- Options: Runway, Pika, Kling (when APIs are affordable)
- Start with key scenes only (AI video is expensive)

**Upgrade: Voice Cloning**
- Clone a custom voice for channel identity
- ElevenLabs voice cloning or similar
- Consistent brand voice across all content

**Tech upgrades**:
- Automated pipeline: topic research -> script -> video -> upload
- A/B testing different thumbnails/hooks
- Analytics dashboard for content performance

---

## Phase 5: Full Automation ($2000+/month)
**Goal**: Fully autonomous content engine

- LLM generates topics based on trending searches
- Full pipeline: research -> script -> generate -> review -> publish
- Multi-channel support (different languages, topics)
- Human review only for quality checks
- Automated community management (replies, comments)

**Premium features**:
- Custom AI avatars/presenters
- Dynamic subtitles and text overlays
- Automated thumbnail generation
- Multi-platform scheduling (YouTube, Instagram, TikTok, X)

---

## Cost Projections

| Phase | Monthly Revenue | Monthly Tech Cost | Net |
|-------|----------------|-------------------|-----|
| 1 | $0 | $0 (all free tier) | -$0 |
| 2 | $1-100 | $0-10 | $1-100 |
| 3 | $100-500 | $10-50 | $90-450 |
| 4 | $500-2000 | $50-200 | $450-1800 |
| 5 | $2000+ | $200-400 | $1800+ |

**Rule**: Never spend more than 30% of revenue on tech. Stay lean until validated.

**Cost advantage**: AI image generation (originally budgeted at $20-100/month in Phase 4) was achieved for $0/month via Pollinations.ai free tier. This shifts the cost curve significantly — the pipeline can produce professional-quality videos at zero marginal cost.

---

## Key Principles

1. **Free tier first**: Never pay for something until the free option is proven insufficient
2. **Revenue before investment**: Each upgrade should be funded by revenue from the previous phase
3. **Context > Quality**: A relevant 480p diagram beats an irrelevant 4K stock photo
4. **Automate what works**: Only automate processes that are proven to produce results
5. **One channel at a time**: Master one format/language before expanding
6. **Data-driven upgrades**: Use analytics to decide what to improve, not guesses
