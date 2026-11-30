#!/usr/bin/env python3
"""Yeez short-form scripts: pull videos, find outliers, check scripts, write the day's doc, grade what was posted.

  pull     --url <channel or profile URL> --label <name> [--own] [--limit 100]
           Pulls the latest videos (views, length, date, title, transcript when captions exist) with yt-dlp into
           yeez-work/shorts/sources/<label>.json. --own marks the buyer's own account.
  stats    --label <name>                   Typical views, length, pace and hook length; top and bottom quarter hooks.
  outliers [--min 5] [--days 60]            Videos from tracked accounts doing --min times their account's typical views.
  check    <date>                           Checks yeez-work/shorts/<date>.json (hooks, length, beats, sources).
  doc      <date>                           Writes yeez-work/shorts/<date>.md, the scripts the buyer films from.
  grade    [--days 35]                      Matches the buyer's posted videos to delivered scripts, saves results.csv.

All commands take --work (default yeez-work). Standard library only; pull needs yt-dlp (pip install yt-dlp).
"""
import argparse, csv, datetime as dt, difflib, glob, json, os, re, shutil, statistics, subprocess, sys, tempfile

PACE = {"explainer": 2.7, "voiceover": 2.7, "animated": 2.7, "story": 4.2, "on_camera": 3.3, "commentary": 3.3}
LIMITS = {"hook_words": 22, "onscreen_words": 7, "beat_seconds": 8.5, "min_hooks": 5}
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def words(t):
    return len(re.findall(r"[A-Za-z0-9$%'’.,-]+", t or ""))


def first_sentence(t):
    t = re.sub(r"\s+", " ", (t or "").strip())
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    return (m.group(1) if m else " ".join(t.split()[:25])).strip()


def median(a):
    return statistics.median(a) if a else 0


def sdir(work):
    d = os.path.join(work, "shorts")
    os.makedirs(os.path.join(d, "sources"), exist_ok=True)
    return d


# ---------------------------------------------------------------- pull

def caption_text(path):
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception:
        return ""
    out = []
    for ev in data.get("events", []):
        for s in ev.get("segs", []) or []:
            out.append(s.get("utf8", ""))
    t = re.sub(r"\s+", " ", "".join(out)).strip()
    return re.sub(r"\[(Music|Applause)\]", "", t).strip()


def ytdlp():
    exe = shutil.which("yt-dlp")
    if exe:
        return [exe]
    try:
        import yt_dlp  # noqa: F401
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        sys.exit("yt-dlp is missing: pip install yt-dlp (add --break-system-packages if pip asks), then run pull again.")


