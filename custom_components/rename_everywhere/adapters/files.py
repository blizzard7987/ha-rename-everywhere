"""Which files of the configuration folder are searched."""

from __future__ import annotations

from pathlib import Path

from ..engine.planner import TextSource

# Never read: credentials, Home Assistant's own storage, other people's code,
# caches and our own backups.
EXCLUDED_DIRS = frozenset(
    {
        ".cloud",
        ".git",
        ".rename_everywhere",
        ".storage",
        "__pycache__",
        "backups",
        "custom_components",
        "deps",
        "esphome",
        "image",
        "media",
        "node_modules",
        "tts",
        "www",
    }
)
EXCLUDED_FILES = frozenset({"secrets.yaml", "secrets.yml"})
YAML_SUFFIXES = frozenset({".yaml", ".yml"})
TEMPLATE_SUFFIXES = frozenset({".jinja", ".jinja2", ".j2"})
MAX_FILE_BYTES = 5 * 1024 * 1024


def collect_text_sources(config_dir: str | Path) -> tuple[list[TextSource], list[str]]:
    """Read every searchable file below the configuration folder.

    Returns the sources and the names of files that were skipped because they are
    too large or not valid UTF-8. Blocking: call it from an executor.
    """
    root = Path(config_dir)
    sources: list[TextSource] = []
    skipped: list[str] = []
    for path in sorted(_walk(root)):
        name = path.relative_to(root).as_posix()
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                skipped.append(name)
                continue
            text = path.read_bytes().decode("utf-8")
        except OSError, UnicodeDecodeError:
            skipped.append(name)
            continue
        sources.append(TextSource(name, text, path.suffix.lower() in YAML_SUFFIXES))
    return sources, skipped


def _walk(root: Path):
    stack = [root]
    while stack:
        folder = stack.pop()
        try:
            entries = list(folder.iterdir())
        except OSError:
            continue
        for entry in entries:
            if entry.is_symlink():
                continue
            if entry.is_dir():
                if entry.name not in EXCLUDED_DIRS:
                    stack.append(entry)
            elif entry.name not in EXCLUDED_FILES and (
                entry.suffix.lower() in YAML_SUFFIXES or entry.suffix.lower() in TEMPLATE_SUFFIXES
            ):
                yield entry
