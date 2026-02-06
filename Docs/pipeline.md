# Scientific Vernacular: Pipeline Architecture

This document details the end-to-end automated pipeline for producing vernacular scientific video content.

## 1. High-Level Workflow
1. **Topic Ingestion** -> 2. **Scripting/Transcreation** -> 3. **Audio Production** -> 4. **Visual Sourcing** -> 5. **Video Assembly** -> 6. **Deployment**

---

## 2. Technical Stack Details

### Layer 1: Content & Scripting (The Brain)
*   **Fact Sourcing**: Perplexity API / GPT-4o Search.
*   **Drafting**: Claude 3.5 Sonnet (for high-engagement educational writing).
*   **Transcreation Engine**: 
    *   **Logic**: Multi-pass LLM prompts. 
        *   Pass 1: Literal Translation. 
        *   Pass 2: Cultural/Vernacular Adaptation. 
        *   Pass 3: Scientific Integrity Review.
*   **Output Format**: Structured JSON containing (Timestamp, Script, Visual Prompt, Subtitle).

### Layer 2: Audio Synthesis (The Voice)
*   **Primary Provider**: **Sarvam AI (Bulbul v3 API)**.
*   **Fallover**: ElevenLabs Multilingual v2.
*   **Features**: Emotional control, breathing pauses, and standardized "Brand Voice" cloning.

### Layer 3: Visual Asset Engine (The Eyes)
*   **Branch A (Authentic)**: Wikimedia API / NASA Image Library for real-world astronomical/biological data.
*   **Branch B (Artistic/Generic)**: 
    *   **Still Images**: Midjourney v6 API (via unofficial wrapper) or DALL-E 3.
    *   **Motion**: Runway Gen-3 Alpha (Image-to-Video API).
*   **Logic**: A selector script determines if a "Real" asset exists; if not, it triggers the GenAI branch.

### Layer 4: Video Synthesis & Rendering (The Factory)
*   **Option A: Cloud-Native (Shotstack API)**
    *   **Input**: JSON Timeline.
    *   **Pros**: Highly scalable, offloads hardware requirements.
*   **Option B: Local Automation (MoviePy + FFmpeg)**
    *   **Pros**: $0 render cost, full control over watermark/branding logic.
    *   **Logic**: Python script overlays SRT subtitles, merges audio/video, and renders H.264.

---

## 3. Data Flow Diagram (Conceptual)
```mermaid
graph TD
    User([Input Topic]) --> LLM_S[Script Engine]
    LLM_S --> JSON_M[Video Master JSON]
    JSON_M -->|Text| TTS[Sarvam AI API]
    JSON_M -->|Prompts| IMG[Artistic Gen / Wiki Search]
    IMG --> VID_G[Runway Gen-3]
    TTS --> STITCH[MoviePy Assembler]
    VID_G --> STITCH
    STITCH --> FINAL[.MP4 Output]
```

---

## 4. Scaling Model
*   **Multi-Locale Generation**: One Master JSON entry can trigger three separate TTS/Assembly threads for **Hindi**, **Bengali**, and **Urdu** simultaneously.
*   **Consistency**: A shared "Style Sheet" ensures that every video uses the same fonts, intro animations, and background music across all languages.
