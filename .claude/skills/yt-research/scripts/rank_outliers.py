#!/usr/bin/env python3
"""Rank YouTube search results into "faceless outlier" candidates.

Input : JSON array exported from the Apify actor delicious_zebu/youtube-video-scraper-by-keyword
        (fields view_count_exact, channel_subscriber_count, published_at_exact, duration_seconds ...).
Output: Markdown table (stdout) + JSON of the top-N (--json), sorted by outlier score.

outlier score = views / max(subscribers, 500)   (how far the video beat its own channel size)
A video with 450K views on a 4.7K-sub channel scores ~95: the format carried it, not the brand.
That is exactly what we want to borrow the STRUCTURE from.

usage: rank_outliers.py results.json [--min-views 100000] [--min-score 3] [--top 10] [--json out.json]
"""
import argparse
import datetime as dt
import json
import re
import sys

NOISE = re.compile(r"(돈 ?버는|월 ?\d+억|수강|강의 모집|부업으로|매각|lotto|로또)", re.I)


def score(item):
    views = item.get("view_count_exact") or 0
    subs = item.get("channel_subscriber_count") or 0
    return views / max(subs, 500)


def age_days(item, now):
    s = item.get("published_at_exact")
    if not s:
        return None
    try:
        t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    return (now - t).days


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--min-views", type=int, default=100_000)
    ap.add_argument("--min-score", type=float, default=3.0)
    ap.add_argument("--min-seconds", type=int, default=240, help="skip clips shorter than this")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--json", help="write top-N as JSON here")
    a = ap.parse_args()

    items = json.load(open(a.path, encoding="utf-8"))
    now = dt.datetime.now(dt.timezone.utc)
    rows = []
    seen = set()
    for it in items:
        vid = it.get("video_id")
        if not vid or vid in seen:
            continue
        seen.add(vid)
        views = it.get("view_count_exact") or 0
        if views < a.min_views or (it.get("duration_seconds") or 0) < a.min_seconds:
            continue
        s = score(it)
        if s < a.min_score:
            continue
        flag = "⚠ 홍보성?" if NOISE.search((it.get("title") or "") + " " + (it.get("description") or "")) else ""
        rows.append({
            "video_id": vid,
            "url": f"https://www.youtube.com/watch?v={vid}",
            "title": it.get("title"),
            "channel": it.get("publisher"),
            "subs": it.get("channel_subscriber_count"),
            "views": views,
            "outlier": round(s, 1),
            "age_days": age_days(it, now),
            "minutes": round((it.get("duration_seconds") or 0) / 60, 1),
            "keyword": it.get("search_keyword"),
            "flag": flag,
        })
    rows.sort(key=lambda r: (-r["outlier"], -r["views"]))
    top = rows[: a.top]

    print("| # | 제목 | 채널(구독) | 조회수 | 배수 | 길이 | 며칠 전 | 비고 |")
    print("|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(top, 1):
        print(f"| {i} | [{r['title']}]({r['url']}) | {r['channel']} ({r['subs']:,}) | {r['views']:,} | "
              f"×{r['outlier']} | {r['minutes']}분 | {r['age_days']} | {r['flag']} |")
    if a.json:
        json.dump(top, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"\n{len(top)} candidates → {a.json}", file=sys.stderr)


if __name__ == "__main__":
    main()
