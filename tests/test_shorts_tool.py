#!/usr/bin/env python3
"""shorts_tool.py check, doc, outliers and grade: python3 tests/test_shorts_tool.py"""
import json, os, subprocess, sys, tempfile, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "skills", "shorts", "scripts", "shorts_tool.py")
fails = 0
def ok(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m); fails += 0 if c else 1
def run(*a):
    r = subprocess.run([sys.executable, TOOL, "--work", work, *a], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr

work = os.path.join(tempfile.mkdtemp(), "yeez-work")
os.makedirs(os.path.join(work, "shorts", "sources"))
today = dt.date.today().isoformat()
hook = "If you claim Social Security at 62 this year, one form can cost you $4,000."
good = {"date": today, "style": "explainer", "scripts": [{
    "id": f"{today}-1", "idea": "Early Social Security claim earnings test", "lane": "rule-and-consequence", "source": "article",
    "hooks": [{"shape": "viewer", "spoken": hook, "onscreen": "The $4,000 form", "visual": "A hand signing a form", "score": 9}]
             + [{"shape": s, "spoken": f"Hook {s} line here.", "onscreen": "Short text", "visual": "x", "score": 6} for s in ("number", "belief", "danger", "result")],
    "hook": 0, "test_hook": 1, "target_seconds": 32,
    "beats": [{"t": "0-4", "say": hook, "onscreen": "The $4,000 form", "shot": "Hand signing"},
              {"t": "4-11", "say": "It's called the earnings test, and most people never hear about it until the letter shows up.", "onscreen": "Earnings test", "shot": "Letter in mailbox"},
              {"t": "11-19", "say": "Earn more than the yearly limit from a job while you collect, and they hold back one dollar for every two.", "onscreen": "$1 for every $2", "shot": "Paycheck, then a dollar torn"},
              {"t": "19-26", "say": "Here's the part people miss: it isn't gone. It's added back once you reach full retirement age.", "onscreen": "Not gone", "shot": "Calendar flips"},
              {"t": "26-32", "say": "So check your pay before you file, not after the letter.", "onscreen": "Check first", "shot": "Back to the form"}],
    "title": "The Social Security form that costs $4,000", "caption": "Before you claim early, read this.", "hashtags": ["socialsecurity", "retirement"],
    "sources": ["https://www.ssa.gov/benefits/retirement/planner/whileworking.html"]}]}
json.dump(good, open(os.path.join(work, "shorts", f"{today}.json"), "w"))
c, out = run("check", today)
ok(c == 0, "a good script passes: " + out.strip()[:120])

bad = json.loads(json.dumps(good)); s = bad["scripts"][0]
s["hooks"] = s["hooks"][:2]; s["sources"] = []
s["beats"][1]["say"] = " ".join(["word"] * 40)
s["beats"][2]["shot"] = ""
json.dump(bad, open(os.path.join(work, "shorts", f"{today}.json"), "w"))
c, out = run("check", today)
ok(c == 1, "a bad script fails")
for want in ("only 2 hooks", "no sources", "beat 2 runs", "beat 3 has no shot"):
    ok(want in out, f"check names: {want}")

json.dump(good, open(os.path.join(work, "shorts", f"{today}.json"), "w"))
c, out = run("doc", today)
md = open(os.path.join(work, "shorts", f"{today}.md")).read()
ok(c == 0 and hook in md and "Test hook" in md and "| 0-4 |" in md, "doc has the hook, the test hook and the beats")

study = {"label": "big", "own": False, "typical_views": 100000, "videos": [
    {"id": "a", "url": "u/a", "title": "Outlier", "posted": today, "views": 900000, "times_typical": 9.0, "hook": "A hook.", "words": 80, "seconds": 30, "transcript": "A hook."},
    {"id": "b", "url": "u/b", "title": "Normal", "posted": today, "views": 100000, "times_typical": 1.0, "hook": "B.", "words": 80, "seconds": 30, "transcript": "B."}]}
json.dump(study, open(os.path.join(work, "shorts", "sources", "big.json"), "w"))
c, out = run("outliers", "--min", "5")
ok("Outlier" in out and "Normal" not in out, "outliers lists only 5x+ videos")

own = {"label": "mine", "own": True, "typical_views": 10000, "videos": [
    {"id": "m", "url": "u/m", "title": "x", "posted": today, "views": 50000, "hook": hook.lower(), "words": 80, "seconds": 32, "transcript": hook},
    {"id": "n", "url": "u/n", "title": "y", "posted": today, "views": 3000, "hook": "Something unrelated about cats.", "words": 80, "seconds": 30, "transcript": "z"}]}
json.dump(own, open(os.path.join(work, "shorts", "sources", "mine.json"), "w"))
c, out = run("grade")
rows = open(os.path.join(work, "shorts", "results.csv")).read()
ok(c == 0 and "u/m" in rows and "u/n" not in rows and "5.0" in rows, "grade matches the posted video to its script, at 5x typical")

print("\n" + ("ALL PASS" if not fails else f"{fails} FAILED"))
sys.exit(1 if fails else 0)
