"""
Video stitcher — assembles scenes into final video with effects, captions, and BGM.
"""

import traceback
from moviepy import (
    ImageClip, AudioFileClip, VideoFileClip, CompositeVideoClip,
    CompositeAudioClip, concatenate_videoclips, vfx
)

from config import (
    FORMAT_PRESETS, DEFAULT_TRANSITION, TRANSITION_DURATION,
    DYNAMIC_CAPTION_CHUNK_SIZE, KARAOKE_CHUNK_SIZE,
    KARAOKE_HIGHLIGHT_COLOR,
)
from captions import (
    create_caption_clip, create_dynamic_captions,
    create_karaoke_captions, create_hormozi_captions,
)
from effects import fit_to_frame, apply_ken_burns
from bgm import duck_bgm, match_bgm, load_bgm
from sfx import build_sfx_track
from emphasis import create_emphasis_clip


def stitch_video(
    audio_files: list,
    media_files: list,
    scenes: list,
    metadata: dict,
    output_path: str,
    bgm_offset: float = 0,
    caption_style: str = "static"
):
    """Stitch audio + media into final video with effects.

    Effects applied:
    - Blur fill for aspect ratio mismatches (no cropping)
    - Ken Burns (zoom/pan) on static images
    - Crossfade transitions between scenes
    - Fade in/out at start/end
    - Dynamic or static captions
    - Background music with audio ducking
    """
    print("[3/3] Stitching video with effects...")

    video_format = metadata.get("format", "landscape")
    vid_w, vid_h = FORMAT_PRESETS.get(video_format, FORMAT_PRESETS["landscape"])
    print(f"      Format: {video_format} ({vid_w}x{vid_h})")

    clips = []
    num_scenes = len(audio_files)

    for idx, audio_info in enumerate(audio_files):
        scene_id = audio_info["scene_id"]
        audio_path = audio_info["path"]
        duration = audio_info["duration"]

        media_info = next((m for m in media_files if m["scene_id"] == scene_id), None)
        scene_config = next((s for s in scenes if s["id"] == scene_id), {})
        effects_config = scene_config.get("effects", {})

        if not media_info:
            print(f"      Scene {scene_id}: No media, skipping")
            continue

        media_path = media_info["path"]
        media_type = media_info["type"]
        ken_burns_type = effects_config.get("ken_burns", "random")
        transition_type = effects_config.get("transition", DEFAULT_TRANSITION)

        try:
            # Extend visual duration for crossfade overlap (silent tail)
            visual_duration = duration
            if idx < num_scenes - 1 and num_scenes > 1:
                visual_duration = duration + TRANSITION_DURATION

            # === CREATE BASE CLIP ===
            if media_type == "image":
                raw_clip = ImageClip(media_path).with_duration(visual_duration)
                clip = apply_ken_burns(raw_clip, ken_burns_type, visual_duration, vid_w, vid_h)
                kb_label = ken_burns_type if ken_burns_type != "random" else "random"
                print(f"      Scene {scene_id}: {duration:.1f}s image [KB:{kb_label}]")

            else:  # video
                clip = VideoFileClip(media_path)
                if clip.duration > visual_duration:
                    clip = clip.subclipped(0, visual_duration)
                elif clip.duration < visual_duration:
                    from moviepy import concatenate_videoclips as concat_v
                    loops = int(visual_duration / clip.duration) + 1
                    clip = concat_v([clip] * loops)
                    clip = clip.subclipped(0, visual_duration)
                clip = fit_to_frame(clip, vid_w, vid_h)
                print(f"      Scene {scene_id}: {duration:.1f}s video")

            # Ensure exact size
            cw, ch = clip.size
            if cw != vid_w or ch != vid_h:
                clip = CompositeVideoClip(
                    [clip.with_position("center")],
                    size=(vid_w, vid_h)
                )

            # === CAPTION OVERLAY ===
            narration_text = scene_config.get("narration", "")
            word_timings = audio_info.get("word_timings", [])

            if narration_text and caption_style != "none":
                if caption_style == "karaoke" and word_timings:
                    # Parse highlight color from metadata (hex -> RGB tuple)
                    hl_hex = metadata.get("caption_highlight", "")
                    if hl_hex and hl_hex.startswith("#") and len(hl_hex) == 7:
                        hl_color = tuple(int(hl_hex[i:i+2], 16) for i in (1, 3, 5))
                    else:
                        hl_color = KARAOKE_HIGHLIGHT_COLOR

                    caption_clips = create_karaoke_captions(
                        word_timings, vid_w, vid_h,
                        highlight_color=hl_color,
                        chunk_size=KARAOKE_CHUNK_SIZE,
                    )
                    if caption_clips:
                        clip = CompositeVideoClip(
                            [clip] + caption_clips,
                            size=(vid_w, vid_h)
                        )
                        print(f"      Scene {scene_id}: Karaoke captions "
                              f"({len(caption_clips)} frames)")
                elif caption_style == "hormozi" and word_timings:
                    hl_hex = metadata.get("caption_highlight", "")
                    if hl_hex and hl_hex.startswith("#") and len(hl_hex) == 7:
                        hl_color = tuple(int(hl_hex[i:i+2], 16) for i in (1, 3, 5))
                    else:
                        hl_color = KARAOKE_HIGHLIGHT_COLOR

                    caption_clips = create_hormozi_captions(
                        word_timings, vid_w, vid_h,
                        highlight_color=hl_color,
                        chunk_size=KARAOKE_CHUNK_SIZE,
                    )
                    if caption_clips:
                        clip = CompositeVideoClip(
                            [clip] + caption_clips,
                            size=(vid_w, vid_h)
                        )
                        print(f"      Scene {scene_id}: Hormozi captions "
                              f"({len(caption_clips)} phrases)")
                elif caption_style == "dynamic" and word_timings:
                    caption_clips = create_dynamic_captions(
                        word_timings, vid_w, vid_h,
                        chunk_size=DYNAMIC_CAPTION_CHUNK_SIZE
                    )
                    if caption_clips:
                        clip = CompositeVideoClip(
                            [clip] + caption_clips,
                            size=(vid_w, vid_h)
                        )
                        print(f"      Scene {scene_id}: Dynamic captions "
                              f"({len(caption_clips)} phrases)")
                else:
                    caption = create_caption_clip(
                        narration_text, vid_w, vid_h, visual_duration
                    )
                    if caption is not None:
                        clip = CompositeVideoClip(
                            [clip, caption],
                            size=(vid_w, vid_h)
                        )
                        print(f"      Scene {scene_id}: Static caption added")

            # === EMPHASIS TEXT OVERLAY ===
            emph_config = scene_config.get("emphasis_text")
            if emph_config:
                emph_clip = create_emphasis_clip(
                    emph_config, visual_duration, vid_w, vid_h
                )
                if emph_clip:
                    clip = CompositeVideoClip(
                        [clip, emph_clip], size=(vid_w, vid_h)
                    )
                    print(f"      Scene {scene_id}: Emphasis "
                          f"'{emph_config['text']}' [{emph_config.get('style', 'white')}]")

            # === TRANSITIONS ===
            effects = []
            if transition_type == "crossfade":
                if idx == 0:
                    effects.append(vfx.FadeIn(TRANSITION_DURATION))
                else:
                    effects.append(vfx.CrossFadeIn(TRANSITION_DURATION))
                if idx == num_scenes - 1:
                    effects.append(vfx.FadeOut(TRANSITION_DURATION))
                else:
                    effects.append(vfx.CrossFadeOut(TRANSITION_DURATION))
            elif transition_type == "fade_black":
                effects.append(vfx.FadeIn(TRANSITION_DURATION))
                effects.append(vfx.FadeOut(TRANSITION_DURATION))

            if effects:
                clip = clip.with_effects(effects)

            # === NARRATION AUDIO ===
            audio = AudioFileClip(audio_path)
            clip = clip.with_audio(audio)
            clips.append(clip)

        except Exception as e:
            print(f"      Scene {scene_id}: Failed to process - {e}")
            traceback.print_exc()

    if not clips:
        print("      ERROR: No clips to stitch")
        return None

    # === CONCATENATE WITH CROSSFADE OVERLAP ===
    print("      Concatenating clips...")
    padding = -TRANSITION_DURATION if len(clips) > 1 else 0
    final = concatenate_videoclips(clips, method="compose", padding=padding)

    # === MIX BACKGROUND MUSIC ===
    bgm_volume = metadata.get("bgm_volume", 0.15)
    bgm_file = metadata.get("bgm", None)
    
    # Track-specific offset from catalog
    catalog_offset = 0

    if not bgm_file:
        bgm_mood = metadata.get("bgm_mood", None)
        if not bgm_mood:
            for s in scenes:
                bgm_mood = s.get("effects", {}).get("bgm_mood", None)
                if bgm_mood:
                    break
        if bgm_mood:
            match_res = match_bgm(bgm_mood)
            if match_res:
                bgm_file, catalog_offset = match_res

    # Use metadata offset if provided, otherwise use catalog's suggestion
    final_offset = bgm_offset if bgm_offset > 0 else catalog_offset

    if bgm_file:
        bgm_audio = load_bgm(bgm_file, final.duration, offset=final_offset)
        if bgm_audio and final.audio:
            gap_vol = min(bgm_volume * 2.5, 0.5)
            try:
                ducked_bgm = duck_bgm(final.audio, bgm_audio,
                                      duck_vol=bgm_volume, gap_vol=gap_vol)
                final = final.with_audio(
                    CompositeAudioClip([final.audio, ducked_bgm])
                )
            except Exception as e:
                print(f"      [BGM] Ducking failed ({e}), using flat volume")
                bgm_audio = bgm_audio.with_volume_scaled(bgm_volume)
                final = final.with_audio(
                    CompositeAudioClip([final.audio, bgm_audio])
                )

    # === TRANSITION SFX ===
    sfx_enabled = metadata.get("transition_sfx", False)
    if sfx_enabled:
        sfx_clips = build_sfx_track(audio_files)
        if sfx_clips and final.audio:
            final = final.with_audio(
                CompositeAudioClip([final.audio] + sfx_clips)
            )

    # === ENCODE ===
    print("      Encoding video...")
    final.write_videofile(
        output_path,
        fps=24,
        codec="libx264",
        audio_codec="aac"
    )

    final.close()
    for clip in clips:
        clip.close()

    print(f"      Video saved: {output_path}")
    return output_path
