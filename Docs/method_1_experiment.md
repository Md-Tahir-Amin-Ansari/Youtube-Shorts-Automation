# Experiment: Method 1 - Authenticated Scientific Archives

This document outlines the stress test and evaluation plan for **Method 1: Sourcing from Authenticated Scientific Archives** (Wikimedia, NASA, ESO).

## 1. Objective
To determine the limits of automated retrieval from verified archives and identify the specific scenarios where the pipeline must transition from "Real" to "AI-Generated" visuals.

---

## 2. Test Cases (Topics)
We will run the automated search script for the following categories to test variety and depth:

| Category | Topic | Rationale |
| :--- | :--- | :--- |
| **High Density** | "Jupiter" | Tests for high-quality, high-volume public domain data. |
| **Micro-Science** | "Mitochondria" | Tests for specialized biological diagrams/microscopy. |
| **Technological** | "James Webb Space Telescope" | Tests for specific, recent, high-res hardware photography. |
| **Abstract** | "Quantum Entanglement" | **Stress Test**: Determines if archives provide useful visuals for concepts that are non-visual. |
| **Historical** | "Indus Valley Civilization" | Tests for archaeological/historical archival depth. |

---

## 3. Evaluation Metrics
Each result will be scored on a scale of 1-5:

1.  **Relevance**: Does the image accurately represent the scientific keyword?
2.  **Resolution**: Is the source file >= 1920x1080?
3.  **Aesthetic Quality**: Does it look "Cinematic" or "Amateur"?
4.  **Metadata Quality**: Is the provided description sufficient for creating an automated overlay or caption?
5.  **Licensing Clarity**: Can the script programmatically identify the CC-BY or Public Domain status?

---

## 4. Experiment Workflow

### Step 1: NASA API Integration
Update existing POC to include the NASA Image and Video Library.
*   **Endpoint**: `https://images-api.nasa.gov/search`
*   **Focus**: Search for `media_type=image` and `media_type=video`.

### Step 2: Automated Batch Run
Run the search for all 5 test cases above and save the top 3 metadata results into a CSV or JSON file for review.

### Step 3: Failure Analysis
Define the "Failure Point":
*   If relevance score < 3, flag as "Method 1 Failure."
*   If resolution is < 1080p, flag as "Method 1 Failure."

---

## 5. Success Criteria
*   **Goal**: Method 1 should provide >70% of visuals for "Hard Science" topics (Space, Physics, Tech).
*   **Outcome**: A finalized logic for the "Hybrid Switch" (e.g., *If WikiSearch == 0 results, then run DALL-E 3*).
