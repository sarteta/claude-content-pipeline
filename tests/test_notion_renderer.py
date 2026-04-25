from datetime import datetime

from pipeline.bundle import Asset, ContentBundle
from pipeline.notion_renderer import bundle_to_notion_blocks, chunk_long_paragraph


def _make_bundle() -> ContentBundle:
    return ContentBundle(
        episode_title="Test Episode",
        recorded_at=datetime(2026, 5, 4),
        assets=[
            Asset(kind="email", content="email body"),
            Asset(kind="whatsapp", content="wa body"),
        ],
    )


def test_blocks_start_with_h1():
    blocks = bundle_to_notion_blocks(_make_bundle())
    assert blocks[0]["type"] == "heading_1"
    assert blocks[0]["heading_1"]["rich_text"][0]["text"]["content"] == "Test Episode"


def test_each_asset_produces_h2_paragraph_divider():
    blocks = bundle_to_notion_blocks(_make_bundle())
    types_after_intro = [b["type"] for b in blocks[3:]]  # skip h1, paragraph, divider
    assert types_after_intro == [
        "heading_2", "paragraph", "divider",
        "heading_2", "paragraph", "divider",
    ]


def test_block_count_matches_assets():
    blocks = bundle_to_notion_blocks(_make_bundle())
    assert len(blocks) == 3 + 3 * 2  # intro + 3 per asset, 2 assets


def test_humanized_section_titles():
    bundle = ContentBundle(
        episode_title="Ep",
        recorded_at=datetime(2026, 1, 1),
        assets=[Asset(kind="linkedin_personal", content="x")],
    )
    blocks = bundle_to_notion_blocks(bundle)
    h2 = next(b for b in blocks if b["type"] == "heading_2")
    assert "LinkedIn (Personal)" in h2["heading_2"]["rich_text"][0]["text"]["content"]


def test_chunk_short_text_returns_single_chunk():
    chunks = chunk_long_paragraph("short text", limit=2000)
    assert chunks == ["short text"]


def test_chunk_splits_on_sentence_boundary():
    text = "First sentence. " * 200  # ~3200 chars
    chunks = chunk_long_paragraph(text, limit=2000)
    assert len(chunks) >= 2
    for c in chunks:
        assert len(c) <= 2000


def test_chunk_no_sentence_boundary_falls_back_to_hard_cut():
    text = "x" * 5000  # no sentence boundaries at all
    chunks = chunk_long_paragraph(text, limit=2000)
    assert all(len(c) <= 2000 for c in chunks)
    assert "".join(chunks) == text
