from datetime import datetime
from pathlib import Path

import pytest

from pipeline.runner import Pipeline


class FakeLLM:
    def __init__(self, response_per_kind: dict[str, str] | None = None):
        self._responses = response_per_kind or {}
        self._call_count = 0

    def generate(self, prompt: str, max_tokens: int) -> str:
        self._call_count += 1
        for kind, response in self._responses.items():
            if f"placeholder_{kind}" in prompt:
                return response
        return f"generated content (call #{self._call_count})"


@pytest.fixture
def prompts_dir(tmp_path: Path) -> Path:
    for kind in ["linkedin_personal", "linkedin_company", "substack",
                 "podcast_description", "whatsapp", "email"]:
        (tmp_path / f"{kind}.md").write_text(
            f"placeholder_{kind} {{{{transcript}}}}", encoding="utf-8"
        )
    return tmp_path


def test_pipeline_generates_all_assets(prompts_dir: Path):
    llm = FakeLLM()
    pipeline = Pipeline(llm=llm, prompts_dir=prompts_dir)
    bundle = pipeline.run(transcript="full transcript here", episode_title="Ep 1")

    assert len(bundle.assets) == 6
    assert bundle.kinds_present() == {
        "linkedin_personal", "linkedin_company", "substack",
        "podcast_description", "whatsapp", "email",
    }


def test_pipeline_routes_each_kind_to_right_prompt(prompts_dir: Path):
    llm = FakeLLM(response_per_kind={
        "whatsapp": "WHATSAPP CONTENT",
        "email": "EMAIL CONTENT",
    })
    pipeline = Pipeline(llm=llm, prompts_dir=prompts_dir)
    bundle = pipeline.run(transcript="t", episode_title="Ep")

    assert bundle.get("whatsapp").content == "WHATSAPP CONTENT"
    assert bundle.get("email").content == "EMAIL CONTENT"


def test_pipeline_subset_of_assets(prompts_dir: Path):
    llm = FakeLLM()
    pipeline = Pipeline(
        llm=llm,
        prompts_dir=prompts_dir,
        assets=("whatsapp", "email"),
    )
    bundle = pipeline.run(transcript="t", episode_title="Ep")

    assert len(bundle.assets) == 2
    assert bundle.kinds_present() == {"whatsapp", "email"}


def test_pipeline_missing_prompt_raises(tmp_path: Path):
    # Only some prompts present
    (tmp_path / "email.md").write_text("E {{transcript}}", encoding="utf-8")
    with pytest.raises(ValueError, match="Missing prompt files"):
        Pipeline(llm=FakeLLM(), prompts_dir=tmp_path)


def test_pipeline_records_transcript_size(prompts_dir: Path):
    llm = FakeLLM()
    pipeline = Pipeline(llm=llm, prompts_dir=prompts_dir)
    bundle = pipeline.run(transcript="x" * 5000, episode_title="Ep")
    assert bundle.transcript_chars == 5000


def test_pipeline_uses_provided_recorded_at(prompts_dir: Path):
    llm = FakeLLM()
    pipeline = Pipeline(llm=llm, prompts_dir=prompts_dir)
    when = datetime(2026, 6, 1, 14, 0)
    bundle = pipeline.run(transcript="t", episode_title="Ep", recorded_at=when)
    assert bundle.recorded_at == when


def test_parallel_calls_count(prompts_dir: Path):
    llm = FakeLLM()
    pipeline = Pipeline(llm=llm, prompts_dir=prompts_dir)
    pipeline.run(transcript="t", episode_title="Ep")
    assert llm._call_count == 6
