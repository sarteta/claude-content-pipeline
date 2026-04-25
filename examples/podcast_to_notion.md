# Use case — Podcast: Riverside transcript → Notion page

## Customer

Solo podcaster, weekly show, records on Riverside, publishes everywhere
(Apple, Spotify, Substack, LinkedIn). Currently spends ~3 hours per
episode rewriting the same content for 6 platforms.

## Wiring

```
Riverside finishes recording
    ↓
Webhook to Zapier (Riverside has native trigger)
    ↓
Zapier downloads transcript, calls our pipeline:
  curl -X POST https://your-pipeline.fly.dev/run \
       -H "Authorization: Bearer $TOKEN" \
       -d @transcript.json
    ↓
Pipeline returns ContentBundle JSON
    ↓
Zapier creates a Notion page using bundle_to_notion_blocks output
    ↓
Slack notification: "New episode bundle ready: <Notion URL>"
```

## What this replaces

Before: 3 hours of manual rewriting per episode + occasional missed
publishing windows when life gets in the way.

After: ~30 seconds wall-clock from "recording stops" to "Notion page
ready to review." Manual review takes 10-15 min — author tweaks tone,
maybe rewrites one platform's version, hits publish.

## Cost (weekly podcast, 60-min episodes)

- Anthropic Claude Sonnet: ~$0.18/run × 4/month = $0.72
- Hosting on Fly.io ($1.94/month minimum): ~$2
- Zapier (still needed for the trigger): existing plan
- Notion: existing plan

Total marginal: **~$3/month**. Compared to a freelance content writer at
$300/month for the same work, ROI is obvious. Compared to the podcaster's
own time at conservative $80/hour × 3 hours saved × 4 episodes = $960
saved/month.

## What goes wrong (and how to handle it)

1. **Transcript has speaker tags but no punctuation.** Riverside's
   Whisper output is OK but not perfect. Add a `clean_transcript()`
   preprocess step before passing to the pipeline. ~50 lines of code.

2. **Episode title is generic ("Episode 47").** Pipeline accepts an
   optional `title` argument — pull it from Riverside metadata or
   prompt the user via Slack before running.

3. **One asset over LinkedIn's 3000-char limit.** Bundle's
   `validation_errors()` flags this. Decide whether to retry that asset
   with a tighter prompt or surface the warning in Slack and let the
   author trim manually.
