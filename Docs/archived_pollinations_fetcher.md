# Archived Pollinations.ai Fetcher

This code was used to generate images via Pollinations.ai. It was deprecated in March 2026 due to changes in their credit system.

```python
# Rate limit image is always exactly this size - used to detect fake 200s
_POLLEN_RATE_LIMIT_SIZE = 1396224  # ~1363.5 KB

POLLINATIONS_MODEL_CASCADE = [
    "gptimage",     # GPT Image 1 Mini — best quality, cinematic (75/day)
    "imagen-4",     # Imagen 4 Alpha — great quality, third-party proxy (350/day)
    "klein",        # FLUX.2 Klein 4B — reliable, good quality (150/day)
    "flux",         # Flux Schnell — cheap fallback (5000/day)
]

def fetch_pollinations(query: str, limit: int = 1) -> list:
    """Generate an image using Pollinations.ai with model cascade.

    Tries models in quality order: gptimage -> imagen-4 -> klein -> flux.
    Falls through to next model on failure (402/429/timeout).
    """
    global _ai_gen_usage_count

    cache_key = ("pollinations", query)
    if cache_key in _query_cache:
        print(f"      [Pollinations] Cache hit for '{query}'")
        return _query_cache[cache_key]

    if not POLLINATIONS_API_KEY:
        print(f"      [Pollinations] No API key configured, skipping")
        return []

    headers = {"Authorization": f"Bearer {POLLINATIONS_API_KEY}"}
    results = []

    for model in POLLINATIONS_MODEL_CASCADE:
        url = f"https://gen.pollinations.ai/image/{quote(query)}?model={model}&width=1024&height=1024&seed=-1"

        try:
            _ai_gen_usage_count += 1
            print(f"      [Pollinations/{model}] Generating image #{_ai_gen_usage_count}: '{query[:60]}'")

            r = requests.get(url, headers=headers, timeout=180)

            if r.status_code == 200 and "image" in r.headers.get("content-type", ""):
                if abs(len(r.content) - _POLLEN_RATE_LIMIT_SIZE) < 1024:
                    print(f"      [Pollinations/{model}] Rate limited (got rate limit image)")
                    continue
                results.append({
                    "source": "pollinations",
                    "type": "image",
                    "url": "raw_bytes",
                    "width": 1024,
                    "height": 1024,
                    "title": f"Pollinations ({model}): {query[:60]}",
                    "_raw": r.content
                })
                print(f"      [Pollinations/{model}] Generated 1 image ({len(r.content)/1024:.0f} KB)")
                break  # Success — stop cascade
            elif r.status_code == 402:
                print(f"      [Pollinations/{model}] Credits exhausted, trying next model...")
                continue
            elif r.status_code == 429:
                print(f"      [Pollinations/{model}] Rate limited, trying next model...")
                continue
            else:
                print(f"      [Pollinations/{model}] HTTP {r.status_code}: {r.text[:200]}")
                continue
        except requests.exceptions.Timeout:
            print(f"      [Pollinations/{model}] Timeout (>180s), trying next model...")
            continue
        except Exception as e:
            print(f"      [Pollinations/{model}] Error: {e}")
            continue

    _query_cache[cache_key] = results
    return results
```
