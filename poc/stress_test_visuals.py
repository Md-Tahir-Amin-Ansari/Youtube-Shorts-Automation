
import requests
import os
import shutil
import time
from concurrent.futures import ThreadPoolExecutor

# Configuration
BASE_DIR = r"c:\personal projects\Video gen\poc"
OUTPUT_DIR = os.path.join(BASE_DIR, "stress_test_output")
DEBUG_LOG = os.path.join(BASE_DIR, "stress_test_log.txt")

# Cleanup and Setup
if os.path.exists(OUTPUT_DIR):
    shutil.rmtree(OUTPUT_DIR)
os.makedirs(OUTPUT_DIR, exist_ok=True)

with open(DEBUG_LOG, 'w', encoding='utf-8') as f:
    f.write("STRESS TEST LOG\n" + "="*40 + "\n")

def log(msg):
    print(msg)
    with open(DEBUG_LOG, 'a', encoding='utf-8') as f:
        f.write(msg + "\n")

# --- CORE DOWNLOADING LOGIC (Refined) ---

def download_file(url, filename):
    try:
        headers = {"User-Agent": "VernacularScienceBot/1.0 (Education Project)"}
        r = requests.get(url, timeout=20, headers=headers)
        r.raise_for_status()
        path = os.path.join(OUTPUT_DIR, filename)
        with open(path, 'wb') as f:
            f.write(r.content)
        return True
    except Exception as e:
        log(f"  [ERROR] Failed to download {url}: {e}")
        return False

def search_wiki(topic, max_results=3):
    URL = "https://commons.wikimedia.org/w/api.php"
    search_q = f"{topic} diagram" if topic in ["Neurons", "Tectonic Plates"] else topic
    
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"File:{search_q}", 
        "gsrnamespace": 6, "gsrlimit": 50,
        "prop": "imageinfo", 
        "iiprop": "url|size|mime"
    }
    
    headers = {"User-Agent": "VernacularScienceBot/1.0"}
    valid_images = []
    
    try:
        r = requests.get(URL, params=params, headers=headers, timeout=10)
        data = r.json()
        pages = data.get("query", {}).get("pages", {})
        
        for p in pages.values():
            if "imageinfo" in p:
                info = p["imageinfo"][0]
                w = info.get("width", 0)
                h = info.get("height", 0)
                mime = info.get("mime", "")
                url = info["url"]
                
                if "pdf" in mime or "djvu" in mime: continue
                
                ratio = w / h if h > 0 else 0
                if ratio >= 1.45 and w >= 1080: # Standard HD Landscape
                    valid_images.append({"source": "Wiki", "url": url, "res": f"{w}x{h}"})
                    if len(valid_images) >= max_results: break
    except Exception as e:
        log(f"  [Wiki Error] {e}")
        
    return valid_images

def search_nasa(topic, max_results=3):
    URL = "https://images-api.nasa.gov/search"
    valid_images = []
    
    try:
        r = requests.get(URL, params={"q": topic, "media_type": "image", "page_size": 20})
        items = r.json().get("collection", {}).get("items", [])
        
        for item in items:
            try:
                data = item["data"][0]
                nasa_id = data["nasa_id"]
                # We assume NASA top results are relevant. We need 'orig' for quality.
                asset_r = requests.get(f"https://images-api.nasa.gov/asset/{nasa_id}", timeout=5).json()
                urls = [f["href"] for f in asset_r["collection"]["items"]]
                
                best_url = next((u for u in urls if "~orig" in u or "~large" in u), None)
                if best_url:
                    valid_images.append({"source": "NASA", "url": best_url, "res": "High-Res"})
                    if len(valid_images) >= max_results: break
                time.sleep(0.1)
            except: continue
    except: pass
    
    return valid_images

def process_topic(topic):
    log(f"\nProcessing: {topic}...")
    
    # Get candidates from both
    wiki = search_wiki(topic, max_results=3)
    nasa = search_nasa(topic, max_results=2) # Less aggressive on NASA for generic topics
    
    # Interleave results: Wiki, NASA, Wiki, NASA...
    combined = []
    max_len = max(len(wiki), len(nasa))
    for i in range(max_len):
        if i < len(wiki): combined.append(wiki[i])
        if i < len(nasa): combined.append(nasa[i])
        
    # Download top 3 distinct
    count = 0
    for img in combined:
        if count >= 3: break
        safe_name = f"{topic.replace(' ','_')}_{count+1}_{img['source']}.jpg"
        if download_file(img['url'], safe_name):
            log(f"  [OK] Saved {safe_name} ({img['res']})")
            count += 1
            
    if count == 0:
        log(f"  [FAIL] Zero valid images found for {topic}")

# --- EXECUTION ---
topics = [
    "Black Hole", 
    "DNA Double Helix", 
    "Roman Colosseum", 
    "Steam Engine", 
    "Photosynthesis", 
    "Mars Rover", 
    "Albert Einstein", 
    "Silicon Wafer", 
    "Volcano Eruption", 
    "Great Wall of China"
]

log(f"Starting Stress Test on {len(topics)} topics...")
# Serial execution to be polite to APIs (could be threaded, but safety first for POC)
for t in topics:
    process_topic(t)

log("\nStress Test Complete. Check 'stress_test_output' folder.")
