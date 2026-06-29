"""RSS/Atom feed ingestion using only the Python standard library."""
from __future__ import annotations

import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass


DEFAULT_FEEDS = [
    "https://news.google.com/rss/search?q=artificial+intelligence&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=AI+automation&hl=en-US&gl=US&ceid=US:en",
]

_USER_AGENT = "ai-news-agent/1.0 (+https://github.com/BapDaGreat/ai-news-agent)"


@dataclass
class Article:
    title: str
    link: str
    source: str = ""

    def __str__(self) -> str:
        return f"{self.title} ({self.source})" if self.source else self.title


def _strip_ns(tag: str) -> str:
    """Drop any XML namespace prefix, e.g. '{...}title' -> 'title'."""
    return tag.split("}", 1)[-1]


def fetch_feed(url: str, timeout: int = 15) -> list[Article]:
    """Download and parse a single RSS or Atom feed into Article objects."""
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()

    root = ET.fromstring(raw)
    articles: list[Article] = []

    # RSS 2.0 -> channel/item ; Atom -> feed/entry
    for node in root.iter():
        if _strip_ns(node.tag) not in ("item", "entry"):
            continue
        title, link, source = "", "", ""
        for child in node:
            tag = _strip_ns(child.tag)
            if tag == "title" and child.text:
                title = child.text.strip()
            elif tag == "link":
                link = (child.text or child.get("href") or "").strip()
            elif tag == "source" and child.text:
                source = child.text.strip()
        if title:
            articles.append(Article(title=title, link=link, source=source))
    return articles


def fetch_all(feeds: list[str], max_items: int = 10) -> list[Article]:
    """Fetch every feed, de-duplicate by title, and cap the total count."""
    seen: set[str] = set()
    out: list[Article] = []
    for url in feeds:
        try:
            for art in fetch_feed(url):
                key = art.title.lower()
                if key in seen:
                    continue
                seen.add(key)
                out.append(art)
        except Exception as exc:  # network/parse errors shouldn't kill the run
            print(f"[feeds] warning: could not fetch {url}: {exc}")
    return out[:max_items]
