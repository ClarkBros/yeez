---
name: shorts
description: Writes the day's short-form video scripts (YouTube Shorts, TikTok, Reels, Facebook) for the buyer to film or record: finds the ideas most likely to go viral, writes and scores hooks, scripts each video beat by beat with on-screen text and shots, and learns every week from how the posted videos did. Use when the user types /yeez:shorts, asks for video ideas, hooks or short-form scripts, or as part of /yeez:run when short-form is set up.
---

# Yeez shorts

Short-form scripts the buyer films (on camera) or records (voiceover). Yeez doesn't edit or post the videos. What decides views is the idea and the hook, so most of the work goes there: many ideas, ranked; many hooks per idea, scored; then a tight script for the best few.

First read [../core/rules.md](../core/rules.md). Its truth, money-safety and attack rules bind every script, the same as an article. Then read [patterns.md](patterns.md): what Yeez learned from thousands of viral short-form transcripts. The buyer's own `rules.md` (built in setup, updated every week) comes before it whenever they disagree.

Everything lives in `yeez-work/shorts/` (create `yeez-work` next to where you run commands). The tool is `scripts/shorts_tool.py` in this skill's folder; it needs Python 3, and pulls need yt-dlp (`pip install yt-dlp`, add `--break-system-packages` if pip asks). **No skills folder here?** (You got these instructions from `get_skill`.) Get the scripts first: `curl -fsSL https://yeez.ai/install.sh | sh -s ./yeez-skills`, then use `./yeez-skills/yeez-shorts` as this skill's folder.

## Modes

| Prompt | Does |
|---|---|
| `/yeez:shorts setup` | Once: the buyer's platforms, style and accounts; pulls their videos and the accounts they study; writes their rules |
| `/yeez:shorts` | Daily: ideas → ranked → hooks → scripts → checked → the day's doc |
| `/yeez:shorts learn` | Weekly (Mondays, before the daily run): grades what they posted, refreshes the outliers, updates their rules |

If `yeez-work/shorts/profile.json` is missing, do setup first (when nobody is there to answer, use what the site profiles and `get_site_brief` say and note the guesses at the top of the report).

## 1. Setup (once, about 15 minutes)

Ask, one short message, then save the answers to `yeez-work/shorts/profile.json`:

```json
{
  "platforms": ["youtube_shorts", "tiktok", "instagram_reels", "facebook_reels"],
  "style": "on_camera | voiceover | story | commentary | animated",
  "who": "who's on camera or speaking, and how they talk (first person? a character?)",
  "per_day": 3,
  "length": "seconds they want, or empty to follow the style",
  "topics": "their beat, from the site profiles; what they never cover",
  "own": [{"label": "my-youtube", "url": "https://www.youtube.com/@..."}],
  "study": [{"label": "...", "url": "..."}]
}
```

- `study`: 3–5 big accounts in their niche **with the same style** they'll film in. Suggest some (search the platform for their beat; prefer accounts whose recent videos do millions), and let them swap any.
- Pull each: `python3 <this skill's folder>/scripts/shorts_tool.py pull --url "<url>" --label <label> [--own] --limit 100`. YouTube pulls come with transcripts. If a pull gets nothing (TikTok and Instagram often block it), open the profile in the app's browser ([../learn/browser.md](../learn/browser.md)), and for the 30 most recent videos write views, length, date, caption and the first spoken line (open the video and read the captions, or listen) into `sources/<label>.json` in the same shape (`own: true` for theirs), with `typical_views` the median.
- Run `stats --label <label>` for each pull. Read the top and bottom quarters of the buyer's own account and of each studied account, then write `yeez-work/shorts/rules.md`, dated: the lanes, hook shapes (patterns.md), lengths and endings in the top quarters versus the bottom; the buyer's typical length and pace; what their audience responds to. Only what the data shows, each with its count ("7 of the top 10 open on a number"). With no own videos yet, write the studied accounts' patterns and say the buyer's own section starts after the first week.

## 2. Daily scripts

**Which day.** Before noon local time, today; later, tomorrow. `<date>` is that day (YYYY-MM-DD).

### Ideas: 30–50 candidates

Pull from all four, and keep where each came from:
1. **The buyer's own stories:** today's scheduled articles and picked headlines (`get_social_brief` → `articles_to_share`, `get_headlines`) for every site. A good article is usually a good video: it's already checked.
2. **What's moving now:** search the news and the platforms for their beat today.
3. **Outliers:** `python3 <this skill's folder>/scripts/shorts_tool.py outliers --min 5`. A video doing 5x or more its account's typical views tells you the idea, not the words. Write the buyer's own angle on the same idea, or the same shape on a new subject. Never the same wording or scenes.
4. **Their own winners:** from `rules.md` and `results.csv`, ideas that did 2x+ their typical, retold with a new angle, a new number or the follow-up. Not within 30 days of the original.

