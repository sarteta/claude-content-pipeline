# claude-content-pipeline

Transcript-to-content pipeline. Drop in a recording transcript, get out
6 platform-ready content assets (LinkedIn personal, LinkedIn company,
Substack notes, podcast description, WhatsApp message, email).

Built around the Anthropic Claude API. The Zapier/Make wrappers are in
`integrations/`; the core is just a Python library so you can run it
from CI, a cron job, or wire it up however your workflow demands.

## Why this exists

Podcasters, founders, and content creators end up with the same problem:
recording is the easy part. The 90 minutes spent re-writing the same
ideas across 5 platforms after each episode is the real bottleneck.

I kept seeing this exact ask on Upwork ("Riverside → Claude → Notion",
"Otter transcript → 5 social posts") solved with Zapier + Claude
prompts hardcoded in a single Zap. That works once, then breaks because:

1. The prompt is uneditable without going into Zapier
2. You can't test changes without rerunning real transcripts
3. There's no way to A/B different prompts to see what gets engagement
4. The output formatting drifts — sometimes 3 LinkedIn options,
   sometimes 1, no contract

This repo is what I wish existed when I built that for the third time:
**typed pipeline, prompts as files, deterministic tests, integration
glue is optional.**

## Architecture

```
transcript.txt
    ↓
[Pipeline.run()]
    ↓
parallel calls to Claude with named prompts:
  - linkedin_personal.md
  - linkedin_company.md
  - substack.md
  - podcast_description.md
  - whatsapp.md
  - email.md
    ↓
ContentBundle (typed, validated)
    ↓
[render to Notion / Markdown / JSON / your destination]
```

Each prompt is a markdown file in `prompts/`. Edit, version-control,
A/B test. The pipeline reads them at runtime — no hardcoding.

## Quick start

```bash
git clone https://github.com/sarteta/claude-content-pipeline
cd claude-content-pipeline
pip install -e .[dev]
export ANTHROPIC_API_KEY=sk-ant-...
python -m pipeline.cli run examples/sample_transcript.txt
```

Output is markdown, written to `out/` by default. Pipe it to anywhere.

## Use cases

- [Podcast: Riverside → 6 assets → Notion](examples/podcast_to_notion.md)
- [Founder voice memo → social posts](examples/voice_memo.md)
- [Sales call recording → CRM follow-up email + summary](examples/sales_call.md)

## Cost per run

For a 60-minute transcript (~10k tokens input):

- Claude Sonnet 4.5 (recommended): ~$0.03/asset × 6 = **~$0.18 per episode**
- Claude Haiku (faster, cheaper): ~$0.005/asset × 6 = **~$0.03 per episode**

For comparison, the equivalent Zapier "Claude API" actions cost the same
LLM but Zapier charges $0.50-1.00 per multi-step Zap run on top.
A weekly podcast saves ~$20-40/month moving off Zapier.

## Tests

```bash
make test
```

23 tests covering prompt loading, ContentBundle validation, Notion
renderer, retry logic, and the parallel-execution coordinator.

## License

MIT
