# Proposal: Visual Generation POC

This document outlines the strategy for sourcing and generating visual assets for the Vernacular Science project. The goal is to establish a robust "Visual Engine" that balances scientific accuracy with high-engagement cinematic quality.

## 1. Visual Sourcing Methodologies

### Method A: Scientific Archives (Authenticated Imagery)
*   **Sources**: Wikimedia Commons, NASA Image API, European Southern Observatory (ESO), JPL.
*   **Capabilities**: Provides real photographs of space, micro-biology, and historical scientific diagrams.
*   **Pathways**:
    *   **Wikimedia API**: Metadata-based search (Current POC).
    *   **NASA API**: Direct access to high-res "Astronomy Picture of the Day" (APOD) and archives.
*   **Pricing**: **$0** (Public Domain/Creative Commons).
*   **Requirements**: Automated attribution handling (adding "Source: NASA" text to the video frame).

### Method B: AI Synthesis (Artistic & Abstract)
*   **Sources**: Midjourney v6, DALL-E 3, Stable Diffusion XL (SDXL).
*   **Capabilities**: Generates visuals for things that cannot be photographed (e.g., "The interior of a neuron," "A conceptual view of dark matter").
*   **Pathways**:
    *   **Midjourney**: Best artistic quality (Manual or via unofficial API wrappers).
    *   **DALL-E 3 (OpenAI API)**: Easiest to automate directly from the script generator.
*   **Pricing**: **$20 - $95/mo** or roughly **$0.02 - $0.08 per image**.
*   **Requirements**: Strict prompt templates to maintain a consistent "Channel Style."

### Method C: Motion Enhancement (Engagement Layer)
*   **Sources**: Runway Gen-3 Alpha, Luma Dream Machine, Pika Labs.
*   **Capabilities**: Converts static scientific images (from Method A or B) into 5-10 second cinematic "living" clips.
*   **Pathways**:
    *   **Image-to-Video API**: Upload a static black hole image and request "Slow rotation of accretion disk."
*   **Pricing**: **Premium ($0.10 - $0.80 per generation)**.
*   **Requirements**: High-speed internet for rendering; strict budget caps.

---

## 2. Functional Requirements for the Visual Engine

1.  **Resolution Priority**: All assets must be minimum 1080p (1920x1080).
2.  **Aspect Ratio**: 16:9 (YouTube Standard).
3.  **Style Consistency**: Every image must pass a "Style Filter" (e.g., no cartoonish looks unless specified).
4.  **Automatic Labeling**: The engine should be able to overlay text labels (e.g., "Event Horizon," "Singularity") on the image based on coordinates.
5.  **Loopability**: Motion clips should be able to loop smoothly behind 20-30 seconds of narration.

---

## 3. The "Hybrid" Implementation Pathway (Proposed POC)

To achieve the best results at the lowest cost, the POC will follow this logic:

1.  **Search First (Wiki/NASA)**:
    *   If a high-quality "Real" image exists for the script keyword, download it.
2.  **Generate Fallback (AI)**:
    *   If no real image exists, use the script segment to generate a high-fidelity AI prompt.
3.  **Animate Selection**:
    *   Select the "Hero Image" of the video (the most important visual) and run it through a Motion Gen (Runway) for maximum impact.
4.  **Stitch & Overlay**:
    *   Combine all assets in a Python-based renderer (MoviePy) with consistent transitions.

---

## 4. Cost vs. Quality Comparison

| Metric | Scientific Archive | AI Image Gen | AI Video Gen |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 100% | 70% (Estimated) | 60% (High risk) |
| **Engagement** | Medium | High | Ultra-High |
| **Cost** | Free | Cheap | Expensive |
| **Automation** | Complex (Search) | Easy (API) | Moderate |

---

## 5. Next Steps for Visual POC
- [ ] **Step 1**: Expand `wikimedia_poc.py` to include NASA Image API search.
- [ ] **Step 2**: Create a "Prompt Generator" script that turns scientific script segments into DALL-E 3 prompts.
- [ ] **Step 3**: Benchmark a single "Image-to-Video" generation to see if the cost justifies the engagement.
