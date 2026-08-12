# Destiny 2 Gun Search — Flow Launcher Plugin

Search Destiny 2 weapons, perks, and mods, and jump straight to their [light.gg](https://www.light.gg) page.

## Install

1. Download this repo (Code → Download ZIP, or `git clone`)
2. Copy the folder into your Flow Launcher plugins directory:
   `%APPDATA%\FlowLauncher\Plugins\`
3. Restart Flow Launcher (or press F5 in the search box to reload plugins)
4. Type `d2` followed by a weapon or perk name, e.g. `d2 forbearance`

Flow Launcher will automatically install the Python dependencies listed in `requirements.txt` the first time it loads the plugin.

## Usage

- `d2 <search term>` — fuzzy search across weapons, weapon perks/mods, and armor mods
- Press Enter on a result to open its light.gg page directly
- Results are sorted by relevance, with newer season variants of the same item shown first
- ✨Holofoil weapon variants are labeled accordingly

## Rebuilding the weapon index

The included `weapon_index.json` is a snapshot and will go out of date as new seasons/items release. To rebuild it yourself:

1. Register an app at [bungie.net/en/Application](https://www.bungie.net/en/Application) to get a free API key (OAuth settings don't matter — no fields on that page need changing for this)
2. Create a `.env` file in the plugin folder containing:
   ```
   BUNGIE_API_KEY=your_key_here
   ```
3. Install dependencies: `pip install -r requirements.txt python-dotenv`
4. Run: `python build_index.py`

This regenerates `weapon_index.json` with current data.

## Credits

- Weapon/perk data from [Bungie's Destiny 2 API](https://bungie-net.github.io/)
- Season-mapping data from [DIM's d2-additional-info](https://github.com/DestinyItemManager/d2-additional-info)
- Links to [light.gg](https://www.light.gg)
