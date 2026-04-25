"""Render a ContentBundle as Notion blocks.

Optional: only used when the user opts to push to Notion. Importing
notion_client is deferred so users without it can still use the
pipeline + markdown output.
"""
from typing import Any

from .bundle import ContentBundle


def bundle_to_notion_blocks(bundle: ContentBundle) -> list[dict[str, Any]]:
    """Convert a ContentBundle into a list of Notion API block objects."""
    blocks: list[dict[str, Any]] = [
        _heading_1(bundle.episode_title),
        _paragraph(f"Recorded {bundle.recorded_at:%Y-%m-%d}"),
        _divider(),
    ]
    for asset in bundle.assets:
        blocks.append(_heading_2(_humanize(asset.kind)))
        blocks.append(_paragraph(asset.content))
        blocks.append(_divider())
    return blocks


def _humanize(kind: str) -> str:
    mapping = {
        "linkedin_personal": "LinkedIn (Personal)",
        "linkedin_company": "LinkedIn (Company)",
        "substack": "Substack Notes",
        "podcast_description": "Podcast Description",
        "whatsapp": "WhatsApp Message",
        "email": "Email Newsletter",
    }
    return mapping.get(kind, kind.replace("_", " ").title())


def _heading_1(text: str) -> dict[str, Any]:
    return {"type": "heading_1", "heading_1": {"rich_text": [_text(text)]}}


def _heading_2(text: str) -> dict[str, Any]:
    return {"type": "heading_2", "heading_2": {"rich_text": [_text(text)]}}


def _paragraph(text: str) -> dict[str, Any]:
    return {"type": "paragraph", "paragraph": {"rich_text": [_text(text)]}}


def _divider() -> dict[str, Any]:
    return {"type": "divider", "divider": {}}


def _text(content: str) -> dict[str, Any]:
    # Notion's API caps a single text block at 2000 chars
    if len(content) <= 2000:
        return {"type": "text", "text": {"content": content}}
    return {"type": "text", "text": {"content": content[:2000]}}


def chunk_long_paragraph(text: str, limit: int = 2000) -> list[str]:
    """Split a paragraph into Notion-friendly sub-chunks at sentence boundaries."""
    if len(text) <= limit:
        return [text]
    chunks: list[str] = []
    while len(text) > limit:
        cut = text.rfind(". ", 0, limit)
        if cut == -1:
            cut = limit
        else:
            cut += 1
        chunks.append(text[:cut].strip())
        text = text[cut:].strip()
    if text:
        chunks.append(text)
    return chunks
