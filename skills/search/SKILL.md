---
name: search
description: The Yeez search lane. For sites Google already trusts (decided from each site's own Search Console data), plans and writes this week's articles built for Google search, saves them for the buyer's approval, and reports how the buyer's sites do in Google Search, Discover and Google News. Use when the user types /yeez:search, asks about SEO, Google, search traffic or Search Console, or from the Articles task and daily run when a site has search articles left this week.
---

# Yeez: search

## Load your Yeez version first

Yeez's instructions come from yeez.ai, in the version your license covers.

1. Call the Yeez tool `get_bundle` (pass `os`: mac, linux or windows). It returns your `version`, a `folder` and a `command`.
2. If that folder doesn't have a `skills` folder yet, run the `command` in the terminal. It downloads your version once (a few MB) and notes it in `~/.yeez/current`.
3. Read `<folder>/skills/search/SKILL.md` and follow it exactly, with everything it links to. In those instructions, "this skill's folder" means `<folder>/skills/search`, other skills are in `<folder>/skills/`, and helper agents' instructions are in `<folder>/agents/`.

If you can't run commands here, or the download is blocked, call `get_skill` with this skill's name instead and follow what it returns; when its instructions use a script or file, get it with `get_bundle_file` (its path inside the version, e.g. `skills/learn/scripts/yeez_data.py`) and save it at `<folder>/<that path>`. If `get_bundle` says there's no license or no version, stop and tell the user what it said.
