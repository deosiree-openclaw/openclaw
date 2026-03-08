---
name: daily-ai-news-brief
description: Fetch and summarize top global AI news for daily briefings. Use when the user asks for “today’s AI hot news”, “Top N global AI headlines”, or wants a scheduled daily AI news push (for example via OpenClaw cron).
---

# Daily AI News Brief

Generate a concise, source-linked AI news briefing with stable formatting.

## Workflow

1. Run the script to fetch latest headlines:
   - `python3 scripts/fetch_top_ai_news.py --top 10`
2. If the user asks for a different count, change `--top`.
3. Output in Chinese unless user requests otherwise.
4. Keep each item short: title + source + time + link.

## Scheduling pattern (OpenClaw cron)

When user asks for automatic push:

- Prefer isolated cron job with announce delivery.
- Set explicit timezone (`Asia/Shanghai`) and cron expression (`0 8 * * *` for 08:00 Beijing time).
- Deliver to explicit channel target when available.

Example command pattern:

```bash
openclaw cron add \
  --name "daily-ai-news-bj-0800" \
  --cron "0 8 * * *" \
  --tz "Asia/Shanghai" \
  --session isolated \
  --message "Use daily-ai-news-brief skill. Run: python3 /home/huiyan/workspace/repos/openclaw/skills/daily-ai-news-brief/scripts/fetch_top_ai_news.py --top 10 . Then send result as today's global AI top 10 news in Chinese." \
  --announce
```

## Resources

### scripts/

- `fetch_top_ai_news.py`: pull Google News RSS for AI topics, prefer mainstream sources, deduplicate similar titles, print briefing-ready markdown.

### references/

- `source-policy.md`: source-quality and filtering notes.
