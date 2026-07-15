
import sys
import os

# Add the current directory to path so we can import analyzer
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from analyzer import batch_process_bgm

# TARGETS
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MUSIC_DIR = os.path.join(BASE_DIR, "..", "pipeline", "assets", "bgm")
OUTPUT_JSON = os.path.join(BASE_DIR, "test_catalog.json")

if __name__ == "__main__":
    if not os.path.exists(MUSIC_DIR):
        print(f"Error: Music directory not found at {MUSIC_DIR}")
    else:
        print("--- STARTING BATCH ANALYSIS (DIVERSE RUBRICS) ---")
        batch_process_bgm(MUSIC_DIR, OUTPUT_JSON)
        print("--- ANALYSIS COMPLETE ---")
        print(f"Please check: {OUTPUT_JSON}")
