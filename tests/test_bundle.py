from datetime import datetime

import pytest

from pipeline.bundle import Asset, ContentBundle


def test_asset_derives_char_count_when_zero():
    a = Asset(kind="whatsapp", content="hello world")
    assert a.char_count == 11


def test_asset_explicit_char_count_preserved():
    a = Asset(kind="whatsapp", content="hi", char_count=99)
    assert a.char_count == 99


def test_fits_platform_within_limit():
    a = Asset(kind="whatsapp", content="x" * 500)
    assert a.fits_platform()


def test_fits_platform_over_limit():
    a = Asset(kind="whatsapp", content="x" * 1500)
    assert not a.fits_platform()


def test_fits_platform_exact_limit():
    a = Asset(kind="whatsapp", content="x" * 1024)
    assert a.fits_platform()


def test_bundle_get_returns_existing():
    b = ContentBundle(
        episode_title="Ep 1",
        recorded_at=datetime(2026, 1, 1),
        assets=[Asset(kind="email", content="hello")],
    )
    assert b.get("email").content == "hello"
    assert b.get("whatsapp") is None


def test_bundle_kinds_present():
    b = ContentBundle(
        episode_title="Ep 1",
        recorded_at=datetime(2026, 1, 1),
        assets=[
            Asset(kind="email", content="x"),
            Asset(kind="whatsapp", content="y"),
        ],
    )
    assert b.kinds_present() == {"email", "whatsapp"}


def test_bundle_to_markdown_has_section_per_asset():
    b = ContentBundle(
        episode_title="Test Episode",
        recorded_at=datetime(2026, 1, 15),
        assets=[
            Asset(kind="email", content="email body here"),
            Asset(kind="whatsapp", content="whats text"),
        ],
    )
    md = b.to_markdown()
    assert "# Test Episode" in md
    assert "## Email" in md
    assert "## Whatsapp" in md
    assert "email body here" in md


def test_validation_errors_flags_oversized():
    b = ContentBundle(
        episode_title="Ep",
        recorded_at=datetime(2026, 1, 1),
        assets=[Asset(kind="whatsapp", content="x" * 2000)],
    )
    errors = b.validation_errors()
    assert len(errors) == 1
    assert "whatsapp" in errors[0]


def test_validation_errors_empty_when_all_fit():
    b = ContentBundle(
        episode_title="Ep",
        recorded_at=datetime(2026, 1, 1),
        assets=[
            Asset(kind="whatsapp", content="x" * 100),
            Asset(kind="linkedin_personal", content="x" * 1500),
        ],
    )
    assert b.validation_errors() == []


def test_invalid_kind_rejected():
    with pytest.raises(Exception):
        Asset(kind="tiktok", content="dance")  # type: ignore
