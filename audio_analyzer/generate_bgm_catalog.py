
import sys
import os

# Ensure we can import analyzer
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from analyzer import batch_process_bgm

# PRODUCTION TARGETS
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BGM_DIR = os.path.join(BASE_DIR, "..", "pipeline", "assets", "bgm")
OUTPUT_JSON = os.path.join(BASE_DIR, "..", "pipeline", "assets", "bgm_catalog.json")

if __name__ == "__main__":
    if not os.path.exists(BGM_DIR):
        print(f"Error: BGM directory not found at {BGM_DIR}")
    else:
        print("--- GENERATING PRODUCTION BGM CATALOG (MINIMAL MODE) ---")
        # minimal=True ensures only Name, File, and (AI-Predicted) Moods are saved
        batch_process_bgm(BGM_DIR, OUTPUT_JSON, minimal=True)
        print("--- PRODUCTION CATALOG GENERATION COMPLETE ---")
