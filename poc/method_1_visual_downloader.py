
import requests
import os
import shutil
import time
import json
import random

# Configuration
BASE_DIR = r"c:\personal projects\Video gen\poc"
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
DEBUG_LOG = os.path.join(BASE_DIR, "debug_log.txt")
PEXELS_API_KEY = os.environ.get("PEXELS_API_KEY", "") 

# Setup
if os.path.exists(OUTPUT_DIR):
    shutil.rmtree(OUTPUT_DIR)
os.makedirs(OUTPUT_DIR, exist_ok=True)

with open(DEBUG_LOG, 'w', encoding='utf-8') as f:
    f.write("DEBUG LOG - Multi-Source Downloader\n" + "="*40 + "\n")

def log_debug(msg):
    print(msg)
    with open(DEBUG_LOG, 'a', encoding='utf-8') as f:
        f.write(msg + "\n")

def download_file(url, filename, source):
    """Downloads while respecting rate limits."""
    try:
        headers = {"User-Agent": "VernacularScienceBot/1.0 (Education Project)"}
        
        # RATE LIMIT THROTTLE
        if source == "WIKI":
            time.sleep(1.5) # Polite delay for Wikimedia
            
        r = requests.get(url, timeout=30, headers=headers)
        r.raise_for_status()
        
        path = os.path.join(OUTPUT_DIR, filename)
        with open(path, 'wb') as f:
            f.write(r.content)
        return True
    except Exception as e:
        log_debug(f"  [DOWNLOAD-FAIL] {source} {url} -> {e}")
        return False

# --- SOURCE 1: NASA ---
def get_nasa_candidates(topic):
    URL = "https://images-api.nasa.gov/search"
    candidates = []
    try:
        r = requests.get(URL, params={"q": topic, "media_type": "image", "page_size": 25}, timeout=10)
        items = r.json().get("collection", {}).get("items", [])
        
        for item in items:
            try:
                data = item["data"][0]
                nasa_id = data["nasa_id"]
                candidates.append({
                    "source": "NASA", 
                    "nasa_id": nasa_id,
                    "title": data.get("title", "NASA Image"),
                    "url": None
                })
            except: continue
    except Exception as e:
        log_debug(f"NASA Error: {e}")
    return candidates

def resolve_nasa_url(candidate):
    """Fetches the actual High-Res URL for a NASA candidate."""
    try:
        url = f"https://images-api.nasa.gov/asset/{candidate['nasa_id']}"
        r = requests.get(url, timeout=5).json()
        hrefs = [x['href'] for x in r['collection']['items']]
        # Intelligent Filter: Avoid "Satellite" if "Person" requested?
        # For now, finding the largest JPG is the safest heuristic for quality.
        return next((u for u in hrefs if "~orig" in u or "~large" in u), hrefs[0])
    except: return None

# --- SOURCE 2: WIKIMEDIA ---
def get_wiki_candidates(topic):
    URL = "https://commons.wikimedia.org/w/api.php"
    search_q = f"{topic} diagram" if topic in ["Mitochondria", "Neuron"] else topic
    
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"File:{search_q}", "gsrnamespace": 6, "gsrlimit": 40,
        "prop": "imageinfo", "iiprop": "url|size|mime"
    }
    headers = {"User-Agent": "VernacularScienceBot/1.0"}
    candidates = []
    
    try:
        r = requests.get(URL, params=params, headers=headers, timeout=10)
        pages = r.json().get("query", {}).get("pages", {}).values()
        
        for p in pages:
            if "imageinfo" not in p: continue
            info = p["imageinfo"][0]
            w, h = info.get("width", 0), info.get("height", 0)
            mime = info.get("mime", "")
            
            if "pdf" in mime or "djvu" in mime: continue
            
            # Metadata Filter
            ratio = w / h if h > 0 else 0
            if ratio >= 1.45 and w >= 1000:
                candidates.append({
                    "source": "WIKI",
                    "url": info["url"],
                    "width": w,
                    "height": h,
                    "ratio": ratio
                })
    except Exception as e:
        log_debug(f"Wiki Error: {e}")
    return candidates

# --- SOURCE 3: PEXELS (New) ---
def get_pexels_candidates(topic):
    if not PEXELS_API_KEY:
        log_debug("  [SKIP] Pexels skipped (No API Key set)")
        return []
        
    URL = "https://api.pexels.com/v1/search"
    headers = {"Authorization": PEXELS_API_KEY}
    params = {"query": topic, "per_page": 20, "orientation": "landscape", "size": "large"}
    candidates = []
    
    try:
        r = requests.get(URL, headers=headers, params=params, timeout=10)
        if r.status_code == 200:
            photos = r.json().get("photos", [])
            for p in photos:
                candidates.append({
                    "source": "PEXELS",
                    "url": p["src"]["original"], 
                    "width": p["width"],
                    "height": p["height"],
                    "photographer": p["photographer"]
                })
        else:
            log_debug(f"Pexels API Error: {r.status_code}")
    except Exception as e:
        log_debug(f"Pexels Exception: {e}")
        
    return candidates

# --- MAIN CONTROLLER ---
def process_topic(topic):
    log_debug(f"\n--- Sourcing Visuals for: {topic} ---")
    
    # 1. GATHER
    wiki = get_wiki_candidates(topic)
    nasa = get_nasa_candidates(topic)
    pexels = get_pexels_candidates(topic)
    
    log_debug(f"  Candidates: NASA={len(nasa)}, Wiki={len(wiki)}, Pexels={len(pexels)}")
    
    # 2. SELECT (Greedy Round Robin)
    selected = []
    
    # Priority 1: High Quality Pexels (Modern B-Roll)
    if pexels: selected.append(pexels[0])
    
    # Priority 2: NASA (Scientific Accuracy)
    if nasa:
        url = resolve_nasa_url(nasa[0])
        if url: 
            nasa[0]['url'] = url
            selected.append(nasa[0])
            
    # Priority 3: Wikimedia (Diagrams/Specifics)
    if wiki: selected.append(wiki[0])
    
    # Fill remaining slots using 'the more the better' logic (Up to 5 total)
    pool = pexels[1:] + wiki[1:] + nasa[1:]
    
    # Random shuffle pool for variety if multiple candidates exist?
    # No, keep quality order.
    
    if len(selected) < 5:
        for c in pool:
            if len(selected) >= 5: break
            if c['source'] == "NASA" and not c.get('url'):
                 u = resolve_nasa_url(c)
                 if u: c['url'] = u
                 else: continue
            selected.append(c)
            
    # 3. DOWNLOAD
    if not selected:
        log_debug("  [FAIL] No images found across all sources.")
        return

    for i, img in enumerate(selected):
        safe_name = f"{topic.replace(' ', '_')}_{i+1}_{img['source']}.jpg"
        log_debug(f"  Downloading {safe_name} from {img['source']}...")
        if download_file(img['url'], safe_name, img['source']):
            log_debug(f"    -> [OK]")
        else:
            log_debug(f"    -> [FAIL]")

# EXECUTION
topics = ["Jupiter", "Mitochondria", "Indus Valley Civilization"]
log_debug("Starting Multi-Source Downloader (NASA + Wiki + Pexels)...")

for t in topics:
    process_topic(t)

log_debug("\nJob Complete.")
