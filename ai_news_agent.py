#!/usr/bin/env python3
"""AI-News Agent - scheduled LLM pipeline that posts an AI-news digest to Discord.

Pipeline:  RSS feeds  ->  Claude summarization  ->  Discord webhook

Run once:        python ai_news_agent.py
Run on schedule: add to cron / Task Scheduler (see README).
"""
from __future__ import annotations

import os
from datetime import datetime, timezone

from feeds import DEFAULT_FEEDS, fetch_all
from summarize import summarize
from discord import post_to_discord


def _load_dotenv(path: str = ".env") -> None:
    """Minimal .env loader so no extra dependency is needed."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            os.environ.setdefault(key.strip(), val.strip())


def run() -> None:
    _load_dotenv()

    feeds_env = os.environ.get("FEEDS", "").strip()
    feeds = [f.strip() for f in feeds_env.split(",") if f.strip()] or DEFAULT_FEEDS
    max_items = int(os.environ.get("MAX_ITEMS", "10"))

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print(f"[agent] {stamp} - fetching {len(feeds)} feed(s)...")

    articles = fetch_all(feeds, max_items=max_items)
    print(f"[agent] collected {len(articles)} unique headlines")

    digest = summarize(articles)
    header = f"📰 **AI News Digest** - {stamp}\n\n"
    sent = post_to_discord(header + digest)

    print("[agent] delivered to Discord" if sent else "[agent] done (not posted)")


if __name__ == "__main__":
    run()
