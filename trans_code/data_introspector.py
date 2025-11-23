"""Extract metadata from files under ./data for prompt enrichment."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List

import pandas as pd

logger = logging.getLogger(__name__)


def _sample_from_dataframe(df: pd.DataFrame, max_values: int = 3) -> List[Dict[str, object]]:
    variables: List[Dict[str, object]] = []
    for col in df.columns:
        series = df[col].dropna()
        unique_vals = series.astype(str).unique()[:max_values]
        variables.append(
            {
                "name": str(col),
                "label": "",
                "sample_values": unique_vals.tolist(),
            }
        )
    return variables


def _read_csv_like(path: Path) -> List[Dict[str, object]]:
    try:
        df = pd.read_csv(path, nrows=5)
        return _sample_from_dataframe(df)
    except Exception:
        try:
            df = pd.read_table(path, nrows=5)
            return _sample_from_dataframe(df)
        except Exception as exc:
            logger.debug("Failed to read %s: %s", path, exc)
            return []


def _read_stata(path: Path) -> List[Dict[str, object]]:
    try:
        df = pd.read_stata(path, convert_categoricals=False, nrows=5)
        return _sample_from_dataframe(df)
    except Exception as exc:
        logger.debug("Failed to read Stata file %s: %s", path, exc)
        return []


def _read_sas(path: Path) -> List[Dict[str, object]]:
    try:
        reader = pd.read_sas(path, format="sas7bdat", encoding="utf-8", chunksize=5)
        chunk = next(reader)
        return _sample_from_dataframe(chunk)
    except Exception as exc:
        logger.debug("Failed to read SAS file %s: %s", path, exc)
        return []


def _read_mat(path: Path) -> List[Dict[str, object]]:
    try:
        from scipy import io as spio  # type: ignore
    except Exception as exc:  # pragma: no cover - optional dependency
        logger.debug("scipy not available for MAT parsing: %s", exc)
        return []

    try:
        entries = spio.whosmat(str(path))
    except Exception as exc:
        logger.debug("Failed to inspect MAT file %s: %s", path, exc)
        return []

    variables = []
    for name, shape, dtype in entries:
        variables.append(
            {
                "name": name,
                "label": f"shape={shape}, dtype={dtype}",
                "sample_values": [],
            }
        )
    return variables


def _read_excel(path: Path) -> List[Dict[str, object]]:
    try:
        xls = pd.ExcelFile(path)
    except Exception as exc:
        logger.debug("Failed to read Excel file %s: %s", path, exc)
        return []

    all_vars: List[Dict[str, object]] = []
    for sheet in xls.sheet_names[:3]:
        try:
            df = xls.parse(sheet_name=sheet, nrows=5)
        except Exception as exc:
            logger.debug("Failed to parse sheet %s in %s: %s", sheet, path, exc)
            continue
        vars_sheet = _sample_from_dataframe(df)
        for entry in vars_sheet:
            entry["label"] = f"sheet={sheet}"
        all_vars.extend(vars_sheet)
    return all_vars


READERS = {
    ".csv": _read_csv_like,
    ".txt": _read_csv_like,
    ".tsv": _read_csv_like,
    ".dta": _read_stata,
    ".sas7bdat": _read_sas,
    ".mat": _read_mat,
    ".xlsx": _read_excel,
    ".xls": _read_excel,
}


def summarize_data_metadata(data_root: Path) -> Dict[str, object]:
    """Return metadata dictionary describing variable availability."""
    metadata: Dict[str, object] = {"files": [], "all_variable_names": []}
    if not data_root.exists():
        logger.warning("Data directory %s missing.", data_root)
        return metadata

    seen_names = set()
    for path in sorted(data_root.rglob("*")):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        reader = READERS.get(suffix)
        if reader is None:
            continue
        vars_info = reader(path)
        if not vars_info:
            continue
        rel_path = path.relative_to(data_root.parent) if data_root.parent in path.parents else path
        metadata["files"].append(
            {
                "path": str(rel_path).replace("\\", "/"),
                "format": suffix.lstrip("."),
                "variables": vars_info,
            }
        )
        for var in vars_info:
            seen_names.add(var["name"])
    metadata["all_variable_names"] = sorted(seen_names)
    return metadata
