# Proof of Concept (POC) Tracking

This document outlines the experiments required to validate the technical feasibility of the **Vernacular Science Channel** automated pipeline.

## 1. POC: Wikimedia API Integration (Status: SUCCESS ✅)
*   **Objective**: Automatically pull scientifically accurate imagery with appropriate licensing.
*   **Script**: `scratch/wikimedia_poc.py`
*   **Outcome**: Successfully pulled a verified ESO artist's impression of a black hole via API using custom headers.
*   **Learning**: User-Agent headers are mandatory for Wikimedia to avoid 403 errors.

## 2. POC: Vernacular Transcreation (Status: PLANNED ⏳)
*   **Objective**: Verify that GPT-4o or Gemini 1.5 Pro can translate complex scientific jargon into Urdu/Bengali without losing meaning.
*   **Test Case**: Translate a 100-word explanation of "Quantum Entanglement" and run a "Back-Translation" check.
*   **Success Metric**: Back-translation must match the original technical concepts by >95%.

## 3. POC: Indic Text-to-Speech (Status: PLANNED ⏳)
*   **Objective**: Compare audio quality between global (ElevenLabs) and local (Sarvam AI) models.
*   **Test Case**: Generate 30 seconds of Urdu/Bengali audio with a "Documentary/Informative" style.
*   **Success Metric**: Subjective review for "Robot-ness" and natural prosody (tonation).

## 4. POC: Image-to-Video Animation (Status: PLANNED ⏳)
*   **Objective**: Evaluate the cost and quality of animating static scientific diagrams.
*   **Tools**: Runway Gen-3 / Luma Dream Machine.
*   **Success Metric**: Cinematic quality 5-10s clips that look intentional, not like a slideshow.

## 5. POC: Automated Video Synthesis (Status: PLANNED ⏳)
*   **Objective**: Stitch audio and images together using Python to create a finished .mp4.
*   **Tools**: MoviePy (Local) or Shotstack (Cloud).
*   **Success Metric**: Output a 1080p video with synced audio and a recurring watermark.
