"""
Video Generation Pipeline — LLM-Driven
=======================================
Main entry point. Orchestrates TTS audio generation, media fetching,
and video stitching from a structured scene plan (JSON).

Usage:
    from pipeline import generate_video
    generate_video(scene_plan)  # scene_plan is a dict
"""

import json
import os
import re

from config import (
    OUTPUT_DIR, MEDIA_DIR, AUDIO_DIR, FORMAT_PRESETS,
    SHORTS_DEFAULTS, LANDSCAPE_DEFAULTS, YOUTUBE_PLAYLIST_ID
)
from audio import generate_scene_audio
from stitcher import stitch_video
from media_fetcher import (
    fetch_media, download_media,
    get_google_usage, get_ai_gen_usage, clear_cache
)
from yt_publisher import get_authenticated_service, upload_video, add_video_to_playlist


# =============================================================================
# MEDIA FETCHING
# =============================================================================
def fetch_scene_media(scene: dict, output_dir: str, size: str = "1024x1024") -> dict:
    """Fetch media for a single scene using smart cascade."""
    scene_id = scene["id"]
    media_spec = scene["media"]
    query = media_spec["query"]
    media_type = media_spec["type"]
    preferred_sources = media_spec.get("preferred_sources", None)
    fallback_queries = media_spec.get("fallback_queries", [])

    all_queries = [query] + fallback_queries
    print(f"      Scene {scene_id}: Looking for {media_type} - '{query}'")

    for q in all_queries:
        result = fetch_media(
            q,
            num_images=1 if media_type == "image" else 0,
            num_videos=1 if media_type == "video" else 0,
            preferred_sources=preferred_sources,
            size=size
        )

        items = result["images"] if media_type == "image" else result["videos"]
        if items:
            item = items[0]
            source = item["source"]
            ext = "mp4" if media_type == "video" else "jpg"
            filename = f"scene_{scene_id}_{source}.{ext}"
            filepath = os.path.join(output_dir, filename)

            if download_media(item, filepath):
                print(f"      Scene {scene_id}: Got {media_type} from {source}")
                return {
                    "scene_id": scene_id,
                    "path": filepath,
                    "type": media_type,
                    "source": source
                }

    print(f"      Scene {scene_id}: WARNING - No media found!")
    return None


