"""High-level orchestration for converting table images into structured CSVs."""

from __future__ import annotations

import logging
from io import StringIO
from pathlib import Path
from typing import Dict, List

import pandas as pd

from . import config
from .gpt_client import get_client
from .io_utils import ensure_dir, list_table_image_files
from .table_prompt_builder import build_table_prompt

EXPECTED_COLUMNS = config.TABLE_HEADER.split(",")
NUMERIC_COLUMNS = [
    "row_order",
    "coef",
    "std_err",
    "t_stat",
    "p_value",
    "n_obs",
    "r2",
    "adj_r2",
    "fit_stat_value",
]

logger = logging.getLogger(__name__)


def process_all_tables(
    image_root: Path,
    output_root: Path,
    data_meta: Dict[str, object],
    code_meta: Dict[str, object],
    model_name: str | None = None,
    retries: int = 3,
) -> List[Path]:
    """Process every detected table image and return list of generated CSV paths."""
    ensure_dir(output_root)
    ensure_dir(output_root / "structured_raw")
    ensure_dir(output_root / "structured_mapped")

    if not image_root.exists():
        logger.warning("Image directory %s not found.", image_root)
        return []

    image_files = list_table_image_files(image_root)
    if not image_files:
        logger.warning("No table images found under %s", image_root)
        return []

    created_paths: List[Path] = []
    client = get_client(model_name=model_name)

    for image_path in image_files:
        table_id = image_path.stem
        logger.info("Processing table image %s", image_path)
        try:
            csv_paths = _process_single_table(
                table_id=table_id,
                image_path=image_path,
                output_root=output_root,
                data_meta=data_meta,
                code_meta=code_meta,
                client=client,
                retries=retries,
            )
            created_paths.extend(csv_paths)
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Failed to process %s: %s", image_path, exc)
    return created_paths


def _process_single_table(
    table_id: str,
    image_path: Path,
    output_root: Path,
    data_meta: Dict[str, object],
    code_meta: Dict[str, object],
    client,
    retries: int,
) -> List[Path]:
    prompt = build_table_prompt(table_id, data_meta, code_meta)
    image_bytes = image_path.read_bytes()
    raw_dir = output_root / "structured_raw"
    mapped_dir = output_root / "structured_mapped"
    ensure_dir(raw_dir)
    ensure_dir(mapped_dir)

    for attempt in range(1, max(retries, 1) + 1):
        raw_response = client.call_gpt_for_table(prompt, image_bytes=image_bytes)
        df = _parse_model_output(raw_response, table_id)
        if df is not None:
            break
        logger.warning("Parse failed for %s (attempt %d/%d).", table_id, attempt, retries)
    else:
        # Final failure after retries
        error_path = raw_dir / f"{table_id}_raw_response.txt"
        error_path.write_text(raw_response, encoding="utf-8")
        logger.error("Model output for %s could not be parsed. Saved to %s", table_id, error_path)
        return []

    df["table_id"] = df["table_id"].fillna(table_id).replace("", table_id)

    raw_path = raw_dir / f"{table_id}.csv"
    df.to_csv(raw_path, index=False)

    mapped_df = df.copy()
    mapping_mask = mapped_df["data_var_name"].fillna("").astype(str).str.strip() != ""
    mapped_df.loc[mapping_mask, "paper_var_name"] = mapped_df.loc[mapping_mask, "data_var_name"]
    mapped_path = mapped_dir / f"{table_id}.csv"
    mapped_df.to_csv(mapped_path, index=False)

    logger.info("Generated CSVs for %s: %s, %s", table_id, raw_path, mapped_path)
    return [raw_path, mapped_path]


def _parse_model_output(raw_text: str, table_id: str) -> pd.DataFrame | None:
    """Convert raw GPT output to a DataFrame following expected schema."""
    if not raw_text or raw_text.startswith("ERROR"):
        logger.error("Model returned error for %s: %s", table_id, raw_text)
        return None

    header = config.TABLE_HEADER
    start_idx = raw_text.find(header)
    if start_idx == -1:
        csv_text = raw_text.strip()
    else:
        csv_text = raw_text[start_idx:].strip()

    if not csv_text:
        return None

    try:
        df = pd.read_csv(StringIO(csv_text))
    except Exception as exc:
        logger.error("Failed to parse CSV for %s: %s", table_id, exc)
        return None

    for col in EXPECTED_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df = df[EXPECTED_COLUMNS]

    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["panel_id"] = df["panel_id"].fillna("").astype(str)
    df["column_id"] = df["column_id"].fillna("").astype(str)
    df["paper_var_name"] = df["paper_var_name"].fillna("").astype(str)
    df["data_var_name"] = df["data_var_name"].fillna("").astype(str)
    df["row_type"] = df["row_type"].fillna("").astype(str)
    df["stat_scope"] = df["stat_scope"].fillna("").astype(str)
    df["depvar_paper"] = df["depvar_paper"].fillna("").astype(str)
    df["depvar_data"] = df["depvar_data"].fillna("").astype(str)
    df["estimator"] = df["estimator"].fillna("").astype(str)
    df["controls_note"] = df["controls_note"].fillna("").astype(str)
    df["fe_note"] = df["fe_note"].fillna("").astype(str)
    df["sample_note"] = df["sample_note"].fillna("").astype(str)
    df["row_order"] = df["row_order"].fillna(0).astype("Int64")

    return df
