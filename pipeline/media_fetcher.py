"""
Multi-Source Media Fetcher v2
=============================
Smart media fetching with query caching and sequential cascade.

Priority (sequential - stops on first hit):
0. OpenAI gpt-image-2 (Primary AI - Production tier - cheaper & faster)
1. Hugging Face FLUX.1-schnell (Secondary AI - Free tier)
2. ImageRouter.io FLUX (backup AI gen - needs deposit, 50/day free after)
3. Wikimedia Commons (free, unlimited, educational diagrams)
4. Unsplash (free tier, high-quality photos)
5. OpenWebNinja Google Images (PREMIUM - 50/month, best coverage)
6. Pexels (free tier, stock photos + videos)
7. Pixabay (free tier, stock photos + videos)
8. NASA (free, space/science only)
"""

import os
import base64
import requests
import time
from urllib.parse import quote
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO
from openai import OpenAI

# Allow large images from trusted sources (Wikimedia/NASA astronomy photos)
Image.MAX_IMAGE_PIXELS = 200_000_000 

# =============================================================================
# API KEYS
# =============================================================================
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "")
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY", "")
UNSPLASH_ACCESS_KEY = os.getenv("UNSPLASH_ACCESS_KEY", "")
OPENWEBNINJA_API_KEY = os.getenv("OPENWEBNINJA_API_KEY", "")
IMAGEROUTER_API_KEY = os.getenv("IMAGEROUTER_API_KEY", "")
HF_TOKEN = os.getenv("HF_TOKEN", "")
OPENAI_API_KEY = os.getenv("OPEN_AI", "")

# Initialize OpenAI client if available
openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

# =============================================================================
# CONFIG
# =============================================================================
MIN_WIDTH, MIN_HEIGHT = 400, 300
WIKI_MIN_WIDTH, WIKI_MIN_HEIGHT = 400, 300
REQUEST_TIMEOUT = 15
USER_AGENT = "ScienceVideoBot/1.0 (Educational Project)"

_query_cache = {}       
_google_usage_count = 0  
_ai_gen_usage_count = 0  

# =============================================================================
# HELPERS
# =============================================================================
_NOISE_WORDS = {"simple", "diagram", "illustration", "beautiful", "professional", "modern", "detailed", "high-quality", "realistic", "abstract", "concept", "background", "wallpaper", "stock", "photo", "image", "picture", "graphic", "visual", "close-up", "closeup", "macro", "wide", "aerial", "view"}

def simplify_query(query: str) -> str:
    words = query.lower().split()
    core = [w for w in words if w not in _NOISE_WORDS and len(w) > 2]
    return " ".join(core) if core else query

def make_wiki_queries(query: str) -> list:
    simplified = simplify_query(query)
    variations = [simplified]
    words = simplified.split()
    if len(words) > 2: variations.append(" ".join(words[:2]))
    seen = set()
    return [x for x in variations if not (x in seen or seen.add(x))]

# =============================================================================
# SOURCE: HUGGING FACE (Primary AI)
# =============================================================================
def fetch_huggingface(query: str, limit: int = 1) -> list:
    """Generate image via Hugging Face Inference API (FLUX.1-schnell)."""
    global _ai_gen_usage_count
    cache_key = ("huggingface", query)
    if cache_key in _query_cache: return _query_cache[cache_key]
    if not HF_TOKEN: return []

    API_URL = "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell"
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {"inputs": query}

    results = []
    try:
        _ai_gen_usage_count += 1
        print(f"      [HuggingFace] Generating image #{_ai_gen_usage_count}: '{query[:60]}'")
        
        response = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        
        if response.status_code == 200:
            results.append({
                "source": "huggingface",
                "type": "image",
                "url": "raw_bytes",
                "width": 1024,
                "height": 1024,
                "title": f"HF/FLUX: {query[:60]}",
                "_raw": response.content
            })
            print(f"      [HuggingFace] Success ({len(response.content)/1024:.0f} KB)")
        else:
            print(f"      [HuggingFace] Failed ({response.status_code}): {response.text[:100]}")
            
    except Exception as e:
        print(f"      [HuggingFace] Error: {e}")

    _query_cache[cache_key] = results
    return results

