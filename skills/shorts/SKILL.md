---
name: shorts
description: Writes the day's short-form video scripts (YouTube Shorts, TikTok, Reels, Facebook) for the buyer to film or record: finds the ideas most likely to go viral, writes and scores hooks, scripts each video beat by beat with on-screen text and shots, and learns every week from how the posted videos did. Use when the user types /yeez:shorts, asks for video ideas, hooks or short-form scripts, or as part of /yeez:run when short-form is set up.
---

# Yeez: shorts

## Load your Yeez version first

Yeez's instructions come from yeez.ai, in the version your license covers.

1. Call the Yeez tool `get_bundle` (pass `os`: mac, linux or windows). It returns your `version`, a `folder` and a `command`.
2. If that folder doesn't have a `skills` folder yet, run the `command` in the terminal. It downloads your version once (a few MB) and notes it in `~/.yeez/current`.
3. Read `<folder>/skills/shorts/SKILL.md` and follow it exactly, with everything it links to. In those instructions, "this skill's folder" means `<folder>/skills/shorts`, other skills are in `<folder>/skills/`, and helper agents' instructions are in `<folder>/agents/`.

If you can't run commands here, or the download is blocked, call `get_skill` with this skill's name instead and follow what it returns; when its instructions use a script or file, get it with `get_bundle_file` (its path inside the version, e.g. `skills/learn/scripts/yeez_data.py`) and save it at `<folder>/<that path>`. If `get_bundle` says there's no license or no version, stop and tell the user what it said.