Drop anything in `yeez-work/shorts/ideas.csv` from the last 14 days (same story or angle), anything the buyer's `topics` rule out, and anything the core rules forbid.

### Rank and pick

Score each idea 1–5 on each, then add them up:
- **Curiosity:** would a stranger scrolling past need to know how it ends?
- **Stakes for the viewer:** money, safety, their body, their family, their pride.
- **Visual:** can the first second show it?
- **Fits what wins:** a lane or hook shape that's in the top quarter in `rules.md`.
- **Fresh:** new today, or a new angle.

Keep the top `per_day`. If `rules.md` names a lane or shape the buyer hasn't tried, one of the day's scripts can test it (say which is the test). Log every picked idea in `ideas.csv` (`date,idea,lane,source`).

### Hooks: at least 5 per idea

For each picked idea write 5–10 hooks, using different shapes from patterns.md. Each hook is three parts: `spoken` (the first sentence, 22 words at most, the shorter the better), `onscreen` (2–6 words, not a copy of the spoken line), `visual` (what's on screen in second one). Score each 1–10 by asking: would this stop the scroll, does it promise one clear thing, is the first word already doing work, does it make the same promise as the title. Pick the best as `hook` and the best of a *different shape* as `test_hook`: the buyer films both openings; the weekly grade shows which kind wins for them.

### Script

Beat by beat, timed for the buyer's style and pace (patterns.md → Length and pace, or their own pace from `rules.md`):
- Beat 1 says the chosen hook. No intro, no name, no "in this video".
- Every following beat changes something: the stakes rise, new information, the next step, a turn. Never more than about 8 seconds of talking without one.
- The payoff the hook promised, then stop. A last line that runs back into the first is good when it fits.
- Each beat: `t` (seconds), `say` (exactly what's spoken), `onscreen` (short text, when it helps), `shot` (what's on screen: for on camera, the framing or B-roll; for voiceover, the footage or image).
- Write it the way the buyer talks (`who`). Short sentences that are easy to say out loud. No emoji in spoken lines.
- Facts: every number, name and claim has a source in `sources`; anything that can't be verified comes out. Money, health and legal claims follow the core rules, word for word.
- Title (the same promise as the hook), caption, 3–5 hashtags per the platform.

Save the day to `yeez-work/shorts/<date>.json`:

```json
{"date": "<date>", "style": "<profile style>", "scripts": [{
  "id": "<date>-1", "idea": "...", "lane": "...", "source": "article | news | outlier | winner", "why": "one line: why this one",
  "hooks": [{"shape": "number", "spoken": "...", "onscreen": "...", "visual": "...", "score": 8}],
  "hook": 0, "test_hook": 2, "target_seconds": 35,
  "beats": [{"t": "0-3", "say": "...", "onscreen": "...", "shot": "..."}],
  "title": "...", "caption": "...", "hashtags": ["..."], "sources": ["https://..."]
}]}
```

### Check and deliver

1. `python3 <this skill's folder>/scripts/shorts_tool.py check <date>`. Fix every line it prints (rewrite, don't trim words mid-sentence) and run it again until it passes.
2. Read each script out loud in your head at the buyer's pace. Anything that's hard to say, or a beat where you'd swipe away, gets rewritten.
3. `python3 <this skill's folder>/scripts/shorts_tool.py doc <date>` writes `yeez-work/shorts/<date>.md`: the scripts in the order to film, each with its test hook. That's what the buyer films from. If the buyer keeps their scripts in Google Docs or Notion and that app is connected, put the same content there too.

## 3. Weekly learn

1. Pull the buyer's own accounts again (`pull --own`), and the studied accounts once a week.
2. `python3 <this skill's folder>/scripts/shorts_tool.py grade` matches each posted video to the script it came from (by its opening line; when the buyer says which video was which, set `posted_url` on that script) and saves `results.csv` with views against their typical.
3. Update `rules.md` with what the week shows: which lanes, hook shapes, lengths and test hooks beat the buyer's typical, and which didn't. Change one or two things at a time, with the counts. A week with fewer than 5 matched videos only adds notes; it changes nothing.
4. Tell the buyer in two lines: the best video and why, and what next week's scripts will do more of.

## Report

Per day: how many scripts, each one's title and hook in one line, which is the test, and where the doc is. Anything held (a claim that couldn't be verified) and why. On learn days, the two lines from step 3.4.
