from pathlib import Path

import pytest

from pipeline.prompts import PromptStore


@pytest.fixture
def store(tmp_path: Path) -> PromptStore:
    (tmp_path / "linkedin_personal.md").write_text(
        "Write a post about {{transcript}}", encoding="utf-8"
    )
    (tmp_path / "email.md").write_text(
        "Email about {{transcript}} for {{episode_title}}", encoding="utf-8"
    )
    return PromptStore(tmp_path)


def test_load_returns_raw_template(store: PromptStore):
    text = store.load("linkedin_personal")
    assert "{{transcript}}" in text


def test_load_missing_raises(store: PromptStore):
    with pytest.raises(FileNotFoundError):
        store.load("nonexistent")


def test_render_substitutes_variables(store: PromptStore):
    out = store.render("linkedin_personal", transcript="hello world")
    assert "hello world" in out
    assert "{{transcript}}" not in out


def test_render_multiple_variables(store: PromptStore):
    out = store.render("email", transcript="t", episode_title="Ep1")
    assert "t" in out and "Ep1" in out


def test_render_unsubstituted_variables_remain(store: PromptStore):
    # If caller doesn't pass a var, the placeholder stays -- surfaces bugs early
    out = store.render("email", transcript="t")
    assert "{{episode_title}}" in out


def test_list_available_returns_stems(store: PromptStore):
    available = store.list_available()
    assert "linkedin_personal" in available
    assert "email" in available


def test_validate_returns_missing_only(store: PromptStore):
    missing = store.validate(["linkedin_personal", "whatsapp", "email"])
    assert missing == ["whatsapp"]


def test_validate_all_present_returns_empty(store: PromptStore):
    missing = store.validate(["email", "linkedin_personal"])
    assert missing == []


def test_init_missing_dir_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        PromptStore(tmp_path / "does_not_exist")
