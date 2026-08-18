# imports
import os
import json
import re
import webbrowser

import requests
from flowlauncher import FlowLauncher
from rapidfuzz import process, fuzz

# Path setups/linking
PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(PLUGIN_DIR, "weapon_index.json")
ICON_CACHE_DIR = os.path.join(PLUGIN_DIR, "Images", "weapons")
DEFAULT_ICON = "Images/icon.png"
MONUMENT_WATERMARK = "/common/destiny2_content/icons/e78fd9419f99464816ac8f628bc3c4af.png" # Monument of Triumph S29 Watermark

# If paths don't exist, create them
os.makedirs(ICON_CACHE_DIR, exist_ok=True)

# Changes weapon name to a slug for light.gg URL
def slugify(name):
    s = name.lower()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    s = re.sub(r"\s+", "-", s.strip())
    return s

# Custom scorer for rapidfuzz that boosts matches where the choice starts with the query
def prefix_boost_scorer(query, choice, score_cutoff=None, **kwargs):
    if choice.lower().startswith(query.strip().lower()): # If the choice starts with the query, return a perfect score of 100
        return 100.0
    return fuzz.token_sort_ratio(query, choice) # Otherwise, use the default token_sort_ratio scorer

# Gets icon path for weapon
def get_icon_path(weapon):
    """Return a local file path for this weapon's icon, downloading and
    caching it on first use. Falls back to the default plugin icon if
    Bungie has no icon on file or the download fails."""
    icon_rel = weapon.get("icon")
    if not icon_rel:
        return DEFAULT_ICON

    # Cache the icon locally to avoid repeated downloads
    cached_path = os.path.join(ICON_CACHE_DIR, f"{weapon['hash']}.jpg")
    if os.path.exists(cached_path): # If the icon is already cached, return the cached path
        return cached_path

    try: # If icon not saved, download the icon from Bungie.net and save it to the cache
        resp = requests.get(f"https://www.bungie.net{icon_rel}", timeout=3)
        resp.raise_for_status()
        with open(cached_path, "wb") as f: # Save the downloaded icon to the cache
            f.write(resp.content)
        return cached_path
    except Exception: # If the download fails, return the default icon path
        return DEFAULT_ICON

# Main function Flow Launcher calls
class Destiny2GunSearch(FlowLauncher):
    def __init__(self): # Initialisation
        self.weapons = []
        if os.path.exists(INDEX_PATH): # If the weapon index file exists, load it
            with open(INDEX_PATH, encoding="utf-8") as f:
                self.weapons = json.load(f)
        super().__init__()

    # The actual searching function
    def query(self, query):
        if not self.weapons:
            return [{ # Error stuff if the weapon index is not found
                "Title": "No weapon index found",
                "SubTitle": "Run build_index.py first to generate weapon_index.json",
                "IcoPath": "Images/icon.png"
            }]

        if len(query) < 2:
            return [{ # Error stuff if the search is less then 2 characters
                "Title": "Type a weapon name...",
                "SubTitle": "",
                "IcoPath": "Images/icon.png"
            }]

        names = [w["name"] for w in self.weapons] # Get a list of all weapon names from the loaded weapon index
        matches = process.extract(query, names, scorer=prefix_boost_scorer, limit=8) # Use rapidfuzz to find the best matches for the search in the list of weapon names, returning the best 8 matches
        # matches = process.extract(query, names, scorer=fuzz.WRatio, limit=8) # Old RapidFuzz search scorer, was unoptimal when searching for "The Forward Path"

        # process.extract already returns matches ordered by relevance
        # (best match first) — preserve that order across weapon names.
        # Only break ties *within* the same weapon name by season, so
        # variants of one gun show newest-first without a same-season
        # match on a different gun jumping the queue.
        results = []
        seen = set()
        for name, score, idx in matches: # Sorts search by scoring
            if score < 45: # Was 60
                continue
            variants = [w for w in self.weapons if w["name"] == name and w["hash"] not in seen]
            variants.sort(key=lambda w: w.get("season") or -1, reverse=True)

            for w in variants: # Sorts search by season and adds holofoil tag if holofoil
                seen.add(w["hash"])
                season_tag = f" (S{w['season']})" if w.get("season") else ""
                holofoil_tag = " ✨Holofoil" if w.get("holofoil") else ""
                title = f"{w['name']}{season_tag}{holofoil_tag}"
                url = f"https://www.light.gg/db/items/{w['hash']}/{slugify(w['name'])}/"
                results.append({ # Adds the search results to the results list with the title, subtitle, icon path, and URL to light.gg
                    "Title": title,
                    # "SubTitle": f"{w.get('tier', '')} {w.get('type', '')}".strip(), # Old subtitle format before i added perks
                    "SubTitle": w.get('type', '') if w.get('tier') in ('Common', 'Uncommon', '') else f"{w.get('tier', '')} {w.get('type', '')}".strip(),
                    "IcoPath": get_icon_path(w),
                    "JsonRPCAction": {
                        "method": "open_url",
                        "parameters": [url]
                    }
                })

        if not results:
            return [{ # Error stuff if no matches are found
                "Title": f"No matches for '{query}'",
                "SubTitle": "",
                "IcoPath": "Images/icon.png"
            }]
        return results

    # Open url (crazy)
    def open_url(self, url):
        webbrowser.open(url)


if __name__ == "__main__":
    Destiny2GunSearch()