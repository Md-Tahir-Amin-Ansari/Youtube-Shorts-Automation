"""
Audio generation — TTS with Murf AI (primary) and Edge TTS (fallback),
silence trimming, and word timing capture.
"""

import asyncio
import base64
import os
import re

import numpy as np
import requests
import edge_tts
from dotenv import load_dotenv
from moviepy import AudioFileClip

from config import (
    MURF_VOICE, MURF_DEFAULT_STYLE, MURF_DEFAULT_LOCALE, EDGE_FALLBACK_VOICE
)

load_dotenv()


def trim_audio_silence(path: str, threshold: float = 0.01, buffer_ms: int = 50) -> float:
    """Trim leading and trailing silence from an audio file.

    Args:
        path: Path to audio file (overwritten with trimmed version)
        threshold: RMS amplitude below which audio is considered silence
        buffer_ms: Milliseconds of buffer to keep on both ends

    Returns:
        Seconds trimmed from the start (for adjusting word timestamps)
    """
    audio = AudioFileClip(path)
    fps = audio.fps or 44100
    frames = audio.to_soundarray(fps=fps)

    if frames.ndim == 1:
        frames = frames.reshape(-1, 1)

    # Per-sample RMS across channels
    rms = np.sqrt(np.mean(frames ** 2, axis=1))

    above = np.where(rms > threshold)[0]
    if len(above) == 0:
        audio.close()
        return 0.0  # All silence

    first_sample = above[0]
    last_sample = above[-1]

    buffer_samples = int((buffer_ms / 1000.0) * fps)
    start_sample = max(0, first_sample - buffer_samples)
    end_sample = min(len(rms) - 1, last_sample + buffer_samples)

    start_s = start_sample / fps
    end_s = end_sample / fps

    original_dur = audio.duration
    trimmed = audio.subclipped(start_s, end_s)
    root, ext = os.path.splitext(path)
    temp_path = f"{root}.trimmed{ext}"

    # Never overwrite an MP3 while MoviePy/FFmpeg is still decoding it. Doing
    # so can turn the unread portion of the source into silence.
    trimmed.write_audiofile(temp_path, fps=fps, logger=None)
    trimmed_dur = end_s - start_s

    trimmed.close()
    audio.close()
    os.replace(temp_path, path)

    if original_dur - trimmed_dur > 0.05:
        print(f"             Trimmed silence: {original_dur:.2f}s -> {trimmed_dur:.2f}s "
              f"(-{original_dur - trimmed_dur:.2f}s)")

    return start_s


