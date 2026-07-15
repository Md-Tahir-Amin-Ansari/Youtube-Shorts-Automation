import os
import sys
import json
import argparse


def run_project(base_dir, project_name, no_new_media=False, no_upload=False, direct_upload=False):
    """Run the pipeline for a single project. Returns True on success."""
    project_dir = os.path.join(base_dir, "videos", project_name)
    plan_path   = os.path.join(project_dir, "scene_plan.json")
    output_name = f"{project_name}_final.mp4"

    # Validation
    if not os.path.exists(project_dir):
        print(f"Error: Project folder not found: {project_dir}")
        return False
    if not os.path.exists(plan_path):
        print(f"Error: scene_plan.json not found in {project_dir}")
        return False

    print(f"\n{'='*55}")
    print(f"  PIPELINE: {project_name.upper()}")
    print(f"{'='*55}")

    try:
        from pipeline import generate_video_from_json
        from yt_publisher import get_next_schedule_date

        history_file   = os.path.join(base_dir, "VIDEO_HISTORY.md")
        publish_date   = get_next_schedule_date(history_file)
        publish_at_iso = f"{publish_date}T18:30:00+05:30"

        if direct_upload:
            final_video_path = os.path.join(project_dir, output_name)
            if not os.path.exists(final_video_path):
                print(f"  Error: Video not found for direct upload: {final_video_path}")
                return False
            print(f"  DIRECT UPLOAD: Skipping generation, using {output_name}")
            
            # Direct Upload logic
            if not no_upload:
                from yt_publisher import get_authenticated_service, upload_video, add_video_to_playlist
                from config import YOUTUBE_PLAYLIST_ID
                
                with open(plan_path, 'r', encoding='utf-8') as f:
                    plan_data = json.load(f)
                metadata = plan_data.get("metadata", {})
                yt_title = metadata.get("youtube_title")
                yt_desc = metadata.get("youtube_description")
                
                if yt_title:
                    print("\n--- AUTHENTICATING YOUTUBE (Direct) ---")
                    yt_service = get_authenticated_service()
                    tags = [t.strip("#") for t in yt_desc.split() if t.startswith("#")] if yt_desc else []
                    video_id = upload_video(yt_service, final_video_path, yt_title, yt_desc or "", tags, privacy_status='private', publish_at=publish_at_iso)
                    if video_id:
                        add_video_to_playlist(yt_service, video_id, YOUTUBE_PLAYLIST_ID)
        else:
            final_video_path = generate_video_from_json(
                plan_path,
                output_name,
                work_dir=project_dir,
                publish_at=publish_at_iso,
                no_new_media=no_new_media,
                no_upload=no_upload
            )

        if final_video_path:
            print(f"\n  SUCCESS: {final_video_path}")
            try:
                with open(plan_path, 'r', encoding='utf-8') as f:
                    plan_data = json.load(f)
                title = plan_data.get("metadata", {}).get("title", project_name)
                log_video_success(base_dir, project_name, title, publish_date)
            except Exception as le:
                print(f"  Warning: Could not update history log: {le}")
            return True
        else:
            print(f"\n  FAILED: Pipeline returned no output path.")
            return False

    except ImportError as e:
        print(f"  Error: Could not load pipeline: {e}")
        return False
    except Exception as e:
        print(f"  CRASH: {e}")
        return False


def log_video_success(base_dir, project_id, title, publish_date):
    """Appends the successful production to VIDEO_HISTORY.md."""
    from datetime import datetime
    history_file = os.path.join(base_dir, "VIDEO_HISTORY.md")
    prod_date = datetime.now().strftime("%Y-%m-%d")

    if not os.path.exists(history_file):
        with open(history_file, "w", encoding="utf-8") as f:
            f.write("# Video Production History\n\n")
            f.write("Format: [Prod: YYYY-MM-DD | Pub: YYYY-MM-DD] **project_name**: Video Title\n\n")

    entry = f"- [Prod: {prod_date} | Pub: {publish_date}] **{project_id}**: {title}\n"
    with open(history_file, "a", encoding="utf-8") as f:
        f.write(entry)
    print(f"  History updated. Scheduled: {publish_date} at 6:30 PM IST")


def main():
    parser = argparse.ArgumentParser(description="Run Video Generation Pipeline")
    parser.add_argument("projects", nargs="+", help="Project names to process")
    parser.add_argument("--no-new-media", action="store_true", help="Use existing media in _temp/media")
    parser.add_argument("--no-upload", action="store_true", help="Skip YouTube upload")
    parser.add_argument("--direct-upload", action="store_true", help="Skip rendering and upload existing final video")
    
    args = parser.parse_args()

    base_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.append(os.path.join(base_dir, "pipeline"))

    results = {}

    for project_name in args.projects:
        results[project_name] = run_project(base_dir, project_name, 
                                            no_new_media=args.no_new_media, 
                                            no_upload=args.no_upload,
                                            direct_upload=args.direct_upload)

    # Batch summary if more than one project
    if len(args.projects) > 1:
        passed = [p for p, ok in results.items() if ok]
        failed = [p for p, ok in results.items() if not ok]
        print(f"\n{'='*55}")
        print(f"  BATCH COMPLETE: {len(passed)}/{len(args.projects)} succeeded")
        if failed:
            print(f"  Failed: {', '.join(failed)}")
        print(f"{'='*55}")


if __name__ == "__main__":
    main()
