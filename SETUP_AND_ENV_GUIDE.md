# VideoGen — Setup, Environment & Model Revival Guide

This document guarantees that anyone cloning this repository can set up and run the entire video production pipeline from scratch with zero missing context.

---

## 1. Quick Revival Commands (3 Minutes)

```bash
# 1. Clone repository
git clone https://github.com/Md-Tahir-Amin-Ansari/Youtube-Shorts-Automation.git Video-gen
cd Video-gen

# 2. Create and activate a Python virtual environment (Python 3.11 - 3.13 recommended)
python -m venv venv

# On Windows:
.\venv\Scripts\Activate.ps1
# On macOS/Linux:
source venv/bin/activate

# 3. Install pinned dependencies
pip install -r requirements.txt

# 4. Prepare environment secrets
cp .env.example .env
# Edit .env with your API keys (see Section 2 below)
```

---

## 2. API Keys & Environment Variables (`.env`)

Create a `.env` file in the project root with the following keys:

| Environment Variable | Description & Primary Use | Where / How to Obtain Key | Free Tier / Cost Notes |
| :--- | :--- | :--- | :--- |
| **`OPEN_AI`** | Primary AI image generator (`gpt-image-2`) and script refinement | [OpenAI API Keys](https://platform.openai.com/api-keys) | Pay-as-you-go |
| **`HF_TOKEN`** | HuggingFace Access Token (FLUX & SD fallback generation) | [HuggingFace Tokens](https://huggingface.co/settings/tokens) | Free user read token |
| **`MURF_API_KEY`** | Primary studio-quality TTS voice generation with word timestamps | [Murf AI API Portal](https://murf.ai/api) | Paid API key; pipeline auto-falls back to **Edge TTS** (free, no key needed) |
| **`PEXELS_API_KEY`** | Stock photos & videos fallback search | [Pexels Developer API](https://www.pexels.com/api/) | Free (200 requests/hour) |
| **`PIXABAY_API_KEY`** | Royalty-free stock images & clips | [Pixabay API](https://pixabay.com/api/docs/) | Free (100 requests/minute) |
| **`UNSPLASH_ACCESS_KEY`**| High-resolution photography fallback | [Unsplash Developers](https://unsplash.com/developers) | Free demo (50 requests/hour) |
| **`SERPER_API_KEY`** | Google Images and search fallback search | [Serper.dev](https://serper.dev/) | 2,500 free queries on sign-up |
| **`OPENWEBNINJA_API_KEY`**| Web image scraper fallback API | [OpenWeb Ninja](https://openwebninja.com/) | API key from dashboard |
| **`IMAGEROUTER_API_KEY`**| Multi-provider image routing API | [ImageRouter](https://imagerouter.io/) | Free tier available |
| **`POLLINATIONS_API_KEY`**| Free/low-cost AI image generation fallback | [Pollinations.ai](https://pollinations.ai/) | Free open API |
| **`YOUTUBE_PLAYLIST_ID`**| Target playlist ID where uploaded Shorts are placed | YouTube Studio -> Playlists -> Copy ID from URL | Optional |

---

## 3. YouTube Data API v3 OAuth Setup (`yt_secrets.json`)

To enable automatic video uploading to YouTube:

1. **Google Cloud Console:**
   * Go to [Google Cloud Console](https://console.cloud.google.com/).
   * Select or create a project (e.g. `youtube-automation`).
2. **Enable API:**
   * Navigate to **APIs & Services > Library**.
   * Search for **YouTube Data API v3** and click **Enable**.
3. **Configure OAuth Consent Screen:**
   * Go to **APIs & Services > OAuth consent screen**.
   * Choose **External**.
   * Under **Test Users**, add your YouTube channel's Google email address.
4. **Create Credentials:**
   * Go to **APIs & Services > Credentials > Create Credentials > OAuth client ID**.
   * Select Application type: **Desktop app**.
   * Name: `VideoGen Desktop Uploader`.
   * Click **Create**, then click **Download JSON**.
5. **Install into Project:**
   * Rename the downloaded JSON file to `yt_secrets.json` and place it in the project root: `Video-gen/yt_secrets.json`.
6. **First Authentication:**
   * The first time you run an upload command, a browser tab opens prompting you to grant access.
   * After approving, the token is saved locally to `pipeline/token.pickle` and will automatically refresh itself.

---

## 4. Machine Learning Audio Mood Model (`audio_analyzer/`)

The pipeline matches background music to video scenes using a trained **Random Forest Multi-Label Classifier** that analyzes 30+ audio features (BPM, spectral centroid, MFCCs, chroma, tonnetz):

* **Trained Artifacts Included in Repository:**
  * `audio_analyzer/mood_model.pkl` (RandomForest classifier predicting 18 mood classes)
  * `audio_analyzer/mood_binarizer.pkl` (MultiLabelBinarizer encoder)
  * `audio_analyzer/rubrics.json` (The full training dataset with extracted feature vectors for 155 labeled tracks)
* **How to Retrain the Model:**
  ```bash
  python audio_analyzer/train_model.py
  ```
  This immediately retrains the Random Forest model on `rubrics.json` and regenerates the `.pkl` files in seconds.

---

## 5. Running the Pipeline

```bash
# 1. Full pipeline: generate images, TTS, captions, music, assemble, and upload
python run.py venus_din_short

# 2. Generate and assemble video locally without uploading
python run.py venus_din_short --no-upload

# 3. Skip image generation and reuse existing media
python run.py venus_din_short --no-new-media

# 4. Skip rendering and directly upload an existing rendered final video
python run.py venus_din_short --direct-upload
```

Project video configurations live under `videos/<project_name>/scene_plan.json`.
