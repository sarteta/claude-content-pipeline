# claude-content-pipeline

Take a transcript, get back content for LinkedIn, Substack, podcast description, WhatsApp, and email. Six outputs from one transcript, prompts kept as files so you can edit them without touching code.

## Quick start

```
pip install -e .
export ANTHROPIC_API_KEY=...
python -m pipeline.cli run examples/sample_transcript.txt
```

Output is markdown, written to `out/` by default.

## How it works

```
transcript -> Pipeline.run() -> 6 parallel Claude calls -> ContentBundle -> markdown
```

Each Claude call uses a prompt loaded from `prompts/<asset>.md`. To tweak output, edit the prompt file. To add a new asset type, drop a new prompt and pass `assets=` to `Pipeline()`.

`ContentBundle` is a Pydantic model that validates platform char limits, so a 3500-char LinkedIn post shows up before publish, not after.

## Tests

```
pytest
```

34 tests covering bundle validation, prompt loading, the runner, and the optional Notion renderer.

## Cost

About $0.18 per 60-minute transcript on Sonnet, $0.03 on Haiku. A weekly podcast is roughly $1 a month for the LLM.

If you do this with Zapier multi-step Zaps you pay the same LLM cost plus $0.50 to $1 per Zap run on top.

## License

MIT
