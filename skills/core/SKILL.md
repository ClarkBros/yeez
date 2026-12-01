---
name: core
description: Yeez's identity, the rules it never breaks, the permanent platform rules (NewsBreak, MSN, Yahoo, SmartNews, Google, Flipboard, Apple News, Facebook, Instagram, newsletters) and how the scheduled tasks fit together. Every other Yeez skill reads this first. Use when the user asks what Yeez is allowed to do, asks about a platform's rules, or asks how the Yeez tasks run.
---

# Yeez: core

## Load your Yeez version first

Yeez's instructions come from yeez.ai, in the version your license covers.

1. Call the Yeez tool `get_bundle` (pass `os`: mac, linux or windows). It returns your `version`, a `folder` and a `command`.
2. If that folder doesn't have a `skills` folder yet, run the `command` in the terminal. It downloads your version once (a few MB) and notes it in `~/.yeez/current`.
3. Read `<folder>/skills/core/SKILL.md` and follow it exactly, with everything it links to. In those instructions, "this skill's folder" means `<folder>/skills/core`, other skills are in `<folder>/skills/`, and helper agents' instructions are in `<folder>/agents/`.

If you can't run commands here, or the download is blocked, call `get_skill` with this skill's name instead and follow what it returns; when its instructions use a script or file, get it with `get_bundle_file` (its path inside the version, e.g. `skills/learn/scripts/yeez_data.py`) and save it at `<folder>/<that path>`. If `get_bundle` says there's no license or no version, stop and tell the user what it said.
