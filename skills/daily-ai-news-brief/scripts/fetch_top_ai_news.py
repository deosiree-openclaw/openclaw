#!/usr/bin/env python3
"""Fetch top global AI news headlines (last 24h) from Google News RSS.

No third-party dependencies.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

RSS = (
    "https://news.google.com/rss/search?"
    "q=(AI%20OR%20%22artificial%20intelligence%22)%20when:1d"
    "&hl=en-US&gl=US&ceid=US:en"
)

PREFERRED_SOURCES = {
    "Reuters", "Bloomberg", "Financial Times", "The Wall Street Journal",
    "The New York Times", "The Verge", "MIT Technology Review", "TechCrunch",
    "CNBC", "BBC", "The Information", "Wired", "Associated Press",
}


def _clean_title(title: str) -> str:
    title = html.unescape(title)
    title = re.sub(r"\s+-\s+[^-]+$", "", title).strip()
    return title


def _parse_pubdate(text: str) -> dt.datetime | None:
    # Example: Sun, 08 Mar 2026 14:38:00 GMT
    try:
        return dt.datetime.strptime(text, "%a, %d %b %Y %H:%M:%S %Z")
    except Exception:
        return None


def fetch_items() -> list[dict]:
    with urllib.request.urlopen(RSS, timeout=20) as resp:
        data = resp.read()

    root = ET.fromstring(data)
    channel = root.find("channel")
    if channel is None:
        return []

    items = []
    for item in channel.findall("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub_date = (item.findtext("pubDate") or "").strip()
        source_node = item.find("source")
        source = (source_node.text or "").strip() if source_node is not None else ""

        if not title or not link:
            continue

        items.append(
            {
                "title": _clean_title(title),
                "link": link,
                "source": source,
                "pub_date": pub_date,
                "dt": _parse_pubdate(pub_date),
            }
        )

    # sort by preferred source first, then latest
    def score(x: dict) -> tuple[int, float]:
        pref = 1 if x["source"] in PREFERRED_SOURCES else 0
        ts = x["dt"].timestamp() if x["dt"] else 0
        return (pref, ts)

    items.sort(key=score, reverse=True)

    # de-dup by normalized title
    seen = set()
    dedup = []
    for it in items:
        key = re.sub(r"\W+", "", it["title"].lower())
        if key in seen:
            continue
        seen.add(key)
        dedup.append(it)
    return dedup


def render(items: list[dict], n: int) -> str:
    now_bj = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
    out = [f"# 全球AI热点 Top {n}（北京时间 {now_bj}）", ""]
    for i, it in enumerate(items[:n], 1):
        out.append(f"{i}. {it['title']}")
        out.append(f"   - 来源：{it['source'] or 'Unknown'}")
        if it["pub_date"]:
            out.append(f"   - 时间：{it['pub_date']}")
        out.append(f"   - 链接：{it['link']}")
        out.append("")
    return "\n".join(out).strip() + "\n"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--top", type=int, default=10)
    args = p.parse_args()

    items = fetch_items()
    if not items:
        print("未抓取到新闻，请稍后重试。")
        return 1

    print(render(items, max(1, args.top)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
