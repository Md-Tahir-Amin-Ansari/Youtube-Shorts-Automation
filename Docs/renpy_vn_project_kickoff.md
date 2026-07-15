# Ren'Py Visual Novel Automation — Project Kickoff

## Vision
Build a system that can generate visual novels (or at least heavily assist in creating them) using AI. The goal is to automate as much as possible: script writing, character art, backgrounds, and assembly into a playable Ren'Py project.

## The Core Problem
AI can easily write VN scripts (dialogue, branching, choices). Backgrounds are also solvable — single scene images with consistent style prompts work well.

The **blocker** is **character consistency**. Current image generation models (even the best ones) cannot reliably produce the same character across multiple images. This is fundamental to how diffusion models work — each generation is independent. Same prompt ≠ same face/hair/body.

This means: generating 50 different expressions/poses of "Sakura, a 17-year-old girl with black hair and green eyes" will give you 50 slightly different-looking people.

## The Hypothesis: Skeleton Puppet Approach
Instead of generating many images of each character, generate **one high-quality base image** and then **manipulate it** like a puppet.

Inspired by how animators work:
- **Live2D**: Takes a single illustration, splits into layers, rigs with mesh deformation
- **Spine**: 2D skeletal animation — bones control body parts
- **Puppet animation**: Define control points, move/rotate/scale body parts

### The Idea
1. Generate ONE perfect base image per character (AI-generated, human-approved)
2. Decompose it into layers (head, eyes, eyebrows, mouth, body, arms, hair)
3. Define anchor/bone points on each layer
4. Generate expressions and poses by transforming layers:
   - Happy = mouth curves up + eyes slightly closed + eyebrows up
   - Sad = mouth curves down + eyes half-closed + eyebrows angled
   - Angry = mouth tight + eyebrows furrowed + eyes narrowed
   - Talking = mouth animation cycle
   - Poses = arm/body rotation at anchor points

This **completely sidesteps** the consistency problem — same source art, always.

## Approach Spectrum (Simple → Advanced)

### Level 1: Expression Swap (Simplest)
- Generate 4-6 full character images (happy/sad/angry/neutral/surprised/talking)
- Cherry-pick the most consistent-looking ones, manually touch up if needed
- Use as standard Ren'Py sprite swaps: `show sakura happy`, `show sakura angry`
- **Pros**: Dead simple, works today, no new tech
- **Cons**: Limited poses, no animation, still some inconsistency between expressions

### Level 2: Layer-Based Paper Doll
- One base image, split into layers (body, face, eyes, mouth, accessories)
- Pre-generate component variations (5 mouth shapes, 4 eye states, 3 eyebrow positions)
- Composite on-the-fly: happy = smile_mouth + open_eyes + raised_eyebrows
- **Pros**: Many expression combos from few assets, consistent base
- **Cons**: Seams between layers need careful handling, static poses

### Level 3: Skeleton Rigging (The Full Vision)
- One base image decomposed into rigged parts with bone/anchor points
- Smooth interpolation between poses (not just swapping)
- Could support: head tilts, arm gestures, leaning, breathing idle animation
- Potentially integrate with Ren'Py's ATL (Animation and Transformation Language)
- **Pros**: Fluid, professional-looking, maximum expressiveness from minimum art
- **Cons**: Most engineering work, needs mesh deformation or clever transforms

## Potential Tech Stack
- **Ren'Py**: Target platform (Python-based, well-documented, ATL for animations)
- **Python**: For tooling, automation, AI integration
- **AI Script Generation**: Claude/GPT for dialogue, branching, character writing
- **AI Image Gen**: Pollinations/FLUX for base character art + backgrounds
- **Image Processing**: PIL/Pillow for layer decomposition, compositing
- **Segmentation**: SAM (Segment Anything Model) or similar for auto-splitting character into layers
- **Optional**: Live2D Cubism SDK (if we want to go pro-grade), Spine runtime

## Ren'Py Basics (For Context)
- Scripts are `.rpy` files (Python-like syntax)
- Characters defined with `define s = Character("Sakura")`
- Sprites shown with `show sakura happy at left`
- Choices with `menu:` blocks
- ATL for animations: transforms, interpolation, easing
- Layered images natively supported: `layeredimage sakura:` with attribute groups
- Free, open-source, cross-platform (Windows/Mac/Linux/Android/iOS/Web)

## What a Pipeline Could Look Like
```
Story Outline → AI Script Generation → Ren'Py .rpy files
                                          ↓
Character Descriptions → AI Base Image → Layer Decomposition → Expression System
                                          ↓
Scene Descriptions → AI Background Gen → Formatted for Ren'Py
                                          ↓
                                    Playable VN Project
```

## Open Questions
- What art style? (Anime, semi-realistic, storybook, painterly)
- What genre for the first VN? (Romance, mystery, slice-of-life, moral stories?)
- How much branching? (Linear with flavor choices vs. deeply branching)
- Target length? (Short 15-min prototype vs. full multi-hour VN)
- Layer decomposition: manual (Photoshop) vs. automated (SAM + heuristics)?
- Could the moral stories idea from the Video Gen project work as VNs too?

## Suggested First Steps
1. Create a minimal Ren'Py project from scratch (hello world level)
2. Test AI image gen for character base images — find a style that works
3. Manually decompose one character into layers, test compositing in Ren'Py
4. Have AI generate a short 5-minute script with 2 characters
5. Wire it all together as a proof of concept
6. Then decide which level of the approach spectrum to pursue

## Connection to Video Gen Project
- Same creator, same AI-first philosophy
- Shared tech: AI image generation, prompt engineering, Python automation
- The moral stories channel idea could feed into this — stories as both shorts AND playable VNs
- Learnings from media_fetcher (Pollinations, FLUX) directly transferable
