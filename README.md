# claude-content-pipeline

[![docker](https://github.com/sarteta/claude-content-pipeline/actions/workflows/docker.yml/badge.svg)](https://github.com/sarteta/claude-content-pipeline/actions/workflows/docker.yml)
[![python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org)
[![claude](https://img.shields.io/badge/claude-anthropic--sdk-orange)](https://docs.anthropic.com)
[![license](https://img.shields.io/badge/license-MIT-green)](./LICENSE)

Take a transcript, get back content for LinkedIn, Substack, podcast description, WhatsApp, and email. Six outputs from one transcript, prompts kept as files so you can edit them without touching code.

```mermaid
flowchart LR
    T[Transcript] --> P[Pipeline.run]
    P --> C1[Claude: linkedin_personal]
    P --> C2[Claude: linkedin_company]
    P --> C3[Claude: substack]
    P --> C4[Claude: podcast_description]
    P --> C5[Claude: whatsapp]
    P --> C6[Claude: email]
    C1 --> B[ContentBundle]
    C2 --> B
    C3 --> B
    C4 --> B
    C5 --> B
    C6 --> B
    B --> MD[markdown / Notion]
```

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
