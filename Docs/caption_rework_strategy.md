# Caption & Emphasis Rework Strategy

## Research Summary (from 11 screenshot references)

Popular Shorts patterns observed:
1. Captions are MUCH bolder/thicker than ours (bigger font, thicker stroke 8-10px)
2. Two modes used: emphasis (bg box + white text) and karaoke (highlight word colored)
3. Highlight color is ONE accent per video (yellow, red, or green) — never multiple
4. 2-3 words max per chunk, ALL CAPS
5. Some channels switch between emphasis (top) and karaoke (bottom) in same video
6. Black semi-transparent rounded rect behind emphasis text is very common

---

## Decision Log

### 1. Caption Language: Hinglish (Latin) vs Devanagari?

**DECISION: Stick with Devanagari for now.**

Rationale:
- Our audience is 30-50 Indian men — they READ Devanagari naturally
- TTS is in Hindi, so Devanagari captions match the audio (what you hear = what you read)
- Switching to Latin Hinglish creates a mismatch: hear Hindi, read English transliteration
- International design "look" comes from BOLDNESS and STYLING, not the script itself
- We can achieve the Hormozi visual feel (thick, highlight color, ALL CAPS energy) with Devanagari
- Risk: Devanagari has complex ligatures that make per-word coloring harder (test needed)
- **Revisit later** if we expand to English-language content

### 2. Emphasis Text Changes

**Current state:** Floating text with drop shadow, gold_metallic default, 105px
**Problems identified:** No background box (looks less polished than competitors)

**DECISION: Black bg box + white text as DEFAULT**

Changes:
- Add **semi-transparent black rounded rect** behind emphasis text
- Default: black bg (#000000, ~70% opacity) + white text + rounded corners
- LLM can still override with colors/metallic styles when the topic calls for it
- Allow 2-3 words — shrink font to ~90-95px
- **Scene 1 emphasis strongly recommended** — LLM instructions say "always include
  emphasis_text on scene 1 unless the hook is a question." Not code-enforced, but
  expected behavior. First scene = hook = most impactful moment.
- This matches the "professional info box" look from screenshots 1, 2, 6

### 3. Caption Rework — Two Styles

#### Style: "karaoke" (DEFAULT for shorts)
- Active word (currently being spoken) turns accent color
- Other words in chunk stay white
- Highlight is TEXT COLOR only — no background box on the word, just colored letters
- Very bold font, thick stroke (8-10px)
- 3 words max per chunk
- Position: center-lower area
- **NEEDS TESTING**: Devanagari ligature behavior with per-word coloring

#### Style: "hormozi" (fallback if karaoke has issues)
- Key word (noun/number/English) highlighted in accent color per chunk
- Highlight doesn't move — fixed per chunk
- Same bold font, thick stroke
- Simpler to render (1 render per chunk vs per word)

#### Key differences:
| Feature | karaoke (default) | hormozi (fallback) |
|---------|-------------------|-------------------|
| Which word highlighted | Currently spoken word | Key word (noun/number) |
| Highlight moves? | Yes — tracks TTS | No — fixed per chunk |
| Feel | Smooth, reading-along | Punchy, editorial |
| Complexity | More clips (per word) | Fewer clips (per chunk) |
| Devanagari risk | Higher (ligature breaks?) | Lower |

### 4. Smart Defaults (LLM freedom minimized)

**Philosophy: everything has a sensible default. LLM only overrides when it has a reason.**

#### Emphasis text defaults (no config needed):
- Background: semi-transparent black rounded rect
- Text: white
- Font: impact, ~90-95px
- Animation: fade
- LLM CAN override: style, font, color — but doesn't HAVE to

#### Caption defaults (no config needed):
- Style: **karaoke** for shorts, **static** for landscape
- Highlight color: **yellow (#FFD700)** — most versatile across all topics
  - Alternative: soft red (#FF6B6B) — LLM can set for dramatic/danger topics
- Font: Mangal Bold (Devanagari) with BOLDER rendering
- Stroke: 8-10px (up from 4px)
- Chunk size: 3 words max (down from 4)
- ALL CAPS for Latin characters

### 5. Metadata Fields

```json
"metadata": {
  // caption_style: absent = karaoke (shorts) / static (landscape)
  // Only set if you want to override:
  // "caption_style": "hormozi",

  // caption_highlight: absent = yellow (#FFD700)
  // Only set for dramatic topics:
  // "caption_highlight": "#FF6B6B",
}
```

Minimal LLM burden. Zero required fields for captions. It just works.

---

## Implementation Order

1. **Test Devanagari per-word coloring** — does PIL handle ligatures when words are colored individually?
2. **Bold up captions** — increase stroke width, font scale, reduce chunk size to 3
3. **Add bg box to emphasis text** — semi-transparent black rounded rect as default
4. **Build "karaoke" caption style** — word tracking, accent color = text color only
5. **Build "hormozi" caption style** — key word highlight per chunk
6. **Full pipeline test** on neptune_diamond_rain (emphasis + karaoke + BGM)
7. **Test accent colors** — yellow vs soft red on same video
8. **Wire into production** after approval

## Open Questions

- [x] Does Devanagari per-word coloring break ligatures? **NO — tested, works perfectly.** Karaoke is a go.
- [ ] Exact stroke width sweet spot (8px? 10px?) — visual test needed
- [ ] Background box opacity (60%? 70%? 80%?) — visual test needed
- [ ] Should emphasis bg box have a subtle border/outline or just flat?
- [ ] Font scale increase — how much bigger before it overwhelms the image?
