import requests
import os
import json
import urllib.parse

class ScientificMediaScraper:
    def __init__(self, output_dir="media_assets"):
        self.output_dir = output_dir
        self.credits_data = [] # Stores metadata for the stitching phase
        
        # Create output folders
        self.image_dir = os.path.join(output_dir, "images")
        self.video_dir = os.path.join(output_dir, "videos")
        os.makedirs(self.image_dir, exist_ok=True)
        os.makedirs(self.video_dir, exist_ok=True)

    def download_file(self, url, filename, folder_path):
        """Helper to download and save media"""
        try:
            response = requests.get(url, stream=True)
            if response.status_code == 200:
                file_path = os.path.join(folder_path, filename)
                with open(file_path, 'wb') as f:
                    for chunk in response.iter_content(1024):
                        f.write(chunk)
                return file_path
            return None
        except Exception as e:
            print(f"Error downloading {url}: {e}")
            return None

    def search_nasa(self, query):
        """Searches NASA Image and Video Library API"""
        print(f"Searching NASA for: {query}")
        base_url = "https://images-api.nasa.gov/search"
        
        # We ask for 5 items to keep POC fast
        params = {"q": query, "media_type": "image,video", "page_size": 5}
        
        try:
            response = requests.get(base_url, params=params)
            data = response.json()
            
            items = data.get("collection", {}).get("items", [])
            
            for item in items:
                data_ref = item.get("data", [])[0]
                links = item.get("links", [])[0]
                
                title = data_ref.get("title", "Untitled")
                nasa_id = data_ref.get("nasa_id")
                
                # Determine file type
                href = links.get("href")
                if href.endswith("~small.jpg") or href.endswith("~thumb.jpg"):
                    # NASA API returns a thumb, we need to construct the original link usually
                    # Or simpler: fetch the manifest.json for this item to get the original
                    manifest_url = f"https://images-api.nasa.gov/asset/{nasa_id}"
                    manifest_resp = requests.get(manifest_url).json()
                    collection = manifest_resp.get("collection", {})
                    items_list = collection.get("items", [])
                    
                    # Try to find a large image or mp4
                    download_url = None
                    file_type = "image"
                    
                    for asset in items_list:
                        if "orig" in asset.get("href", ""):
                            download_url = asset["href"]
                        elif ".mp4" in asset.get("href", "") and download_url is None:
                            download_url = asset["href"]
                            file_type = "video"
                            
                    if download_url:
                        ext = "jpg" if file_type == "image" else "mp4"
                        local_filename = f"nasa_{nasa_id}.{ext}"
                        folder = self.video_dir if file_type == "video" else self.image_dir
                        
                        saved_path = self.download_file(download_url, local_filename, folder)
                        
                        if saved_path:
                            # NASA is Public Domain, but we save metadata just in case
                            self.credits_data.append({
                                "source": "NASA",
                                "file": local_filename,
                                "type": file_type,
                                "title": title,
                                "license": "Public Domain",
                                "author": "NASA",
                                "url": download_url
                            })
                            print(f" -> Saved: {local_filename}")

        except Exception as e:
            print(f"NASA Search Failed: {e}")

    def search_wikimedia(self, query):
        """Searches Wikimedia Commons for diagrams"""
        print(f"Searching Wikimedia for: {query}")
        # Wikimedia API is complex. We use 'generator=search' to find files (namespace=6)
        base_url = "https://commons.wikimedia.org/w/api.php"
        
        params = {
            "action": "query",
            "generator": "search",
            "gsrsearch": query,
            "gsrlimit": "5",
            "gsrnamespace": "6", # 6 is the File namespace
            "prop": "imageinfo",
            "iiprop": "url|extmetadata", # Get URL and License/Author info
            "format": "json"
        }
        
        try:
            response = requests.get(base_url, params=params)
            data = response.json()
            
            if "query" not in data:
                print("No results found on Wikimedia.")
                return

            pages = data["query"]["pages"]
            
            for page_id, page_data in pages.items():
                title = page_data["title"] # e.g., "File:Diagram.jpg"
                imageinfo = page_data["imageinfo"][0]
                url = imageinfo["url"]
                extmeta = imageinfo["extmetadata"]
                
                # Extract Metadata for Attribution
                license_name = extmeta.get("LicenseShortName", {}).get("value", "Unknown")
                artist = extmeta.get("Artist", {}).get("value", "Unknown").strip() 
                # Clean up artist string (Wikimedia often adds HTML links in artist field)
                # Simple clean up for POC:
                if "<" in artist: artist = artist.split("<")[0] 
                
                # Basic check for free usage
                # You might want to filter out 'Fair Use' here if you want to be safe
                is_free = "Public domain" in license_name or "CC" in license_name
                
                # Logic: Even if copyright, we download for POC eval, but flag it
                local_filename = f"wiki_{page_id}.jpg" # Wikimedia previews are usually jpg
                
                saved_path = self.download_file(url, local_filename, self.image_dir)
                
                if saved_path:
                    self.credits_data.append({
                        "source": "Wikimedia",
                        "file": local_filename,
                        "type": "image",
                        "title": title,
                        "license": license_name,
                        "author": artist,
                        "url": url
                    })
                    print(f" -> Saved: {local_filename} (License: {license_name})")

        except Exception as e:
            print(f"Wikimedia Search Failed: {e}")

    def save_credits(self):
        """Saves the metadata to a JSON file for the stitching phase"""
        with open(os.path.join(self.output_dir, "credits.json"), "w") as f:
            json.dump(self.credits_data, f, indent=4)
        print(f"\nMetadata saved to {self.output_dir}/credits.json")

# --- EXECUTION ---
if __name__ == "__main__":
    scraper = ScientificMediaScraper()
    
    # POC INPUT: Define your topics
    # Note: Even if video is Hindi, the search terms should be English for these APIs
    topics = ["Mitochondria", "Black Hole", "Solar System"]
    
    for topic in topics:
        scraper.search_nasa(topic)
        scraper.search_wikimedia(topic)
    
    scraper.save_credits()