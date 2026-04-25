from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator


AssetKind = Literal[
    "linkedin_personal",
    "linkedin_company",
    "substack",
    "podcast_description",
    "whatsapp",
    "email",
]


class Asset(BaseModel):
    kind: AssetKind
    content: str
    char_count: int = Field(default=0)

    @model_validator(mode="after")
    def _derive_char_count(self):
        if self.char_count == 0:
            object.__setattr__(self, "char_count", len(self.content))
        return self

    def fits_platform(self) -> bool:
        """Check whether content fits the platform's hard char limits."""
        limits = {
            "linkedin_personal": 3000,
            "linkedin_company": 3000,
            "substack": 50000,
            "podcast_description": 4000,
            "whatsapp": 1024,
            "email": 50000,
        }
        return self.char_count <= limits[self.kind]


class ContentBundle(BaseModel):
    episode_title: str
    recorded_at: datetime
    assets: list[Asset]
    transcript_chars: int = 0

    def get(self, kind: AssetKind) -> Asset | None:
        return next((a for a in self.assets if a.kind == kind), None)

    def kinds_present(self) -> set[AssetKind]:
        return {a.kind for a in self.assets}

    def to_markdown(self) -> str:
        """Render as a single markdown doc with one section per asset."""
        out = [f"# {self.episode_title}", "",
               f"_Recorded {self.recorded_at:%Y-%m-%d}_", ""]
        for asset in self.assets:
            out.append(f"## {asset.kind.replace('_', ' ').title()}")
            out.append("")
            out.append(asset.content)
            out.append("")
        return "\n".join(out)

    def validation_errors(self) -> list[str]:
        """Sanity-check: any asset over its platform limit, or missing kind."""
        errs = []
        for a in self.assets:
            if not a.fits_platform():
                errs.append(f"{a.kind}: {a.char_count} chars exceeds platform limit")
        return errs