def fetch_all_media(scenes: list, output_dir: str, no_new_media: bool = False, size: str = "1024x1024") -> list:
    """Fetch media for all scenes."""
    if no_new_media:
        print("[2/3] Using EXISTING media from directory...")
        # Numerical/natural sort of existing files
        def natural_sort_key(s):
            return [int(text) if text.isdigit() else text.lower()
                    for text in re.split('([0-9]+)', s)]

        files = [f for f in os.listdir(output_dir) if os.path.isfile(os.path.join(output_dir, f))]
        # Filter for images/videos
        valid_exts = ('.jpg', '.jpeg', '.png', '.mp4', '.webp')
        media_files_on_disk = [f for f in files if f.lower().endswith(valid_exts)]
        media_files_on_disk.sort(key=natural_sort_key)
        
        if not media_files_on_disk:
            print("      ERROR: No existing media found in folder!")
            return []

        results = []
        for i, scene in enumerate(scenes):
            # Use file at index i, or reuse last one if more scenes than files
            if i < len(media_files_on_disk):
                file_to_use = media_files_on_disk[i]
            else:
                file_to_use = media_files_on_disk[-1]
            
            filepath = os.path.join(output_dir, file_to_use)
            ext = os.path.splitext(file_to_use)[1].lower()
            m_type = "video" if ext == ".mp4" else "image"
            
            results.append({
                "scene_id": scene["id"],
                "path": filepath,
                "type": m_type,
                "source": "existing"
            })
        
        print(f"      Assigned {len(results)} existing media files (found {len(media_files_on_disk)} total)")
        return results

    print("[2/3] Fetching media for each scene...")
    os.makedirs(output_dir, exist_ok=True)

    media_files = []
    for scene in scenes:
        media = fetch_scene_media(scene, output_dir, size=size)
        if media:
            media_files.append(media)

    print(f"      Got media for {len(media_files)}/{len(scenes)} scenes")
    return media_files


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================
def generate_video(scene_plan: dict, output_name: str = "final_video.mp4",
                   work_dir: str = None, publish_at: str = None,
                   no_new_media: bool = False, no_upload: bool = False) -> str:
    """Generate video from an LLM-created scene plan.

    Args:
        scene_plan: Dict with metadata and scenes (see scene_schema.py)
        output_name: Output filename
        work_dir: Optional directory for output and temp files.
                  Defaults to pipeline's internal output folder.
        publish_at: Optional ISO 8601 timestamp for YouTube scheduling.
        no_new_media: If True, do not fetch new media; use existing files in work_dir/_temp/media.
        no_upload: If True, skip YouTube upload.

    Returns:
        Path to generated video
    """
    metadata = scene_plan.get("metadata", {})
    scenes = scene_plan.get("scenes", [])

    if not scenes:
        print("Error: No scenes found in plan.")
        return None

    # Determine paths
    if work_dir:
        project_output = os.path.abspath(work_dir)
        temp_dir = os.path.join(project_output, "_temp")
        audio_dir = os.path.join(temp_dir, "audio")
        media_dir = os.path.join(temp_dir, "media")
        output_path = os.path.join(project_output, output_name)
    else:
        project_output = OUTPUT_DIR
        audio_dir = AUDIO_DIR
        media_dir = MEDIA_DIR
        output_path = os.path.join(project_output, output_name)

    os.makedirs(project_output, exist_ok=True)
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(media_dir, exist_ok=True)

    video_format = metadata.get("format", "landscape")
    vid_w, vid_h = FORMAT_PRESETS.get(video_format, FORMAT_PRESETS["landscape"])
    tts_provider = metadata.get("tts_provider", "auto").lower()
    if tts_provider not in {"auto", "murf", "edge"}:
        raise ValueError(
            "metadata.tts_provider must be one of: auto, murf, edge"
        )

    # Resolve pacing settings: format defaults + metadata overrides
    format_defaults = SHORTS_DEFAULTS if video_format == "short" else LANDSCAPE_DEFAULTS
    effective_settings = {**format_defaults}
    for key in format_defaults:
        if key in metadata:
            effective_settings[key] = metadata[key]
    effective_settings["bgm_offset"] = metadata.get("bgm_offset", 0)

    print("=" * 60)
    print("VIDEO GENERATION PIPELINE - LLM-Driven")
    print("=" * 60)
    print(f"Title: {metadata.get('title', 'Untitled')}")
    print(f"Target duration: {metadata.get('duration_target', 'N/A')}s")
    print(f"Language: {metadata.get('language', 'N/A')}")
    tts_label = {
        "auto": "Murf AI (Miles) -> Edge TTS (Swara) fallback",
        "murf": "Murf AI (Miles) only",
        "edge": "Edge TTS (Swara) only",
    }[tts_provider]
    print(f"TTS: {tts_label}")
    print(f"Format: {video_format} ({vid_w}x{vid_h})")
    print(f"Work Dir: {project_output}")
    print(f"Pacing: TTS rate={effective_settings['tts_rate']}, "
          f"trim_silence={effective_settings['trim_silence']}, "
          f"captions={effective_settings['caption_style']}")
    print(f"Flags: no_new_media={no_new_media}, no_upload={no_upload}")
    print(f"Scenes: {len(scenes)}")
    print("=" * 60)

    if not no_new_media:
        clear_cache()

    # Step 1: Generate audio with the selected provider strategy.
    # Convert rate string to int ("+20%" -> 20)
    tts_rate_str = effective_settings["tts_rate"]
    tts_rate_int = 0
    if isinstance(tts_rate_str, str):
        try:
            tts_rate_int = int(tts_rate_str.replace("%", "").replace("+", ""))
        except ValueError:
            tts_rate_int = 0
    elif isinstance(tts_rate_str, int):
        tts_rate_int = tts_rate_str

    audio_files = generate_scene_audio(
        scenes, audio_dir,
        tts_rate=tts_rate_int,
        trim_silence=effective_settings["trim_silence"],
        provider=tts_provider,
    )

    # Step 2: Fetch media
    ai_size = "1024x1536" if video_format == "short" else "1536x1024"
    media_files = fetch_all_media(scenes, media_dir, no_new_media=no_new_media, size=ai_size)
    if not media_files:
        print("ERROR: No media fetched. Aborting.")
        return None

    # Step 3: Stitch video
    result = stitch_video(audio_files, media_files, scenes, metadata, output_path,
                          bgm_offset=effective_settings["bgm_offset"],
                          caption_style=effective_settings["caption_style"])

    if result:
        print("=" * 60)
        print("DONE!")
        print(f"Output: {result}")
        print(f"AI image generations: {get_ai_gen_usage()}")
        print(f"Google Image API calls: {get_google_usage()}")
        print("=" * 60)

        # Auto-Upload to YouTube if metadata provided
        yt_title = metadata.get("youtube_title")
        yt_desc = metadata.get("youtube_description")
        
        if no_upload:
            print("\n--- SKIPPING YOUTUBE UPLOAD (--no-upload) ---")
        elif yt_title:
            try:
                print("\n--- AUTHENTICATING YOUTUBE ---")
                yt_service = get_authenticated_service()
                print(f"--- UPLOADING TO YOUTUBE: {yt_title} ---")
                tags = [t.strip("#") for t in yt_desc.split() if t.startswith("#")] if yt_desc else []
                video_id = upload_video(yt_service, result, yt_title, yt_desc or "", tags, privacy_status='private', publish_at=publish_at)
                
                # Add to playlist if upload successful
                if video_id:
                    add_video_to_playlist(yt_service, video_id, YOUTUBE_PLAYLIST_ID)
            except Exception as e:
                print(f"--- YOUTUBE UPLOAD FAILED: {e} ---")
        elif yt_desc:
            print()
            print("=== YOUTUBE UPLOAD INFO (Manual Upload Required) ===")
            if yt_desc:
                print(f"Description:\n{yt_desc}")
            print("===========================")

    return result


def generate_video_from_json(json_path: str, output_name: str = "final_video.mp4",
                             work_dir: str = None, publish_at: str = None,
                             no_new_media: bool = False, no_upload: bool = False) -> str:
    """Generate video from a JSON file containing the scene plan."""
    with open(json_path, "r", encoding="utf-8") as f:
        scene_plan = json.load(f)
    return generate_video(scene_plan, output_name, work_dir, publish_at, 
                          no_new_media=no_new_media, no_upload=no_upload)