# =============================================================================
# SOURCE: IMAGEROUTER.IO
# =============================================================================
def fetch_ai_image(query: str, limit: int = 1) -> list:
    global _ai_gen_usage_count
    cache_key = ("ai_gen", query)
    if cache_key in _query_cache: return _query_cache[cache_key]
    if not IMAGEROUTER_API_KEY: return []
    url = "https://api.imagerouter.io/v1/openai/images/generations"
    headers = {"Authorization": f"Bearer {IMAGEROUTER_API_KEY}", "Content-Type": "application/json"}
    body = {"model": "black-forest-labs/FLUX-2-klein-4b:free", "prompt": query}
    results = []
    try:
        _ai_gen_usage_count += 1
        r = requests.post(url, headers=headers, json=body, timeout=60)
        if r.status_code == 200:
            for item in r.json().get("data", []):
                img_url = item.get("url", "")
                if img_url: results.append({"source": "ai_generated", "type": "image", "url": img_url, "width": 1024, "height": 1024, "title": f"AI: {query[:60]}"})
    except Exception as e: print(f"      [AI Gen] Error: {e}")
    _query_cache[cache_key] = results
    return results

# =============================================================================
# SOURCE: WIKIMEDIA COMMONS
# =============================================================================
def fetch_wikimedia(query: str, limit: int = 5) -> list:
    cache_key = ("wikimedia", query)
    if cache_key in _query_cache: return _query_cache[cache_key]
    url = "https://commons.wikimedia.org/w/api.php"
    results = []
    for q in make_wiki_queries(query):
        if len(results) >= limit: break
        params = {"action": "query", "format": "json", "generator": "search", "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": limit * 3, "prop": "imageinfo", "iiprop": "url|size|mime"}
        try:
            r = requests.get(url, params=params, headers={"User-Agent": USER_AGENT}, timeout=REQUEST_TIMEOUT)
            pages = r.json().get("query", {}).get("pages", {}).values()
            for p in pages:
                info = p.get("imageinfo", [{}])[0]
                if not info or any(x in info.get("mime", "") for x in ["pdf", "djvu", "gif", "tiff"]): continue
                if info.get("width", 0) >= WIKI_MIN_WIDTH:
                    results.append({"source": "wikimedia", "type": "image", "url": info["url"], "width": info["width"], "height": info["height"], "title": p.get("title", "")})
            time.sleep(0.5)
        except Exception:
            continue
    _query_cache[cache_key] = results[:limit]
    return results[:limit]

# =============================================================================
# REMAINING SOURCES (NASA, PEXELS, UNSPLASH, PIXABAY, GOOGLE)
# =============================================================================
def fetch_nasa(query: str, limit: int = 5) -> list:
    cache_key = ("nasa", query)
    if cache_key in _query_cache: return _query_cache[cache_key]
    url = "https://images-api.nasa.gov/search"
    results = []
    try:
        r = requests.get(url, params={"q": query, "media_type": "image"}, timeout=REQUEST_TIMEOUT)
        for item in r.json().get("collection", {}).get("items", [])[:limit]:
            nasa_id = item["data"][0]["nasa_id"]
            asset_r = requests.get(f"https://images-api.nasa.gov/asset/{nasa_id}", timeout=5)
            hrefs = [x["href"] for x in asset_r.json()["collection"]["items"]]
            img_url = next((u for u in hrefs if "large" in u.lower() and u.endswith(".jpg")), next((u for u in hrefs if u.endswith(".jpg")), None))
            if img_url: results.append({"source": "nasa", "type": "image", "url": img_url, "width": 1920, "height": 1080, "title": item["data"][0].get("title", "")})
    except Exception:
        pass
    _query_cache[cache_key] = results
    return results

def fetch_pexels_images(query: str, limit: int = 5) -> list:
    url = "https://api.pexels.com/v1/search"
    headers = {"Authorization": PEXELS_API_KEY}
    try:
        r = requests.get(url, headers=headers, params={"query": query, "per_page": limit}, timeout=15)
        return [{"source": "pexels", "type": "image", "url": p["src"]["original"], "width": p["width"], "height": p["height"], "title": p.get("alt", "")} for p in r.json().get("photos", [])]
    except Exception:
        return []

