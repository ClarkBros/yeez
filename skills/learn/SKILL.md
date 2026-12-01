---
name: learn
description: Pulls the buyer's real numbers (NewsBreak straight from the dashboard, MSN, Yahoo, SmartNews and analytics exports, Search Console), reads their sites, and works out what actually gets views on each site — topics, headline shapes, best articles, publish hours — then saves it as the site profile and this week's marching orders that every run follows. Use during setup (after sites are connected), when the user types /yeez:learn, says "pull my numbers" or "what's working", in the Monday review, and at the start of the daily run for a quick NewsBreak refresh.
---

# Yeez: learn

## Load your Yeez version first

Yeez's instructions come from yeez.ai, in the version your license covers.

1. Call the Yeez tool `get_bundle` (pass `os`: mac, linux or windows). It returns your `version`, a `folder` and a `command`.
2. If that folder doesn't have a `skills` folder yet, run the `command` in the terminal. It downloads your version once (a few MB) and notes it in `~/.yeez/current`.
3. Read `<folder>/skills/learn/SKILL.md` and follow it exactly, with everything it links to. In those instructions, "this skill's folder" means `<folder>/skills/learn`, other skills are in `<folder>/skills/`, and helper agents' instructions are in `<folder>/agents/`.

If you can't run commands here, or the download is blocked, call `get_skill` with this skill's name instead and follow what it returns; when its instructions use a script or file, get it with `get_bundle_file` (its path inside the version, e.g. `skills/learn/scripts/yeez_data.py`) and save it at `<folder>/<that path>`. If `get_bundle` says there's no license or no version, stop and tell the user what it said.
