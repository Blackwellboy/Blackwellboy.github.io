#!/usr/bin/env python3
"""Refresh stats.json: merged pull request counts and SparkModelBench standings.

build.py reads stats.json, so pages never need a network call and a PR check
renders the same bytes as the author did. CI runs this on main before rendering.
It does nothing when stats.json was already refreshed today (UTC), and it leaves
the old file, with its old date, in place if any source fails or looks wrong.

    python3 refresh_stats.py [--force]
"""
import datetime
import json
import os
import sys
import time
import urllib.parse
import urllib.request

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stats.json")
USER = "Blackwellboy"
REPOS = {
    "BLOODENGINE": ["jjang-ai/bloodengine"],
    "JANGHT": ["jjang-ai/janght-cuda"],
    "JANGQ": ["jjang-ai/jangq"],
    "ALDRISE": ["Aldrise/aldrise-qwen4-spark"],
    "TENSORFOLD": ["bertholomus/TensorFold"],
    "EXL": ["vcruz305/vllm-exl3", "vcruz305/DeepSeek-V4.1-Flash-EXL3-DGX-Spark-recipe"],
    "OFFLABEL": ["TheTom/offlabel"],
    "SMB": ["Enntity/sparkmodelbench"],
    "TERPPILOT": ["OnlyTerp/TerpPilot"],
}
BOARD = "https://raw.githubusercontent.com/Enntity/sparkmodelbench/main/site/data/leaderboard.json"
MODEL = "DeepSeek-V4.1-Flash"


def fetch(url, token=None):
    headers = {"User-Agent": "site-stats", "Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
        return json.load(r)


def merged(scope):
    q = "author:%s is:pr is:merged %s" % (USER, scope)
    url = "https://api.github.com/search/issues?per_page=1&q=" + urllib.parse.quote(q)
    d = fetch(url, os.environ.get("GITHUB_TOKEN"))
    if d.get("incomplete_results"):
        raise ValueError("incomplete search for " + scope)
    time.sleep(2.5)  # the search API allows about 30 calls a minute
    return d["total_count"]


def standings(board):
    """Places among the current runs, as the board itself ranks them."""
    out = {}
    for tier in "124":
        rows = sorted(((r["composite"]["total_exact"], r["composite"]["total"], r["engine_vendor"])
                       for r in board["runs"]
                       if r["model_family"] == MODEL and r["hardware_group"].startswith(tier)
                       and r["is_current_best"] and r["composite"]), reverse=True)
        mine = [i for i, r in enumerate(rows, 1) if r[2] == USER]
        if not mine:
            raise ValueError("no %s-Spark entry on the board" % tier)
        out["BOARD_%s" % tier] = {"place": mine[0], "of": len(rows), "score": rows[mine[0] - 1][1]}
    return out


def main():
    with open(PATH, encoding="utf-8") as fh:
        old = json.load(fh)
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    if old["date"] == today and "--force" not in sys.argv:
        print("stats.json is already from today")
        return
    try:
        prs = {k: sum(merged("repo:" + r) for r in v) for k, v in REPOS.items()}
        prs["TOTAL"] = merged("-user:" + USER)
        for k, n in prs.items():
            if n < 1 or n < old["prs"].get(k, 0) * 0.95:
                raise ValueError("%s fell from %s to %s" % (k, old["prs"].get(k), n))
        new = {"date": today, "prs": prs, "board": standings(fetch(BOARD))}
    except Exception as exc:  # keep the last good, dated numbers
        print("::warning::stats not refreshed: %s" % exc)
        return
    with open(PATH, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(new, fh, indent=2)
        fh.write("\n")
    print(json.dumps(new))


if __name__ == "__main__":
    main()