def fetch_pexels_videos(query: str, limit: int = 3) -> list:
    url = "https://api.pexels.com/videos/search"
    headers = {"Authorization": PEXELS_API_KEY}
    try:
        r = requests.get(url, headers=headers, params={"query": query, "per_page": limit}, timeout=15)
        vids = []
        for v in r.json().get("videos", []):
            f = next((f for f in v["video_files"] if f.get("width", 0) >= 1280), None)
            if f: vids.append({"source": "pexels", "type": "video", "url": f["link"], "width": f["width"], "height": f["height"], "duration": v["duration"]})
        return vids
    except Exception:
        return []

def fetch_unsplash(query: str, limit: int = 5) -> list:
    url = "https://api.unsplash.com/search/photos"
    headers = {"Authorization": f"Client-ID {UNSPLASH_ACCESS_KEY}"}
    try:
        r = requests.get(url, headers=headers, params={"query": query, "per_page": limit}, timeout=15)
        return [{"source": "unsplash", "type": "image", "url": p["urls"]["full"], "width": p["width"], "height": p["height"], "title": p.get("alt_description", "")} for p in r.json().get("results", [])]
    except Exception:
        return []

def fetch_pixabay_images(query: str, limit: int = 5) -> list:
    url = "https://pixabay.com/api/"
    try:
        r = requests.get(url, params={"key": PIXABAY_API_KEY, "q": query, "per_page": limit}, timeout=15)
        return [{"source": "pixabay", "type": "image", "url": h["largeImageURL"], "width": h.get("imageWidth", 1920), "height": h.get("imageHeight", 1080), "title": h.get("tags", "")} for h in r.json().get("hits", [])]
    except Exception:
        return []

def fetch_pixabay_videos(query: str, limit: int = 3) -> list:
    url = "https://pixabay.com/api/videos/"
    try:
        r = requests.get(url, params={"key": PIXABAY_API_KEY, "q": query, "per_page": limit}, timeout=15)
        vids = []
        for h in r.json().get("hits", []):
            large = h.get("videos", {}).get("large", h.get("videos", {}).get("medium", {}))
            if large.get("url"): vids.append({"source": "pixabay", "type": "video", "url": large["url"], "width": large.get("width", 1920), "height": large.get("height", 1080), "duration": h["duration"]})
        return vids
    except Exception:
        return []

def fetch_google_images(query: str, limit: int = 5) -> list:
    global _google_usage_count
    if not OPENWEBNINJA_API_KEY: return []
    _google_usage_count += 1
    url = "https://api.openwebninja.com/realtime-image-search/v1/search"
    try:
        r = requests.get(url, headers={"x-api-key": OPENWEBNINJA_API_KEY}, params={"query": query, "limit": limit}, timeout=15)
        return [{"source": "google", "type": "image", "url": i["url"], "width": i.get("width", 1920), "height": i.get("height", 1080), "title": i.get("title", "")} for i in r.json().get("data", [])]
    except Exception:
        return []

# =============================================================================
# SMART CASCADE
# =============================================================================
# =============================================================================
# SOURCE: OPENAI (Primary Professional AI)
# =============================================================================
def fetch_openai_image(query: str, limit: int = 1, size: str = "1024x1024") -> list:
    """Generate image via OpenAI gpt-image-2 (cheaper, faster, better text)."""
    global _ai_gen_usage_count
    cache_key = ("openai", query)
    if cache_key in _query_cache: return _query_cache[cache_key]
    if not openai_client: return []

    results = []
    try:
        _ai_gen_usage_count += 1
        print(f"      [OpenAI] Generating image #{_ai_gen_usage_count}: '{query[:60]}'")
        
        # Note: GPT-image-2 charges per image based on resolution and quality.
        response = openai_client.images.generate(
            model="gpt-image-2",
            prompt=query,
            n=1, # Strict budget: only one image
            size=size,
            quality="low" # Lowest setting as requested
        )
        
        first_item = response.data[0]
        
        # Handle both URL and Base64 just in case, though gpt-image-1.5 defaults to b64
        if hasattr(first_item, 'b64_json') and first_item.b64_json:
            raw_data = base64.b64decode(first_item.b64_json)
            results.append({
                "source": "openai",
                "type": "image",
                "url": "local_base64",
                "width": 1024,
                "height": 1024,
                "title": f"GPT-2: {query[:60]}",
                "_raw": raw_data
            })
            print(f"      [OpenAI] Success (B64: {len(raw_data)/1024:.0f} KB)")
        elif hasattr(first_item, 'url') and first_item.url:
            results.append({
                "source": "openai",
                "type": "image",
                "url": first_item.url,
                "width": 1024,
                "height": 1024,
                "title": f"GPT-2: {query[:60]}"
            })
            print(f"      [OpenAI] Success (URL)")
            
    except Exception as e:
        print(f"      [OpenAI] Error: {e}")

    _query_cache[cache_key] = results
    return results

