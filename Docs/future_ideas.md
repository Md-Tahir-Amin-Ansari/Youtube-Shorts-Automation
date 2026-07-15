# Future Ideas & Directions

## Story Channel (Kids/Family Moral Stories)

### Concept
Short moral stories as YouTube Shorts — warm narration, storybook-style AI illustrations, soft BGM. Target audience: kids and families, potentially multi-language.

### Story Sources
- **IslamCan.com** — 250+ short Islamic moral stories (~280 words each). Site still active: https://www.islamcan.com/increaseiman/
  - Example: "The King and Ministers with Three Bags", "Malik Bin Dinar and the Thief", "Truthfulness of a Young Boy"
- Personal collection of literature books with good traditional moral stories

### Pipeline Modifications Needed
| Area | Current (Science) | Needed (Stories) |
|------|-------------------|-----------------|
| Voice tone | Energetic, Promo | Warm, gentle, Calm/Narration |
| Characters | Single narrator | Multi-character voices (narrator + characters) |
| Pacing | Fast, 4 scenes, 25s | Slower, 6-8 scenes, 45-60s |
| Visuals | Cinematic space/science | Storybook illustrations, warm colors |
| Captions | Karaoke (hype) | Softer style |
| Language | Hinglish | Pure Urdu/Hindi, or English |

### Key Engineering Challenge
- **Multi-character narration**: Need per-scene `voice_id` override or character mapping system
- Murf AI has multiple voices — could map characters to different voice IDs
- Need new LLM instructions tailored for story scene plans

### Status: Idea stage. Prototype after science channel stabilizes.

---

## Multi-Language Channels
- Original vision: same pipeline, multiple specialized channels in different languages
- Pipeline is already language-agnostic (swap narration + voice = new channel)
- Scale-up move — do after one channel is working well
- Potential languages: Hindi, Urdu, English, Arabic

---

## Long-Form Videos
- Pipeline already supports landscape format
- Expensive: more images + TTS API calls per video
- Not worth it at ~100 views/short — revisit after subscriber growth
- Sweet spot: once a channel has engaged subscribers who'll watch 8+ minutes

---

## Sequencing Plan
1. **Now**: Science shorts on autopilot (1 every 2 days, queued through mid-March)
2. **Next**: Prototype 2-3 moral story shorts on a separate channel
3. **Later**: Long-form + multi-language once one channel crosses ~1K subs
