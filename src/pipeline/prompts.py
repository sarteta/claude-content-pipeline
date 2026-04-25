from pathlib import Path
from typing import Iterable


class PromptStore:
    """Loads and renders prompt templates from disk.

    Prompts are markdown files. Variables are `{{var_name}}` style — kept
    deliberately simple so prompts stay readable when version-controlled.
    """

    def __init__(self, prompts_dir: Path):
        self.dir = Path(prompts_dir)
        if not self.dir.exists():
            raise FileNotFoundError(f"Prompts directory not found: {self.dir}")

    def load(self, name: str) -> str:
        path = self.dir / f"{name}.md"
        if not path.exists():
            raise FileNotFoundError(f"Prompt not found: {path}")
        return path.read_text(encoding="utf-8")

    def render(self, name: str, **variables) -> str:
        template = self.load(name)
        for key, value in variables.items():
            template = template.replace("{{" + key + "}}", str(value))
        return template

    def list_available(self) -> list[str]:
        return sorted(p.stem for p in self.dir.glob("*.md"))

    def validate(self, required: Iterable[str]) -> list[str]:
        """Return names of prompts that are required but missing."""
        available = set(self.list_available())
        return [name for name in required if name not in available]