async def _generate_audio_async(text: str, voice: str, output_path: str,
                                rate: str = "+0%") -> list:
    """Generate TTS audio and capture word-level timestamps.

    Uses Edge TTS WordBoundary events for per-word timing.

    Returns:
        List of (start_sec, end_sec, word_text) tuples
    """
    communicate = edge_tts.Communicate(
        text.strip(), voice, rate=rate, boundary="WordBoundary"
    )

    word_timings = []

    with open(output_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start_s = chunk["offset"] / 10_000_000
                end_s = (chunk["offset"] + chunk["duration"]) / 10_000_000
                word_timings.append((start_s, end_s, chunk["text"]))

    return word_timings


def _generate_audio_murf(text: str, voice_id: str, output_path: str,
                         style: str = None, rate: int = 0,
                         locale: str = None) -> list:
    """Generate TTS audio via Murf AI and return word-level timestamps.

    Args:
        text: Narration text
        voice_id: Murf voice ID (e.g. "en-US-miles")
        output_path: Where to save the MP3
        style: Voice style (Promo/Narration/Inspirational/Conversational/Calm/Angry)
        rate: Speech rate adjustment (-50 to +50). 0 = normal.
        locale: multiNativeLocale for mixed-language support (e.g. "hi")

    Returns:
        List of (start_sec, end_sec, word_text) tuples
    """
    api_key = os.getenv("MURF_API_KEY")
    if not api_key:
        raise ValueError("MURF_API_KEY not set in .env")

    payload = {
        "text": text,
        "voiceId": voice_id,
        "encodeAsBase64": True,
        "style": style or MURF_DEFAULT_STYLE,
        "rate": max(-50, min(50, rate)),
    }
    if locale:
        payload["multiNativeLocale"] = locale

    headers = {
        "Content-Type": "application/json",
        "api-key": api_key,
    }

    resp = requests.post(
        "https://api.murf.ai/v1/speech/generate",
        json=payload, headers=headers, timeout=30
    )
    resp.raise_for_status()
    data = resp.json()

    # Save audio from base64 or URL
    audio_b64 = data.get("encodedAudio") or data.get("audioFile")
    if audio_b64 and not audio_b64.startswith("http"):
        with open(output_path, "wb") as f:
            f.write(base64.b64decode(audio_b64))
    elif "audioFile" in data and data["audioFile"].startswith("http"):
        audio_resp = requests.get(data["audioFile"], timeout=30)
        audio_resp.raise_for_status()
        with open(output_path, "wb") as f:
            f.write(audio_resp.content)
    else:
        raise ValueError("Murf response has no audio data")

    # Parse wordDurations → (start_sec, end_sec, word_text)
    word_timings = []
    raw_words = data.get("wordDurations", [])
    for w in raw_words:
        word_text = w.get("word", "").strip()
        # Filter punctuation-only entries (Murf returns "," "!" etc.)
        if not word_text or re.fullmatch(r'[^\w]+', word_text):
            continue
        start_ms = w.get("startMs", w.get("start", 0))
        end_ms = w.get("endMs", w.get("end", 0))
        word_timings.append((start_ms / 1000.0, end_ms / 1000.0, word_text))

    # Print remaining characters for budget tracking
    remaining = data.get("remainingCharacters")
    if remaining is not None:
        print(f"             Murf chars remaining: {remaining:,}")

    return word_timings


def _generate_audio_for_scene(text: str, output_path: str,
                              rate: int = 0, style: str = None,
                              provider: str = "auto") -> list:
    """Generate TTS with the requested provider.

    Args:
        text: Narration text
        output_path: Where to save the MP3
        rate: Speech rate as int (Murf: -50..+50). Converted to Edge format on fallback.
        style: Murf voice style override for this scene (default from config)
        provider: "auto" for Murf with Edge fallback, or "murf" / "edge"

    Returns:
        List of (start_sec, end_sec, word_text) tuples
    """
    edge_rate = f"+{rate}%" if rate >= 0 else f"{rate}%"

    if provider == "edge":
        return asyncio.run(_generate_audio_async(
            text, EDGE_FALLBACK_VOICE, output_path, rate=edge_rate
        ))

    if provider not in {"auto", "murf"}:
        raise ValueError(f"Unsupported TTS provider: {provider}")

    try:
        return _generate_audio_murf(
            text, MURF_VOICE, output_path,
            style=style, rate=rate,
            locale=MURF_DEFAULT_LOCALE
        )
    except Exception as e:
        if provider == "murf":
            raise
        safe_msg = str(e).encode('ascii', 'replace').decode()
        print(f"             Murf failed ({safe_msg}), falling back to Edge TTS")
        return asyncio.run(_generate_audio_async(
            text, EDGE_FALLBACK_VOICE, output_path, rate=edge_rate
        ))


def generate_scene_audio(scenes: list, output_dir: str,
                         tts_rate: int = 0,
                         trim_silence: bool = False,
                         provider: str = "auto") -> list:
    """Generate TTS audio for all scenes using one provider strategy.

    Args:
        scenes: List of scene dicts (must have id, narration; optional tts_style)
        output_dir: Directory to save audio files
        tts_rate: Global speech rate as int (-50..+50). Default 0.
        trim_silence: Whether to trim leading/trailing silence
        provider: "auto" for Murf with Edge fallback, or "murf" / "edge"

    Returns list of dicts with path, duration, and word_timings per scene.
    """
    print("[1/3] Generating TTS audio for each scene...")
    if tts_rate != 0:
        print(f"      TTS rate: {tts_rate:+d}%")
    if trim_silence:
        print(f"      Silence trimming: ON")
    os.makedirs(output_dir, exist_ok=True)

    audio_files = []

    for scene in scenes:
        scene_id = scene["id"]
        narration = scene["narration"]
        output_path = os.path.join(output_dir, f"scene_{scene_id}.mp3")

        # Only per-scene style is allowed (rate/voice are global)
        scene_style = scene.get("tts_style", None)

        print(f"      Scene {scene_id}: Generating audio...")
        word_timings = _generate_audio_for_scene(
            narration, output_path,
            rate=tts_rate, style=scene_style, provider=provider
        )

        # Trim leading/trailing silence if enabled
        trim_offset = 0.0
        if trim_silence:
            trim_offset = trim_audio_silence(output_path)

        # Adjust word timestamps to match trimmed audio
        if trim_offset > 0 and word_timings:
            word_timings = [
                (max(0, s - trim_offset), max(0, e - trim_offset), t)
                for s, e, t in word_timings
            ]
            word_timings = [(s, e, t) for s, e, t in word_timings if e > 0]

        # Get duration
        audio = AudioFileClip(output_path)
        duration = audio.duration
        audio.close()

        audio_files.append({
            "scene_id": scene_id,
            "path": output_path,
            "duration": duration,
            "word_timings": word_timings,
        })
        print(f"      Scene {scene_id}: {duration:.1f}s ({len(word_timings)} words)")

    total_duration = sum(a["duration"] for a in audio_files)
    print(f"      Total audio duration: {total_duration:.1f}s")

    return audio_files
