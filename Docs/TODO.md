# MVP Launch TODO

**Goal**: Ship MVP - simple short-form vertical videos (quick facts, single BGM track, minimal effects)

**Status**: Weekend crunch, priority is getting to launch ASAP

---

## P0 - MVP Blockers

### ALL DONE

---

## P1 - Post-MVP

- [ ] Complete BGM song analysis (14 of 19 songs remaining)
- [ ] Song analysis tool coverage (some songs can't be analyzed by external tool)
- [ ] Per-scene BGM switching for long-form videos (>5 min)
- [ ] TTS voice fine-tuning for channel consistency
- [ ] Pre-download common image library for faster generation
- [ ] End-to-end test suite

---

## Done
- [x] Short/landscape format support (`"format": "short"` / `"landscape"`)
- [x] Blur fill instead of cropping (blurred bg + centered original)
- [x] Removed resolution filters (400x300 floor, context > quality)
- [x] Removed 16:9 crop from media download
- [x] Audio ducking (BGM dips during narration, rises in gaps)
- [x] Media fetcher v2 - sequential cascade with session cache
- [x] Wikimedia fix - removed File: prefix, query simplification
- [x] OpenWebNinja Google Images integration (50/month free tier)
- [x] Ken Burns effects (zoom_in/out, pan_left/right)
- [x] Crossfade transitions between scenes
- [x] BGM mood matching (position-weighted scoring, 5 songs cataloged)
- [x] LLM instructions documentation
- [x] Security - API keys in .env, gitignore for sensitive files
