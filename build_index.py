import os
import json
import requests
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(dotenv_path=Path(__file__).parent / ".env") # Reads .env file from same place as origin folder

API_KEY = os.getenv("BUNGIE_API_KEY")  # Comes from .env file

# Bungie endpoint that tells you where to find the actual weapon data files
MANIFEST_URL = "https://www.bungie.net/Platform/Destiny2/Manifest/"

# Allowed item types for the plugin to index (weapons, mods, and armor mods) so the search results doesnt get bloated
ALLOWED_TYPES = {
    "Auto Rifle", "Hand Cannon", "Pulse Rifle", "Scout Rifle", "Sidearm",
    "Submachine Gun", "Fusion Rifle", "Linear Fusion Rifle", "Shotgun",
    "Sniper Rifle", "Machine Gun", "Rocket Launcher", "Grenade Launcher",
    "Trace Rifle", "Glaive", "Sword", "Combat Bow",
    "Trait", "Enhanced Trait", "Origin Trait", "Enhanced Origin Trait",
    "Intrinsic", "Enhanced Intrinsic", "Weapon Mod", "Enhanced Weapon Mod",
    "Barrel", "Enhanced Barrel", "Launcher Barrel", "Enhanced Launcher Barrel",
    "Magazine", "Enhanced Magazine", "Scope", "Sight", "Guard", "Enhanced Guard",
    "Blade", "Enhanced Blade", "Bowstring", "Enhanced Bowstring", "Battery",
    "Enhanced Battery", "Bolt", "Enhanced Bolt", "Haft", "Enhanced Haft",
    "Rail", "Enhanced Rail", "Stock", "Enhanced Stock", "Grip", "Grips",
    "Enhanced Grip", "Handle", "Tang", "Arrow", "Enhanced Arrow",
    "Helmet Armor Mod", "Arms Armor Mod", "Chest Armor Mod", "Leg Armor Mod",
    "Class Item Armor Mod", "General Armor Mod", "Combat Mod",
    "Artifice Armor Mod", "Armor Perk",
    "Last Wish Raid Mod", "Garden of Salvation Raid Mod", "Vault of Glass Armor Mod",
    "Deep Stone Crypt Raid Mod", "Vow of the Disciple Raid Mod", "King's Fall Mod",
    "Crota's End Mod", "Root of Nightmares Armor Mod", "Salvation's Edge Armor Mod",
}

# Community-made mapping of weapon watermark icon -> season number
WATERMARK_SEASON_URL = (
    "https://raw.githubusercontent.com/DestinyItemManager/"
    "d2-additional-info/master/output/watermark-to-season.json"
)


def build_weapon_index(output_path="weapon_index.json"):
    # Ask bungie where the current item definitions file actually lives
    manifest = requests.get(MANIFEST_URL, headers={"X-API-Key": API_KEY}).json()
    item_def_path = manifest["Response"]["jsonWorldComponentContentPaths"]["en"]["DestinyInventoryItemDefinition"]

    # Download the full item definitions file (every item in the game, not just weapons)
    items = requests.get(f"https://www.bungie.net{item_def_path}").json()

    # Download the watermark -> season lookup table
    watermark_to_season = requests.get(WATERMARK_SEASON_URL).json()

    weapons = []
    for hash_id, item in items.items():
        # if item.get("itemType") not in (3, 19) or item.get("redacted"): # Skip anything that isnt a weapon or mod, and skip redacted/hidden items (old)
        # If result isnt in the allowed types list or correct itemtype; skip anything else, and skip redacted/hidden items
        if item.get("itemType") not in (3, 19) or item.get("itemTypeDisplayName") not in ALLOWED_TYPES or item.get("redacted"):
            continue

        name = item.get("displayProperties", {}).get("name")
        if not name: # Skip items with no name (usually placeholder/unused entries)
            continue

        # Figure out season by matching this item's watermark icon against the lookup table
        watermark = item.get("iconWatermark") or item.get("iconWatermarkShelved", "")
        # Manually overrides Season 29 items to show S29 instead of S28, otherwise uses the lookup table to find the season number
        season = 29 if watermark == "/common/destiny2_content/icons/e78fd9419f99464816ac8f628bc3c4af.png" else watermark_to_season.get(watermark)

        icon = item.get("displayProperties", {}).get("icon", "")
        is_holofoil = item.get("isHolofoil", False)

        weapons.append({ # Build the record that actually gets saved
            "hash": hash_id,
            "name": name,
            "type": item.get("itemTypeDisplayName", ""),
            "tier": item.get("inventory", {}).get("tierTypeName", ""),
            "season": season,
            "icon": icon,
            "holofoil": is_holofoil
        })

    # Save the finished weapon list to disk as JSON
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(weapons, f)

    # Some logs
    print(f"Wrote {len(weapons)} weapons to {output_path}")


if __name__ == "__main__":
    build_weapon_index()