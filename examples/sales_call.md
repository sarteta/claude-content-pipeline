# Use case — Sales call recording → CRM follow-up

## Customer

Sales team of 4 at an early-stage SaaS. Discovery calls recorded in
Gong, follow-ups currently written by the rep — uneven quality, often
delayed 24-48h.

## Wiring

```
Gong call ends → Gong webhook to internal API
    ↓
Internal API calls our pipeline with:
  --assets email,podcast_description,linkedin_personal
  (renamed in CRM to "Follow-up email", "Internal summary", "Champion DM")
    ↓
Output piped to:
  - HubSpot: follow-up email staged in "Drafts" for rep review
  - Slack #sales: thread with internal summary + key quotes
  - Optional: a "Champion DM" pre-drafted for rep to send via LinkedIn
    if they have a champion at the prospect company
    ↓
Rep reviews in <5 min, hits send
```

## Why repurpose `email` and `linkedin_personal` for sales

The prompts in this repo are written for a podcast use case but the
underlying principles (specific over abstract, concrete examples,
direct voice) work for sales follow-ups too. You can either:

a) **Use as-is** — surprisingly the email prompt produces decent
   sales follow-ups since the voice constraints transfer.

b) **Fork prompts/** — copy the prompts dir to a `prompts-sales/`
   directory, edit the markdown to add sales-specific constraints
   ("never promise pricing", "always reference one specific thing
   they said", "include 2 next-step options not 1"). Pass
   `--prompts-dir prompts-sales/` on the CLI.

The prompts-as-files architecture is what makes this reuse easy.
With Zapier-hardcoded prompts, you'd be rebuilding from scratch.

## Compliance note

Sales calls often have PII or pricing discussions you don't want
sent to a third-party LLM without controls. Two options:

1. Use Anthropic's API with their data-processing agreement
   (covered under standard SaaS DPAs).
2. Swap the LLM for a self-hosted model (replace `_AnthropicWrapper`
   with an Ollama or vLLM client — same interface). Quality drop is
   real but acceptable for internal summaries.
