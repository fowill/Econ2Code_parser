"""Collect snippets and variable mappings from replication code."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Dict, List

from . import config
from .io_utils import read_text_file

logger = logging.getLogger(__name__)

LANGUAGE_BY_SUFFIX = {
    ".do": "stata",
    ".py": "python",
    ".r": "r",
    ".R": "r",
    ".m": "matlab",
    ".sas": "sas",
    ".txt": "text",
}

SNIPPET_KEYWORDS = (
    "reg ",
    "reghdfe",
    "xtreg",
    "egen",
    "gen ",
    "replace ",
    "lm(",
    "glm(",
    "ols",
    "xtset",
    "panel",
    "cluster",
    "fixed effect",
    "absorb",
    "statsmodels",
    "sm.ols",
)


def _extract_snippets(text: str, limit: int = 40) -> List[str]:
    snippets: List[str] = []
    for line in text.splitlines():
        clean = line.strip()
        lower = clean.lower()
        if not clean:
            continue
        if any(keyword in lower for keyword in SNIPPET_KEYWORDS):
            snippets.append(clean)
        if len(snippets) >= limit:
            break
    return snippets


def _parse_variable_dictionary(text: str) -> List[Dict[str, str]]:
    mappings: List[Dict[str, str]] = []
    for line in text.splitlines():
        clean = line.strip()
        if not clean or clean.startswith("#"):
            continue
        separators = [":", "=", "-", "->"]
        chosen = None
        for sep in separators:
            if sep in clean:
                chosen = sep
                break
        if not chosen:
            continue
        left, right = clean.split(chosen, 1)
        paper = left.strip()
        data = right.strip()
        if paper and data:
            mappings.append({"paper_name": paper, "data_name": data})
    return mappings


def summarize_code_metadata(code_root: Path) -> Dict[str, object]:
    """Return snippets and optional dictionaries from replication code."""
    metadata: Dict[str, object] = {"files": [], "concatenated_snippets": "", "variable_mappings": []}
    if not code_root.exists():
        logger.warning("Code directory %s missing.", code_root)
        return metadata

    concat_snippets: List[str] = []
    dictionary_entries: List[Dict[str, str]] = []
    for path in sorted(code_root.rglob("*")):
        if not path.is_file():
            continue
        suffix = path.suffix
        language = LANGUAGE_BY_SUFFIX.get(suffix, "").lower()
        if not language:
            continue
        text = read_text_file(path)
        snippets = _extract_snippets(text)

        rel_path = path.relative_to(code_root.parent) if code_root.parent in path.parents else path
        truncated_content = text[: config.MAX_SNIPPET_CHARS]
        metadata["files"].append(
            {
                "path": str(rel_path).replace("\\", "/"),
                "language": language,
                "content": truncated_content,
                "important_snippets": snippets,
            }
        )

        concat_snippets.extend(snippets)
        if "dictionary" in path.stem.lower():
            dictionary_entries.extend(_parse_variable_dictionary(text))

    metadata["concatenated_snippets"] = "\n".join(concat_snippets)[: config.MAX_SNIPPET_CHARS]
    metadata["variable_mappings"] = dictionary_entries
    return metadata
