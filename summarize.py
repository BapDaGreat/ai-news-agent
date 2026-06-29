"""Summarize headlines with Claude, with a graceful no-API-key fallback."""
from __future__ import annotations

import json
import os
import urllib.request

from feeds import Article

_ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
_MODEL = "claude-3-5-sonnet-20241022"


def _headline_digest(articles: list[Article]) -> str:
    """Plain, dependency-free digest used when no API key is configured."""
    lines = ["**Today's AI headlines**\n"]
    for art in articles:
        bullet = f"- {art.title}"
        if art.link:
            bullet += f"\n  {art.link}"
        lines.append(bullet)
    return "\n".join(lines)


def summarize(articles: list[Article]) -> str:
    """Return a clean digest. Uses Claude if ANTHROPIC_API_KEY is set."""
    if not articles:
        return "No AI news found in this cycle."

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("[summarize] no ANTHROPIC_API_KEY - sending headline digest")
        return _headline_digest(articles)

    headlines = "\n".join(f"- {a.title}" for a in articles)
    prompt = (
        "You are an AI-news editor. Summarize the following headlines into a "
        "short, skimmable Discord digest. Group related items, keep it under "
        "1500 characters, use a few bold section labels, and lead with the most "
        "important development.\n\nHeadlines:\n" + headlines
    )

    body = json.dumps({
        "model": _MODEL,
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")

    req = urllib.request.Request(
        _ANTHROPIC_URL,
        data=body,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
        return data["content"][0]["text"].strip()
    except Exception as exc:
        print(f"[summarize] Claude call failed ({exc}); using fallback")
        return _headline_digest(articles)
