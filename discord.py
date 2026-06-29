"""Deliver a message to a Discord channel via webhook."""
from __future__ import annotations

import json
import os
import urllib.request


def post_to_discord(content: str, webhook_url: str | None = None) -> bool:
    """Post `content` to a Discord webhook. Returns True on success.

    Discord caps a single message at 2000 characters, so long digests are
    split into multiple chunks automatically.
    """
    webhook_url = webhook_url or os.environ.get("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        print("[discord] no DISCORD_WEBHOOK_URL set - printing instead:\n")
        print(content)
        return False

    ok = True
    for chunk in _split(content, 1900):
        body = json.dumps({"content": chunk}).encode("utf-8")
        req = urllib.request.Request(
            webhook_url,
            data=body,
            headers={"content-type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status not in (200, 204):
                    print(f"[discord] unexpected status {resp.status}")
                    ok = False
        except Exception as exc:
            print(f"[discord] post failed: {exc}")
            ok = False
    return ok


def _split(text: str, size: int) -> list[str]:
    """Split text into <=size chunks, preferring line boundaries."""
    if len(text) <= size:
        return [text]
    chunks, current = [], ""
    for line in text.splitlines(keepends=True):
        if len(current) + len(line) > size:
            chunks.append(current)
            current = ""
        current += line
    if current:
        chunks.append(current)
    return chunks