def pull(a):
    d = sdir(a.work)
    url = a.url.rstrip("/")
    if "youtube.com" in url and not re.search(r"/(shorts|videos|streams)$", url):
        url += "/shorts"
    tmp = tempfile.mkdtemp(prefix="yeez-pull-")
    extra = ["--cookies-from-browser", a.browser] if a.browser else []
    flat = []
    try:
        r = subprocess.run(ytdlp() + extra + ["--flat-playlist", "-J", "--playlist-end", str(a.limit), url],
                           capture_output=True, text=True, timeout=180)
        flat = [e for e in (json.loads(r.stdout).get("entries") or []) if e and e.get("id")]
    except Exception:
        pass
    cmd = ytdlp() + extra + ["--skip-download", "--ignore-errors", "--no-warnings", "--playlist-end", str(a.limit),
                     "--write-info-json", "--write-subs", "--write-auto-subs", "--sub-langs", "en.*,en",
                     "--sub-format", "json3", "-o", os.path.join(tmp, "%(id)s.%(ext)s"), url]
    print("Pulling", url, "(about 2 seconds a video)…", flush=True)
    subprocess.run(cmd, stdout=subprocess.DEVNULL)
    vids = []
    for f in glob.glob(os.path.join(tmp, "*.info.json")):
        try:
            i = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        if i.get("_type") == "playlist":
            continue
        vid = i.get("id")
        caps = sorted(glob.glob(os.path.join(tmp, f"{vid}.*.json3")), key=lambda p: (".en-orig." not in p, p))
        text = caption_text(caps[0]) if caps else ""
        up = i.get("upload_date") or ""
        vids.append({
            "id": vid, "url": i.get("webpage_url") or i.get("original_url"), "title": i.get("title") or "",
            "posted": f"{up[:4]}-{up[4:6]}-{up[6:]}" if len(up) == 8 else None,
            "views": i.get("view_count") or 0, "likes": i.get("like_count"), "comments": i.get("comment_count"),
            "seconds": i.get("duration") or 0, "transcript": text, "hook": first_sentence(text) if text else "",
            "words": words(text),
        })
    shutil.rmtree(tmp, ignore_errors=True)
    have_ids = {v["id"] for v in vids}
    missing = [e for e in flat if e["id"] not in have_ids]
    for e in missing:  # the site refused the full details: keep title and views from the list
        vids.append({"id": e["id"], "url": e.get("url") or e.get("webpage_url"), "title": e.get("title") or "", "posted": None,
                     "views": e.get("view_count") or 0, "likes": None, "comments": None, "seconds": e.get("duration") or 0,
                     "transcript": "", "hook": "", "words": 0})
    order = {e["id"]: i for i, e in enumerate(flat)}
    for v in vids:
        v["position"] = order.get(v["id"])
    if missing:
        print(f"{len(missing)} videos came without transcripts or dates (the site asked for a sign-in). Add --browser chrome "
              "(or safari, firefox, edge) to use the buyer's own logged-in browser, or read their first lines in the app's browser.")
    if not vids:
        sys.exit("Got no videos. If the account is private, or the site blocked the pull, use the app's browser instead "
                 "(SKILL.md, step 1).")
    med = median([v["views"] for v in vids])
    for v in vids:
        v["times_typical"] = round(v["views"] / med, 1) if med else None
    out = {"label": a.label, "url": a.url, "own": a.own, "pulled": dt.date.today().isoformat(),
           "typical_views": med, "videos": sorted(vids, key=lambda v: (v["position"] if v["position"] is not None else 10**6))}
    path = os.path.join(d, "sources", f"{a.label}.json")
    json.dump(out, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    have = sum(1 for v in vids if v["transcript"])
    print(f"Saved {len(vids)} videos ({have} with transcripts) to {path}. Typical views: {med:,.0f}.")


def load_sources(work, own=None):
    out = []
    for f in sorted(glob.glob(os.path.join(work, "shorts", "sources", "*.json"))):
        s = json.load(open(f, encoding="utf-8"))
        if own is None or bool(s.get("own")) == own:
            out.append(s)
    return out


# ---------------------------------------------------------------- stats / outliers

def stats(a):
    src = [s for s in load_sources(a.work) if s["label"] == a.label]
    if not src:
        sys.exit(f"No pull named {a.label}. Run pull first.")
    v = [x for x in src[0]["videos"] if x["views"]]
    t = [x for x in v if x["words"] > 10 and x["seconds"]]
    print(f"{a.label}: {len(v)} videos, typical views {median([x['views'] for x in v]):,.0f}, "
          f"typical length {median([x['seconds'] for x in v]):.0f}s")
    if t:
        print(f"Typical words {median([x['words'] for x in t]):.0f}, pace {median([x['words']/x['seconds'] for x in t]):.1f} words/s, "
              f"hook {median([words(x['hook']) for x in t]):.0f} words")
    v.sort(key=lambda x: x["views"], reverse=True)
    q = max(1, len(v) // 4)
    for name, part in (("TOP QUARTER", v[:q]), ("BOTTOM QUARTER", v[-q:])):
        print(f"\n{name}")
        for x in part[:15]:
            print(f"  {x['views']:>12,}  {x['seconds']:>4}s  {x['title'][:60]}  |  {x['hook'][:110]}")


def outliers(a):
    since = (dt.date.today() - dt.timedelta(days=a.days)).isoformat()
    rows = []
    for s in load_sources(a.work, own=False):
        for x in s["videos"]:
            recent = (x.get("posted") or "") >= since if x.get("posted") else (x.get("position") if x.get("position") is not None else 999) < 30
            if (x.get("times_typical") or 0) >= a.min and recent:
                rows.append((x["times_typical"], s["label"], x))
    rows.sort(key=lambda r: -r[0])
    if not rows:
        print(f"No outliers (≥{a.min}x typical, last {a.days} days). Pull the tracked accounts again if the pulls are old.")
    for k, label, x in rows[:40]:
        print(f"{k:>5}x  {label:<18} {x['views']:>12,}  {x['url']}\n        {x['title'][:80]}\n        hook: {x['hook'][:140]}")


# ---------------------------------------------------------------- scripts file

def scripts_path(work, date, ext="json"):
    return os.path.join(work, "shorts", f"{date}.{ext}")


def load_day(work, date):
    p = scripts_path(work, date)
    if not os.path.exists(p):
        sys.exit(f"No scripts file at {p}.")
    return json.load(open(p, encoding="utf-8"))


def profile(work):
    p = os.path.join(work, "shorts", "profile.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def check_day(day, prof=None):
    """Returns a list of problems ('<id>: what')."""
    prof = prof or {}
    probs, seen = [], set()
    for s in day.get("scripts", []):
        sid = s.get("id", "?")
        style = s.get("style") or day.get("style") or prof.get("style") or "explainer"
        pace = PACE.get(style, 3.0)
        hooks = s.get("hooks") or []
        if len(hooks) < LIMITS["min_hooks"]:
            probs.append(f"{sid}: only {len(hooks)} hooks written (write at least {LIMITS['min_hooks']})")
        pick = s.get("hook", 0)
        if not (isinstance(pick, int) and 0 <= pick < len(hooks)):
            probs.append(f"{sid}: 'hook' must be the index of the chosen hook"); continue
        h = hooks[pick]
        for k in ("spoken", "onscreen", "visual"):
            if not (h.get(k) or "").strip():
                probs.append(f"{sid}: chosen hook has no {k}")
        if words(h.get("spoken")) > LIMITS["hook_words"]:
            probs.append(f"{sid}: spoken hook is {words(h.get('spoken'))} words (keep it to {LIMITS['hook_words']} or fewer)")
        if words(h.get("onscreen")) > LIMITS["onscreen_words"]:
            probs.append(f"{sid}: on-screen hook text is {words(h.get('onscreen'))} words (2–6)")
        beats = s.get("beats") or []
        if not beats:
            probs.append(f"{sid}: no beats"); continue
        if difflib.SequenceMatcher(None, (beats[0].get("say") or "").lower()[:160], (h.get("spoken") or "").lower()).ratio() < 0.6:
            probs.append(f"{sid}: the first beat should say the chosen hook")
        total = 0
        for i, b in enumerate(beats):
            w = words(b.get("say"))
            total += w
            if i and w / pace > LIMITS["beat_seconds"]:
                probs.append(f"{sid}: beat {i+1} runs about {w/pace:.0f}s with no new turn (split it; a new reason to stay every 5–8s)")
            if not (b.get("shot") or "").strip():
                probs.append(f"{sid}: beat {i+1} has no shot")
            if EMOJI.search(b.get("say") or ""):
                probs.append(f"{sid}: beat {i+1} has an emoji in the spoken line")
        target = s.get("target_seconds")
        if target:
            want = target * pace
            if not (0.75 * want <= total <= 1.25 * want):
                probs.append(f"{sid}: {total} spoken words is about {total/pace:.0f}s at this style's pace; target is {target}s ({want:.0f} words)")
        spoken = " ".join(b.get("say") or "" for b in beats)
        if re.search(r"\d", spoken) and not s.get("sources"):
            probs.append(f"{sid}: has numbers but no sources")
        for k in ("title", "caption"):
            if not (s.get(k) or "").strip():
                probs.append(f"{sid}: no {k}")
        key = re.sub(r"\W+", " ", (s.get("idea") or "").lower()).strip()
        if key in seen:
            probs.append(f"{sid}: same idea as another script today")
        seen.add(key)
    return probs


def check(a):
    day = load_day(a.work, a.date)
    probs = check_day(day, profile(a.work))
    if probs:
        print("FIX BEFORE DELIVERING:\n" + "\n".join("  " + p for p in probs)); sys.exit(1)
    print(f"All {len(day.get('scripts', []))} scripts pass.")


def doc(a):
    day = load_day(a.work, a.date)
    L = [f"# Short-form scripts for {a.date}", ""]
    for n, s in enumerate(day.get("scripts", []), 1):
        hooks = s.get("hooks") or []
        h = hooks[s.get("hook", 0)] if hooks else {}
        L += [f"## {n}. {s.get('title', '')}", "", f"*{s.get('idea', '')}* · about {s.get('target_seconds', '?')}s"
              + (f" · {s['why']}" if s.get("why") else ""), "",
              f"**Hook:** {h.get('spoken', '')}  ", f"**On screen:** {h.get('onscreen', '')}  ", f"**First shot:** {h.get('visual', '')}", ""]
        t = s.get("test_hook")
        if isinstance(t, int) and 0 <= t < len(hooks) and t != s.get("hook", 0):
            L += [f"**Test hook (film it as a second take):** {hooks[t].get('spoken', '')} / on screen: {hooks[t].get('onscreen', '')}", ""]
        L += ["| Time | Say | On screen | Shot |", "|---|---|---|---|"]
        for b in s.get("beats", []):
            cell = lambda x: (x or "").replace("|", "/").replace("\n", " ")
            L.append(f"| {cell(b.get('t'))} | {cell(b.get('say'))} | {cell(b.get('onscreen'))} | {cell(b.get('shot'))} |")
        L += ["", f"**Caption:** {s.get('caption', '')}"]
        if s.get("hashtags"):
            L.append("**Hashtags:** " + " ".join("#" + x.lstrip("#") for x in s["hashtags"]))
        if s.get("sources"):
            L.append("**Sources:** " + " · ".join(s["sources"]))
        L.append("")
    p = scripts_path(a.work, a.date, "md")
    open(p, "w", encoding="utf-8").write("\n".join(L))
    print("Wrote", p)


# ---------------------------------------------------------------- grade

def grade(a):
    since = (dt.date.today() - dt.timedelta(days=a.days)).isoformat()
    delivered = []
    for f in sorted(glob.glob(os.path.join(a.work, "shorts", "20*.json"))):
        day = json.load(open(f, encoding="utf-8"))
        if day.get("date", "") < since:
            continue
        for s in day.get("scripts", []):
            hooks = s.get("hooks") or []
            for i in {s.get("hook", 0), s.get("test_hook")}:
                if isinstance(i, int) and 0 <= i < len(hooks):
                    delivered.append((day["date"], s, i, hooks[i].get("spoken") or ""))
    own = load_sources(a.work, own=True)
    if not own:
        sys.exit("No pull of the buyer's own account. Run pull --own first.")
    rows = []
    for src in own:
        typical = src.get("typical_views") or 0
        for v in src["videos"]:
            if v.get("posted") and v["posted"] < since:
                continue
            said = (v.get("hook") or v.get("title") or "").lower()
            best, score = None, 0.0
            for d in delivered:
                if v.get("url") and d[1].get("posted_url") == v["url"]:
                    best, score = d, 1.0; break
                r = difflib.SequenceMatcher(None, said, d[3].lower()).ratio()
                if r > score:
                    best, score = d, r
            if best and score >= 0.55:
                date, s, i, _ = best
                rows.append({"account": src["label"], "url": v["url"], "posted": v["posted"], "views": v["views"],
                             "times_typical": round(v["views"] / typical, 2) if typical else "", "script_date": date,
                             "script_id": s.get("id"), "idea": s.get("idea"), "lane": s.get("lane"),
                             "hook_shape": (s.get("hooks") or [{}])[i].get("shape", ""), "test_hook": i == s.get("test_hook"),
                             "hook": (s.get("hooks") or [{}])[i].get("spoken", ""), "match": round(score, 2)})
    p = os.path.join(a.work, "shorts", "results.csv")
    old = {}
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            old[r["url"]] = r
    for r in rows:
        old[r["url"]] = r
    cols = ["account", "url", "posted", "views", "times_typical", "script_date", "script_id", "idea", "lane", "hook_shape",
            "test_hook", "hook", "match"]
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for r in sorted(old.values(), key=lambda r: r["posted"] or "", reverse=True):
            w.writerow(r)
    print(f"Matched {len(rows)} posted videos to scripts; {len(old)} in {p}.")
    for r in sorted(rows, key=lambda r: -(r["times_typical"] or 0)):
        print(f"  {r['times_typical']:>5}x  {r['views']:>11,}  [{r['lane']}/{r['hook_shape']}]  {r['hook'][:90]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", default="yeez-work")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pull"); p.add_argument("--url", required=True); p.add_argument("--label", required=True)
    p.add_argument("--own", action="store_true"); p.add_argument("--limit", type=int, default=100)
    p.add_argument("--browser", help="use this browser's logins (chrome, safari, firefox, edge) when the site asks for a sign-in")
    p = sub.add_parser("stats"); p.add_argument("--label", required=True)
    p = sub.add_parser("outliers"); p.add_argument("--min", type=float, default=5); p.add_argument("--days", type=int, default=60)
    for c in ("check", "doc"):
        p = sub.add_parser(c); p.add_argument("date")
    p = sub.add_parser("grade"); p.add_argument("--days", type=int, default=35)
    # let --work go after the subcommand too
    argv = sys.argv[1:]
    if "--work" in argv:
        i = argv.index("--work"); w = argv[i:i + 2]; del argv[i:i + 2]; argv = w + argv
    a = ap.parse_args(argv)
    {"pull": pull, "stats": stats, "outliers": outliers, "check": check, "doc": doc, "grade": grade}[a.cmd](a)


if __name__ == "__main__":
    main()