# =============================================================================
# SMART CASCADE
# =============================================================================
IMAGE_CASCADE = [
    ("openai", fetch_openai_image), # Professional AI at the top
    ("huggingface", fetch_huggingface),
    ("ai_gen", fetch_ai_image),
    ("wikimedia", fetch_wikimedia),
    ("unsplash", fetch_unsplash),
    ("google", fetch_google_images),
    ("pexels", fetch_pexels_images),
    ("pixabay", fetch_pixabay_images),
    ("nasa", fetch_nasa),
]

VIDEO_CASCADE = [("pexels", fetch_pexels_videos), ("pixabay", fetch_pixabay_videos)]

def fetch_media(query: str, num_images: int = 1, num_videos: int = 0, preferred_sources: list = None, skip_premium: bool = False, size: str = "1024x1024") -> dict:
    print(f"   [Cascade] Fetching for: '{query}'")
    all_images, all_videos = [], []
    
    cascade = []
    if preferred_sources:
        for s in preferred_sources:
            match = next((x for x in IMAGE_CASCADE if x[0] == s), None)
            if match: cascade.append(match)
        for x in IMAGE_CASCADE:
            if x[0] not in preferred_sources: cascade.append(x)
    else: cascade = list(IMAGE_CASCADE)
    
    if skip_premium: cascade = [x for x in cascade if x[0] != "google"]

    if num_images > 0:
        for name, fetcher in cascade:
            try:
                if name == "openai":
                    res = fetcher(query, limit=num_images, size=size)
                else:
                    res = fetcher(query, limit=num_images)
                if res:
                    all_images.extend(res)
                    print(f"      [Cascade] Success: {name}")
                    break
            except Exception:
                continue

    if num_videos > 0:
        for name, fetcher in VIDEO_CASCADE:
            try:
                res = fetcher(query, limit=num_videos)
                if res:
                    all_videos.extend(res)
                    break
            except Exception:
                continue

    return {"images": all_images[:num_images], "videos": all_videos[:num_videos]}

def get_google_usage(): return _google_usage_count
def get_ai_gen_usage(): return _ai_gen_usage_count
def clear_cache():
    global _query_cache, _google_usage_count, _ai_gen_usage_count
    _query_cache.clear()
    print("   [Cache] Cleared session cache")

def download_media(media_item: dict, output_path: str) -> bool:
    try:
        if "_raw" in media_item:
            img = Image.open(BytesIO(media_item["_raw"]))
            if img.mode != 'RGB': img = img.convert('RGB')
            img.save(output_path, "JPEG", quality=90)
            return True
        r = requests.get(media_item["url"], headers={"User-Agent": USER_AGENT}, timeout=60)
        if media_item["type"] == "image":
            img = Image.open(BytesIO(r.content))
            if img.mode != 'RGB': img = img.convert('RGB')
            img.save(output_path, "JPEG", quality=90)
        else:
            with open(output_path, "wb") as f: f.write(r.content)
        return True
    except Exception:
        return False

def fetch_and_download(queries: list, output_dir: str, images_per_query: int = 1, include_videos: bool = False) -> dict:
    os.makedirs(output_dir, exist_ok=True)
    imgs, vids = [], []
    for i, q in enumerate(queries):
        res = fetch_media(q, num_images=images_per_query, num_videos=1 if include_videos else 0)
        for img in res["images"]:
            path = os.path.join(output_dir, f"{i+1}_{q[:20].replace(' ','_')}_{img['source']}.jpg")
            if download_media(img, path): imgs.append(path)
        for vid in res["videos"]:
            path = os.path.join(output_dir, f"{i+1}_{q[:20].replace(' ','_')}_{vid['source']}.mp4")
            if download_media(vid, path): vids.append(path)
    return {"images": imgs, "videos": vids}

if __name__ == "__main__":
    print("MEDIA FETCHER v2 (Hugging Face Priority)")
    r = fetch_media("deep space nebula", num_images=1)
    print(f"Result: {r['images'][0]['source'] if r['images'] else 'Fail'}")
