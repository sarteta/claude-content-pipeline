"""CLI entrypoint: `content-pipeline run transcript.txt`."""
import os
from pathlib import Path

import click

from .runner import Pipeline


class _AnthropicWrapper:
    """Adapter so anthropic SDK is only imported when CLI is used."""

    def __init__(self, model: str, api_key: str):
        from anthropic import Anthropic
        self._client = Anthropic(api_key=api_key)
        self._model = model

    def generate(self, prompt: str, max_tokens: int) -> str:
        msg = self._client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text


@click.group()
def main() -> None:
    """Transcript-to-content pipeline."""


@main.command()
@click.argument("transcript_path", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--title", default="Episode", help="Episode title for the bundle header.")
@click.option("--out-dir", default="out", type=click.Path(path_type=Path),
              help="Where to write the markdown bundle.")
@click.option("--prompts-dir", default="prompts", type=click.Path(path_type=Path),
              help="Directory containing prompt markdown files.")
@click.option("--model", default="claude-sonnet-4-5", show_default=True)
def run(transcript_path: Path, title: str, out_dir: Path, prompts_dir: Path, model: str) -> None:
    """Run the pipeline against a transcript file."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise click.UsageError("ANTHROPIC_API_KEY environment variable is required.")

    transcript = transcript_path.read_text(encoding="utf-8")
    pipeline = Pipeline(
        llm=_AnthropicWrapper(model=model, api_key=api_key),
        prompts_dir=prompts_dir,
    )
    click.echo(f"Running pipeline on {len(transcript)} chars of transcript...")
    bundle = pipeline.run(transcript=transcript, episode_title=title)

    errors = bundle.validation_errors()
    if errors:
        click.echo(f"WARN: {len(errors)} assets exceed platform limits:")
        for e in errors:
            click.echo(f"  - {e}")

    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{transcript_path.stem}.bundle.md"
    out_file.write_text(bundle.to_markdown(), encoding="utf-8")
    click.echo(f"Wrote {out_file} ({len(bundle.assets)} assets)")


if __name__ == "__main__":
    main()
