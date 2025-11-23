"""Helper utilities for filesystem interactions."""

from __future__ import annotations

import base64
import logging
from pathlib import Path
from typing import Iterable, List

from . import config


def ensure_dir(path: Path) -> None:
    """Create directory if needed."""
    path.mkdir(parents=True, exist_ok=True)


def list_table_image_files(tables_root: Path) -> List[Path]:
    """
    Return plausible table image files under the provided root.

    - If the root contains `img/` or `csv/` subfolders, search those (legacy layout).
    - Otherwise search the root itself recursively (for directly provided image folders).
    """
    if not tables_root.exists():
        return []

    candidates: List[Path] = []
    search_roots = []

    for sub in (tables_root / "img", tables_root / "csv"):
        if sub.exists():
            search_roots.append(sub)

    if not search_roots:
        search_roots.append(tables_root)

    for folder in search_roots:
        for ext in config.TABLE_IMAGE_EXTENSIONS:
            candidates.extend(folder.rglob(f"*{ext}"))

    filtered = [
        path
        for path in candidates
        if not any(keyword in path.stem.lower() for keyword in config.NON_TABLE_KEYWORDS)
    ]

    return sorted(filtered)


def read_text_file(path: Path) -> str:
    """Read text with best-effort decoding."""
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="latin-1", errors="ignore")
    except Exception as exc:  # pragma: no cover - logging side effect
        logging.getLogger(__name__).warning("Failed to read %s: %s", path, exc)
        return ""


def load_binary(path: Path) -> bytes:
    """Load bytes from file."""
    return path.read_bytes()


def image_to_base64(path: Path) -> str:
    """Return the base64 data URI for an image."""
    data = load_binary(path)
    encoded = base64.b64encode(data).decode("ascii")
    return f"data:image/{path.suffix.lstrip('.').lower()};base64,{encoded}"
