# AI Image Generation Provider Strategy

## The Problem
Pollinations.ai (our #1 source) is tightening:
- Was: 1 pollen/day with full model access + text-to-video
- Now: 1.5 pollen/week, some models removed, text-to-video gone
- ImageRouter.io degraded to 3 free images/day
- Trend is clear — free tiers are shrinking across the board

## Current Cascade
```
Pollinations (AI) → ImageRouter (AI backup) → Wikimedia → Unsplash → Google → Pexels → Pixabay → NASA
```
Only first two produce custom AI images. Rest are stock search (massive quality drop).

---

## Provider Options (Researched Feb 2025)

### Tier 1: Free — Integrate First

| Provider | Model | Free Tier | API Style | Notes |
|----------|-------|-----------|-----------|-------|
| Together.ai | FLUX.1 Schnell | 3 months unlimited free | OpenAI-compatible | Best current deal. Easy integration. |
| HuggingFace Inference | FLUX.1 Schnell/Dev | Monthly credits (reset) | REST API | Rate-limited. Credits getting tighter. |
| Pollinations.ai | FLUX variants | 1.5 pollen/week (shrinking) | REST API | Current primary. Unreliable long-term. |
| ImageRouter.io | FLUX-2-klein | 3/day (was 50/day) | REST API | Severely degraded. |

### Tier 2: Cheap Paid — Fallback When Free Runs Out

| Provider | Model | Cost/Image | Min Spend | Notes |
|----------|-------|------------|-----------|-------|
| fal.ai | FLUX.1 Schnell | $0.003 | Pay-as-you-go | Cheapest. Free starter credits. |
| Segmind | FLUX Schnell | ~$0.002-0.005 | Pay-as-you-go | Per-second billing. Free tier to start. |
| Replicate | FLUX, SDXL | $0.01-0.03 | Pay-as-you-go | Good quality, pricier. |

### Tier 3: Avoid

| Provider | Why |
|----------|-----|
| OpenAI DALL-E | $0.04/image — too expensive for volume |
| Midjourney | No proper API, subscription only |
| Stability AI | Free tier shrinking, unreliable |

---

## Recommended New Cascade
```
Together.ai (free) → Pollinations (free) → HuggingFace (free) → fal.ai ($0.003) → stock fallback
```

## Cost Analysis (If ALL Free Tiers Die)
- 6 images/video × 20 videos/month = 120 images
- 120 × $0.003 (fal.ai) = $0.36/month
- Even at $0.01/image (Replicate): $1.20/month
- Not a crisis — just needs planning

## Strategy
1. **Spread across 3-4 free tiers** — no single point of failure
2. **Add fal.ai as cheap paid fallback** — $0.003/image is negligible
3. **Cache images permanently** — don't re-generate for same queries
4. **Use AI gen for hero scenes only** — stock for filler scenes stretches budget

---

## TODO
- [ ] Integrate Together.ai (FLUX.1 Schnell) into media_fetcher
- [ ] Integrate HuggingFace Inference API
- [ ] Add fal.ai as paid fallback
- [ ] Implement permanent image cache (not just session cache)
- [ ] Add pollen/credit usage tracking per video
- [ ] Test image quality across providers (side-by-side comparison)

---

## Links
- Together.ai: https://www.together.ai/pricing
- fal.ai: https://fal.ai/pricing
- HuggingFace: https://huggingface.co/docs/inference-providers/index
- Segmind: https://www.segmind.com/models
