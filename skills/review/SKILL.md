---
name: review
description: The Yeez weekly review. Pulls the week's numbers, then does a deep views review for every site - where views stand against the buyer's goal, what is driving them up or down, which rules help or cost views, and the options that would move views most - and walks the buyer through it so they decide the big changes. Also tunes headline rules, logs earnings, and reports days on plan. Use when the user types /yeez:review, asks how the week went, asks why views are flat or down, wants more views, wants to set or change a views goal, wants to log earnings or views, or as part of the Monday /yeez:run.
---

# Yeez: review

## Load your Yeez version first

Yeez's instructions come from yeez.ai, in the version your license covers.

1. Call the Yeez tool `get_bundle` (pass `os`: mac, linux or windows). It returns your `version`, a `folder` and a `command`.
2. If that folder doesn't have a `skills` folder yet, run the `command` in the terminal. It downloads your version once (a few MB) and notes it in `~/.yeez/current`.
3. Read `<folder>/skills/review/SKILL.md` and follow it exactly, with everything it links to. In those instructions, "this skill's folder" means `<folder>/skills/review`, other skills are in `<folder>/skills/`, and helper agents' instructions are in `<folder>/agents/`.

If you can't run commands here, or the download is blocked, call `get_skill` with this skill's name instead and follow what it returns; when its instructions use a script or file, get it with `get_bundle_file` (its path inside the version, e.g. `skills/learn/scripts/yeez_data.py`) and save it at `<folder>/<that path>`. If `get_bundle` says there's no license or no version, stop and tell the user what it said.
