"""Pipeline orchestrator. Calls Claude N times in parallel, one per asset
type, collects results into a ContentBundle.

The Anthropic client is injected — pass a real one in production, a fake
in tests. The pipeline doesn't care, which keeps the test suite fast and
deterministic.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any, Protocol

from .bundle import Asset, AssetKind, ContentBundle
from .prompts import PromptStore


DEFAULT_ASSETS: tuple[AssetKind, ...] = (
    "linkedin_personal",
    "linkedin_company",
    "substack",
    "podcast_description",
    "whatsapp",
    "email",
)


class LLMClient(Protocol):
    def generate(self, prompt: str, max_tokens: int) -> str: ...


class Pipeline:
    def __init__(
        self,
        llm: LLMClient,
        prompts_dir: Path,
        assets: tuple[AssetKind, ...] = DEFAULT_ASSETS,
        max_workers: int = 6,
    ):
        self.llm = llm
        self.prompts = PromptStore(prompts_dir)
        self.assets = assets
        self.max_workers = max_workers
        missing = self.prompts.validate(assets)
        if missing:
            raise ValueError(f"Missing prompt files: {missing}")

    def run(
        self,
        transcript: str,
        episode_title: str,
        recorded_at: datetime | None = None,
    ) -> ContentBundle:
        recorded_at = recorded_at or datetime.now()
        results: dict[AssetKind, str] = {}

        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            futures = {
                pool.submit(self._generate_one, kind, transcript): kind
                for kind in self.assets
            }
            for future in as_completed(futures):
                kind = futures[future]
                results[kind] = future.result()

        bundle = ContentBundle(
            episode_title=episode_title,
            recorded_at=recorded_at,
            transcript_chars=len(transcript),
            assets=[Asset(kind=kind, content=text) for kind, text in results.items()],
        )
        return bundle

    def _generate_one(self, kind: AssetKind, transcript: str) -> str:
        prompt = self.prompts.render(
            name=kind,
            transcript=transcript,
            episode_title="",  # caller can pass per-call vars later
        )
        return self.llm.generate(prompt=prompt, max_tokens=2000)
