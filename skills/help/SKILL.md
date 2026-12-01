---
name: help
description: Explains what Yeez does, which commands are available, and where the user's setup stands, and answers how-to questions (which AI model each scheduled task should use, usage limits, change or delete a scheduled task, missed runs, change articles a day or publish times, give Yeez a rule, log in for Learn, turn search articles on or off). Use when the user types /yeez:help, asks what Yeez can do, or asks how to do something with Yeez or its scheduled tasks.
---

# Yeez: help

## Load your Yeez version first

Yeez's instructions come from yeez.ai, in the version your license covers.

1. Call the Yeez tool `get_bundle` (pass `os`: mac, linux or windows). It returns your `version`, a `folder` and a `command`.
2. If that folder doesn't have a `skills` folder yet, run the `command` in the terminal. It downloads your version once (a few MB) and notes it in `~/.yeez/current`.
3. Read `<folder>/skills/help/SKILL.md` and follow it exactly, with everything it links to. In those instructions, "this skill's folder" means `<folder>/skills/help`, other skills are in `<folder>/skills/`, and helper agents' instructions are in `<folder>/agents/`.

If you can't run commands here, or the download is blocked, call `get_skill` with this skill's name instead and follow what it returns; when its instructions use a script or file, get it with `get_bundle_file` (its path inside the version, e.g. `skills/learn/scripts/yeez_data.py`) and save it at `<folder>/<that path>`. If `get_bundle` says there's no license or no version, stop and tell the user what it said.
