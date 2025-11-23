"""CLI entry point for running the entire table processing pipeline."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from . import config
from .code_introspector import summarize_code_metadata
from .data_introspector import summarize_data_metadata
from .io_utils import ensure_dir
from .table_pipeline import process_all_tables


def _setup_logging() -> None:
    ensure_dir(config.LOG_FILE.parent)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(config.LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Process table images into structured CSVs.")
    parser.add_argument(
        "--project",
        type=str,
        help="Project name. Uses tables/img/<project> as input and tables/csv/<project> for outputs unless overridden.",
    )
    parser.add_argument(
        "--input",
        dest="input_dir",
        type=Path,
        help="Directory containing table images. Defaults to tables/img (or tables/img/<project> when --project is set).",
    )
    parser.add_argument(
        "--output",
        dest="output_dir",
        type=Path,
        help="Directory to store structured CSV outputs. Defaults to tables/csv (or tables/csv/<project> when --project is set).",
    )
    parser.add_argument(
        "--model",
        dest="model_name",
        type=str,
        help=f"Model name to call (defaults to config.MODEL_NAME='{config.MODEL_NAME}').",
    )
    parser.add_argument(
        "--retries",
        dest="retries",
        type=int,
        default=3,
        help="How many times to retry a table if parsing fails (default: 3).",
    )
    return parser.parse_args()


def _resolve_table_paths(args: argparse.Namespace) -> tuple[Path, Path]:
    base_tables = config.TABLES_DIR
    if args.project:
        default_input = base_tables / "img" / args.project
        default_output = base_tables / "csv" / args.project
    else:
        default_input = base_tables / "img"
        default_output = base_tables / "csv"

    image_root = args.input_dir or default_input
    output_root = args.output_dir or default_output
    return image_root, output_root


def main() -> None:
    """Entry point when running as a module."""
    args = _parse_args()
    _setup_logging()
    logger = logging.getLogger("trans_code")

    data_meta = summarize_data_metadata(config.DATA_DIR)
    code_meta = summarize_code_metadata(config.CODE_DIR)

    image_root, output_root = _resolve_table_paths(args)
    logger.info("Scanning table images under %s", image_root)
    logger.info("Writing structured tables to %s", output_root)
    if args.model_name:
        logger.info("Using model override: %s", args.model_name)
    logger.info("Max parse retries per table: %d", args.retries)

    logger.info("Starting table processing pipeline.")
    generated_paths = process_all_tables(
        image_root=image_root,
        output_root=output_root,
        data_meta=data_meta,
        code_meta=code_meta,
        model_name=args.model_name,
        retries=args.retries,
    )
    logger.info("Pipeline complete. Generated %d files.", len(generated_paths))


if __name__ == "__main__":
    main()
