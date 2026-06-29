# 🤖 AI-News Agent — Scheduled LLM Pipeline → Discord

An **autonomous AI agent** that runs on a schedule, pulls the latest AI/tech news,
uses a large language model (Claude) to filter and summarize it into a clean digest,
and **automatically posts it to a Discord channel** — with zero manual input.

This is a small, practical demonstration of **end-to-end AI automation**:

```
  ⏰ Scheduled trigger
        │
        ▼
  📡 Ingest    →   live AI/tech news from RSS feeds
        │
        ▼
  🧠 Process   →   LLM (Claude) filters + summarizes into a readable digest
        │
        ▼
  📨 Deliver   →   auto-posts the digest to a Discord channel (webhook)
```

No human in the loop after setup — it just runs.

---

## Why this exists

Most people *use* AI tools by typing into a chat box. This project shows the next
step: wiring an LLM into an **automated workflow** that triggers itself, gathers
data, reasons over it, and delivers the result to where people actually read it.

The same pattern powers real-world automation: lead enrichment, content pipelines,
report generation, monitoring/alerting, and CRM follow-ups.

---

## Features

- **Scheduled / autonomous** — runs every N hours via cron, Task Scheduler, or a loop
- **Live data ingestion** — pulls from any number of RSS/Atom feeds
- **LLM summarization** — Claude condenses raw headlines into a clean, skimmable digest
- **Automated delivery** — posts straight to Discord via webhook (no bot hosting needed)
- **Graceful fallback** — if no API key is set, it still produces a headline digest
- **Zero heavy dependencies** — standard library + `requests`

---

## Quick start

```bash
# 1. Install the one dependency
pip install -r requirements.txt

# 2. Configure (copy the example and fill in your values)
cp .env.example .env
#   DISCORD_WEBHOOK_URL=...   (required to post)
#   ANTHROPIC_API_KEY=...     (optional — enables AI summaries)

# 3. Run it once
python ai_news_agent.py

# 4. Run it on a schedule
#    Linux/macOS cron — every 6 hours:
#       0 */6 * * *  cd /path/to/ai-news-agent && python ai_news_agent.py
#    Windows — use Task Scheduler pointing at python ai_news_agent.py
```

---

## Configuration

| Variable | Required | Description |
|----------|----------|-------------|
| `DISCORD_WEBHOOK_URL` | yes (to post) | Discord channel webhook URL |
| `ANTHROPIC_API_KEY`   | optional | Enables Claude AI summaries; without it, a plain headline digest is sent |
| `FEEDS`               | optional | Comma-separated RSS feed URLs (sensible defaults included) |
| `MAX_ITEMS`           | optional | Max headlines to include (default 10) |

All configuration is read from environment variables (or a `.env` file).

---

## How it works

1. **Fetch** — `feeds.py` downloads and parses each RSS feed (standard-library
   XML parsing, no external feed library required).
2. **Summarize** — `summarize.py` sends the collected headlines to Claude with a
   tight prompt asking for a short, well-structured digest. If no API key is
   present, it falls back to a clean bulleted headline list.
3. **Deliver** — `discord.py` posts the digest to the configured Discord webhook.
4. **Orchestrate** — `ai_news_agent.py` ties the three steps together and is the
   single entry point you schedule.

---

## Project structure

```
ai-news-agent/
├── ai_news_agent.py     # entry point — the orchestrator you schedule
├── feeds.py             # RSS ingestion
├── summarize.py         # LLM summarization (Claude) + fallback
├── discord.py           # Discord webhook delivery
├── requirements.txt
├── .env.example
└── README.md
```

---

## Tech

**Python · Anthropic Claude API · RSS/Atom · Discord Webhooks · Scheduled Automation**

---

## License

MIT © Dayle Angelo Peña
