# Use case — Founder voice memo → social posts

## Customer

Solo founder, posts on LinkedIn 2-3x/week. Records voice memos while
walking the dog (15-30 min) when ideas hit. Most don't become posts
because converting them is a chore.

## Wiring

```
Founder records on iOS Voice Memo
    ↓
Shortcuts auto-uploads to Dropbox folder + transcribes (built-in iOS)
    ↓
Cron job on a tiny VPS watches the folder:
  inotifywait -m -e create /watched/ |
  while read; do
      content-pipeline run "$1" --assets linkedin_personal --title "..."
  done
    ↓
Output markdown lands in author's Notion via Notion API
    ↓
Author reviews on phone, edits if needed, posts
```

## Why this is just `--assets linkedin_personal`

The full bundle is overkill for a 5-minute voice memo. The CLI accepts
a comma-separated `--assets` flag to scope to just one platform. Keeps
cost negligible (~$0.03/memo) and review time minimal.

## Trade-offs to know

- iOS Shortcuts transcription quality is OK for English, mediocre for
  Spanish (especially LATAM accents). For Spanish, swap to Whisper API
  preprocess: ~$0.006 per minute, much better quality.
- Voice memos are usually unedited stream-of-consciousness. The prompt
  for `linkedin_personal` already handles "find one specific insight"
  framing — that does most of the heavy lifting.

## Net effect

The founder went from 2 posts/week to 4-5/week without spending more
time. The voice memos that used to die in Dropbox now become posts.
